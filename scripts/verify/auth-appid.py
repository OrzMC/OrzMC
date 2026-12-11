#!/usr/bin/env python3
"""Mojang Game Service API —— 应用身份（client_id / tenant_id）自动化校验。

为什么要这个脚本：申请表单只有 9 项，其中**能核对的只有 client_id / tenant_id**，而这两个值同时
存在于三个地方 —— 申请文档 `docs/auth-application.md`、Python 内置默认值、Swift（OrzMCKit）内置默认值。
任何一处漂移都会让评审对不上号。历史上三次申请全靠手工在 Azure Portal 里肉眼比对，本脚本把它变成一条命令。

检查项（1 离线；2–4 是**匿名**网络请求，不需要密码、不消耗账号、不进白名单）：

  1. 三处一致（离线）  ：文档记录值 == Python 默认值 == Swift 默认值
  2. 租户存在          ：`<tenant>/.well-known/openid-configuration` 返回 200
  3. 设备码端点可用    ：`consumers` 与 `<tenant>` 两个 authority 都返回 user_code
                          → client_id 正确 + 允许公共客户端流 + 支持个人账号
  4. `--full`（可选）  ：完整链路 设备码 → MSA → XBL → XSTS → `login_with_xbox` → `/minecraft/profile`
                          **需要人工在浏览器输入一次码**，用于判定白名单状态：
                            403 `Invalid app registration` → 未获批
                            200 + profile                → 已获批

用法：
  python3 scripts/verify/auth-appid.py            # 1+2+3（几秒，可无人值守）
  python3 scripts/verify/auth-appid.py --offline  # 只做 1（CI 里跑的就是这条）
  python3 scripts/verify/auth-appid.py --full     # 追加 4（要登录一次）
  python3 scripts/verify/auth-appid.py --json     # 机器可读

退出码：0 全通过；1 有失败；2 参数/环境问题。

⚠️ 判读要点：① 设备码 200 = client_id/tenant 没问题（这一步跟白名单无关）；
            ② `--full` 走到 `login_with_xbox` 才 403，正是「未获批」的预期表现，不是配置错误。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DOC = REPO / "docs" / "auth-application.md"
PY_AUTH = REPO / "python" / "orzmc" / "orzmc" / "core" / "auth.py"
SWIFT_AUTH = REPO / "swift" / "lib" / "OrzMCKit" / "Sources" / "Game" / "Auth" / "AuthConfig.swift"

LOGIN = "https://login.microsoftonline.com"
SCOPE = "XboxLive.signin offline_access"
UA = "orzmc-auth-appid-check/1 (+https://github.com/OrzMC)"

XBL_URL = "https://user.auth.xboxlive.com/user/authenticate"
XSTS_URL = "https://xsts.auth.xboxlive.com/xsts/authorize"
MC_LOGIN_URL = "https://api.minecraftservices.com/authentication/login_with_xbox"
MC_PROFILE_URL = "https://api.minecraftservices.com/minecraft/profile"

# AADSTS 错误码 → 人话（只列核对 client/tenant 时真会遇到的）
AADSTS_HINTS = {
    "700016": "client_id 不在该目录里（打错，或应用属于另一个租户）",
    "700022": "scope 非法或未被允许",
    "7000218": "应用被当成机密客户端，需要 client_secret（Allow public client flows 没开对）",
    "9002327": "该应用未允许公共客户端流（Authentication → Allow public client flows 需为 Yes）",
    "9002313": "该 authority 不支持这种账号类型（如 consumers 遇上仅组织租户的应用）",
    "50059": "该 authority 不接受个人 Microsoft 账号（signInAudience 不是多租户+个人）",
    "90002": "tenant_id 不存在（打错）",
    "900023": "tenant 域名解析失败",
}
XSTS_HINTS = {
    2148916233: "该 Microsoft 账号没有 Xbox 档案",
    2148916235: "该地区 Xbox Live 不可用",
    2148916238: "未成年账号需先加入家庭组",
}


# ── 输出 ──────────────────────────────────────────────────────────────────────
class Report:
    def __init__(self, as_json: bool = False) -> None:
        self.as_json = as_json
        self.rows: list[dict[str, str]] = []

    def add(self, status: str, item: str, detail: str = "") -> None:
        self.rows.append({"status": status, "item": item, "detail": detail})
        if not self.as_json:
            mark = {"ok": "[ok]", "fail": "[FAIL]", "skip": "[skip]", "warn": "[warn]"}[status]
            print(f"{mark} {item}")
            for line in detail.splitlines():
                print(f"       {line}")

    @property
    def ok(self) -> bool:
        return all(r["status"] != "fail" for r in self.rows)

    def emit(self, extra: dict | None = None) -> int:
        if self.as_json:
            payload = {"ok": self.ok, "checks": self.rows}
            payload.update(extra or {})
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if self.ok else 1


def error_hint(body: str) -> str:
    """把 AADSTS 错误码翻成人话；找不到就原样截断返回。"""
    match = re.search(r"AADSTS(\d+)", body)
    if not match:
        return body.strip()[:300]
    code = match.group(1)
    return f"AADSTS{code}: {AADSTS_HINTS.get(code, '（未收录的错误码，看原文）')}"


# ── HTTP ─────────────────────────────────────────────────────────────────────
def request(
    url: str,
    *,
    form: dict[str, str] | None = None,
    body: dict | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 20.0,
) -> tuple[int, str]:
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    data: bytes | None = None
    method = "GET"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        hdrs["Content-Type"] = "application/x-www-form-urlencoded"
        method = "POST"
    elif body is not None:
        data = json.dumps(body).encode()
        hdrs["Content-Type"] = "application/json"
        method = "POST"
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return 0, f"network error: {exc}"


# ── 1. 三处一致（离线）──────────────────────────────────────────────────────
def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def doc_ids() -> tuple[str | None, str | None]:
    text = read_text(DOC)
    if text is None:
        return None, None
    cid = re.search(r"Application \(client\) ID \|[^`]*`([^`]+)`", text)
    tid = re.search(r"Directory \(tenant\) ID \|[^`]*`([^`]+)`", text)
    return (cid.group(1).strip() if cid else None, tid.group(1).strip() if tid else None)


def code_client_id(path: Path) -> tuple[str | None, str]:
    """返回 (client_id, 说明)。子模块未初始化时说明为 skip。"""
    if not path.parents[2].exists() and not path.exists():
        return None, "子模块未初始化"
    text = read_text(path)
    if text is None:
        return None, "子模块未初始化"
    match = re.search(r"(?:DEFAULT_CLIENT_ID|defaultClientId)\s*=\s*\"([^\"]+)\"", text)
    if not match:
        return None, "未找到内置 client_id 定义"
    return match.group(1).strip(), ""


def check_consistency(report: Report) -> tuple[str | None, str | None]:
    doc_cid, doc_tid = doc_ids()
    if not doc_cid or not doc_tid:
        report.add("fail", "1. 文档记录", f"{DOC.relative_to(REPO)} 里没解析到 client_id / tenant_id")
        doc_cid = doc_cid or None
        doc_tid = doc_tid or None
    else:
        report.add("ok", "1. 文档记录", f"client_id={doc_cid}\n tenant_id={doc_tid}")

    problems: list[str] = []
    for label, path in (("python", PY_AUTH), ("OrzMCKit", SWIFT_AUTH)):
        value, note = code_client_id(path)
        rel = path.relative_to(REPO) if path.is_relative_to(REPO) else path
        if value is None:
            report.add("skip", f"1. {label} 内置值", f"{rel}: {note}")
            continue
        if doc_cid and value != doc_cid:
            problems.append(f"{label}={value}")
            report.add("fail", f"1. {label} 内置值", f"{rel}: {value} ≠ 文档 {doc_cid}")
        else:
            report.add("ok", f"1. {label} 内置值", f"{rel}: {value}")
    if problems:
        report.add(
            "fail",
            "1. 三处一致",
            "文档与实现不一致：" + "；".join(problems) + "\n改其中一处必然导致另一处漂移，先对齐再提交申请。",
        )
    else:
        report.add("ok", "1. 三处一致")
    return doc_cid, doc_tid


# ── 2. 租户存在 ──────────────────────────────────────────────────────────────
def check_tenant(report: Report, tenant: str) -> None:
    status, body = request(f"{LOGIN}/{tenant}/v2.0/.well-known/openid-configuration")
    if status == 200:
        try:
            issuer = json.loads(body).get("issuer", "")
        except ValueError:
            issuer = ""
        report.add("ok", "2. 租户存在", f"tenant={tenant}\n issuer={issuer}")
    else:
        report.add("fail", "2. 租户存在", f"HTTP {status}（{error_hint(body)}）")


# ── 3. 设备码端点 ────────────────────────────────────────────────────────────
def check_devicecode(report: Report, authority: str, client_id: str, label: str) -> bool:
    status, body = request(
        f"{LOGIN}/{authority}/oauth2/v2.0/devicecode",
        form={"client_id": client_id, "scope": SCOPE},
    )
    if status != 200:
        report.add("fail", f"3. 设备码（{label}）", f"HTTP {status}（{error_hint(body)}）")
        return False
    try:
        payload = json.loads(body)
    except ValueError:
        report.add("fail", f"3. 设备码（{label}）", "返回不是 JSON")
        return False
    code = payload.get("user_code", "?")
    report.add(
        "ok",
        f"3. 设备码（{label}）",
        f"HTTP 200，user_code={code}（未消费，15 分钟后自然过期）",
    )
    return True


# ── 4. 完整链路（需人工登录）─────────────────────────────────────────────────
def poll_token(authority: str, client_id: str, device_code: str, interval: int, timeout: float) -> tuple[str | None, str]:
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(min(interval, 10))
        status, body = request(
            f"{LOGIN}/{authority}/oauth2/v2.0/token",
            form={
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                "client_id": client_id,
                "device_code": device_code,
            },
        )
        if status == 200:
            try:
                return json.loads(body).get("access_token"), ""
            except ValueError:
                return None, "token 响应不是 JSON"
        try:
            err = json.loads(body).get("error", "")
        except ValueError:
            return None, f"HTTP {status}"
        if err == "authorization_pending":
            continue
        if err == "slow_down":
            interval += 5
            continue
        return None, f"{err}（{error_hint(body)}）"
    return None, "轮询超时（没有在时限内完成浏览器登录）"


def xbox_chain(msa_token: str) -> tuple[str, str] | tuple[None, str]:
    """MSA → XBL → XSTS → login_with_xbox。成功返回 (minecraft_access_token, "")。"""
    status, body = request(
        XBL_URL,
        body={
            "Properties": {
                "AuthMethod": "RPS",
                "SiteName": "user.auth.xboxlive.com",
                "RpsTicket": f"d={msa_token}",
            },
            "RelyingParty": "http://auth.xboxlive.com",
            "TokenType": "JWT",
        },
    )
    if status != 200:
        return None, f"XBL HTTP {status}（{error_hint(body)}）"
    xbl = json.loads(body)
    xbl_token = xbl.get("Token", "")
    try:
        uhs = xbl["DisplayClaims"]["xui"][0]["uhs"]
    except (KeyError, IndexError, TypeError):
        return None, "XBL 响应缺少 DisplayClaims.xui[0].uhs"

    status, body = request(
        XSTS_URL,
        body={
            "Properties": {"UserTokens": [xbl_token], "SandboxId": "RETAIL"},
            "RelyingParty": "rp://api.minecraftservices.com/",
            "TokenType": "JWT",
        },
    )
    if status != 200:
        try:
            xerr = json.loads(body).get("XErr")
        except ValueError:
            xerr = None
        hint = XSTS_HINTS.get(xerr, error_hint(body)) if xerr else error_hint(body)
        return None, f"XSTS HTTP {status}（{hint}）"
    xsts_token = json.loads(body).get("Token", "")

    status, body = request(
        MC_LOGIN_URL,
        body={"identityToken": f"XBL3.0 x={uhs};{xsts_token}"},
    )
    if status == 403:
        return None, f"403 {body.strip()[:120]} → **未获 Mojang 白名单**（申请未通过，预期状态）"
    if status != 200:
        return None, f"login_with_xbox HTTP {status}（{error_hint(body)}）"
    return json.loads(body).get("access_token"), ""


def check_full(report: Report, authority: str, client_id: str, timeout: float) -> None:
    status, body = request(
        f"{LOGIN}/{authority}/oauth2/v2.0/devicecode",
        form={"client_id": client_id, "scope": SCOPE},
    )
    if status != 200:
        report.add("fail", "4. 完整链路", f"设备码失败：HTTP {status}（{error_hint(body)}）")
        return
    payload = json.loads(body)
    print()
    print("  请在浏览器打开：", payload.get("verification_uri", "https://microsoft.com/link"))
    print("  输入代码      ：", payload.get("user_code"))
    print(f"  （等待最多 {int(timeout)} 秒，Ctrl-C 可中止）", flush=True)
    print()

    msa, error = poll_token(authority, client_id, payload["device_code"], int(payload.get("interval", 5)), timeout)
    if not msa:
        report.add("fail", "4. 完整链路 · 设备码登录", error)
        return
    report.add("ok", "4. 完整链路 · 设备码登录", "MSA 令牌已取得（未落盘、未打印）")

    mc_token, error = xbox_chain(msa)
    if not mc_token:
        if "未获 Mojang 白名单" in error:
            report.add("warn", "4. 完整链路 · login_with_xbox", error)
            report.add(
                "skip",
                "4. 结论",
                "client_id / tenant_id / 公有客户端流 / 个人账号 全部正常；"
                "剩下的 403 只能靠「申请获批」解决，不是配置问题。",
            )
        else:
            report.add("fail", "4. 完整链路 · login_with_xbox", error)
        return
    report.add("ok", "4. 完整链路 · login_with_xbox", "200 —— **已获白名单**")
    status, body = request(MC_PROFILE_URL, headers={"Authorization": f"Bearer {mc_token}"})
    if status == 200:
        profile = json.loads(body)
        report.add("ok", "4. profile", f"name={profile.get('name')} id={profile.get('id')}")
    else:
        report.add("warn", "4. profile", f"HTTP {status}（{error_hint(body)}）")


# ── 入口 ─────────────────────────────────────────────────────────────────────
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="校验 Mojang Game Service API 申请用的 client_id / tenant_id",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--offline", action="store_true", help="只做离线一致性检查（1），不联网")
    parser.add_argument("--full", action="store_true", help="追加完整链路（4），需要人工在浏览器输入设备码")
    parser.add_argument("--client-id", help="覆盖 client_id（默认取文档记录值）")
    parser.add_argument("--tenant-id", help="覆盖 tenant_id（默认取文档记录值）")
    parser.add_argument("--timeout", type=float, default=300.0, help="--full 的浏览器登录时限（秒），默认 300")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    report = Report(args.json)
    doc_cid, doc_tid = check_consistency(report)
    client_id = args.client_id or doc_cid
    tenant = args.tenant_id or doc_tid

    if args.offline:
        return report.emit({"client_id": client_id, "tenant_id": tenant})

    if not client_id or not tenant:
        report.add("fail", "参数", "缺少 client_id / tenant_id：文档里没解析到，也没用 --client-id/--tenant-id 指定")
        return report.emit({"client_id": client_id, "tenant_id": tenant})

    check_tenant(report, tenant)
    # 我们代码实际用的 authority 是 consumers（个人账号）；表单要的是租户 ID。两个都验。
    check_devicecode(report, "consumers", client_id, "代码实际路径 consumers")
    check_devicecode(report, tenant, client_id, f"表单记录租户 {tenant[:8]}…")

    if args.full:
        print("\n--full 使用代码实际路径（consumers）继续，以便与 orzmc client --auth 行为一致。")
        check_full(report, "consumers", client_id, args.timeout)

    return report.emit({"client_id": client_id, "tenant_id": tenant})


if __name__ == "__main__":
    # Windows 控制台默认 cp936/cp1252，中文会乱码（git-bash / CI 都是 UTF-8）。
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n已中止（未完成检查）")
        sys.exit(130)
