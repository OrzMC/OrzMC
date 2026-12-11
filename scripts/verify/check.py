#!/usr/bin/env python3
"""父仓库组合校验（product umbrella）。

检查项：
1. `AGENTS.md` 子模块登记表 与 `.gitmodules` 的路径集合一致；
2. 一致性套件用**规范参考适配器**自检全绿（离线）；
3. CLI 命令面 manifest（`docs/spec/cli-surface.json`）结构自检（离线）；
4. 申请材料里的 client_id / tenant_id 与两套实现内置默认值一致（离线）；
5. App 的 Xcode 锁文件与父仓库所记录的自有 Swift 依赖版本一致；
6. `--remote`：各子模块记录指针确实存在于远端（需网络）。

用法：
  python3 scripts/verify/check.py            # 离线检查
  python3 scripts/verify/check.py --remote   # 追加远端指针检查
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
AGENTS = REPO / "AGENTS.md"
GITMODULES = REPO / ".gitmodules"

# App's Xcode lockfile must describe the same owned libraries as the umbrella.
APP_DEPENDENCIES = {
    "exarotonapi": "swift/lib/ExarotonAPI",
    "mcsmanagerapi": "swift/lib/MCSManagerAPI",
    "mojangapi": "swift/lib/MojangAPI",
    "orzappupdater": "swift/lib/OrzAppUpdater",
    "orzmckit": "swift/lib/OrzMCKit",
    "orzswiftkit": "swift/lib/OrzSwiftKit",
    "papermc": "swift/lib/PaperMC",
}


def fail(msg: str) -> None:
    print(f"::error::{msg}")


def run_text(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    """以 UTF-8 解码子进程输出。

    不能裸用 `text=True`：它按 locale 解码（Windows 中文环境是 GBK），而子脚本输出 UTF-8，
    会 UnicodeDecodeError 且 `stdout` 变 `None` → 误报「(no output)」的假失败。
    同时给子进程显式指定 PYTHONIOENCODING，否则子 python 会按 GBK 写 stdout（解码回来就是乱码）。
    CI（Linux, UTF-8）无此问题，但本机门禁（Windows）必须能跑。
    """
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, **kwargs)


def gitmodules_paths() -> set[str]:
    text = GITMODULES.read_text(encoding="utf-8")
    return set(re.findall(r"^\s*path\s*=\s*(\S+)\s*$", text, flags=re.MULTILINE))


def agents_registry_paths() -> set[str]:
    text = AGENTS.read_text(encoding="utf-8")
    # 取「子模块登记表」小节
    match = re.search(r"\n##\s*4\.[^\n]*\n(.*?)(?=\n##\s)", text, flags=re.DOTALL)
    section = match.group(1) if match else text
    # 行首第一个反引号字段即路径
    return set(re.findall(r"^\|\s*`([^`]+)`\s*\|", section, flags=re.MULTILINE))


def check_registry() -> bool:
    gitm = gitmodules_paths()
    agents = agents_registry_paths()
    ok = True
    only_gitmodules = gitm - agents
    only_agents = agents - gitm
    if only_gitmodules:
        fail(f"AGENTS.md 登记表缺少子模块：{sorted(only_gitmodules)}")
        ok = False
    if only_agents:
        fail(f"AGENTS.md 登记表多出（.gitmodules 无）：{sorted(only_agents)}")
        ok = False
    if ok:
        print(f"[ok] 登记表一致（{len(gitm)} 个子模块）")
    return ok


def check_reference() -> bool:
    runner = REPO / "scripts" / "conformance" / "run.py"
    reference = REPO / "scripts" / "conformance" / "reference.py"
    # 适配器命令行会被 `run.py` 用 `shlex.split` 拆开；Windows 路径含反斜杠会被当成转义字符
    # （`C:\Users` → `C:Users`）→ 一律传 POSIX 风格路径。
    adapter = f"{Path(sys.executable).as_posix()} {reference.as_posix()}"
    proc = run_text(
        [sys.executable, str(runner), "--adapter", adapter, "--strict"],
    )
    tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "(no output)"
    if proc.returncode != 0:
        fail(f"一致性参考自检失败：{tail}")
        print(proc.stdout[-2000:])
        return False
    print(f"[ok] 一致性参考自检：{tail}")
    return True


def check_parity_ledger() -> bool:
    """两套 CLI 的能力台账（`docs/spec/parity.json`，策略见 `docs/two-cli-strategy.md`）。"""
    script = REPO / "scripts" / "verify" / "parity.py"
    proc = run_text([sys.executable, str(script)])
    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode != 0:
        fail("两套 CLI 的能力台账不一致")
        print(out[-2000:])
        return False
    print(out.splitlines()[-1] if out else "[ok] 能力台账")
    return True


def check_surface_manifest() -> bool:
    script = REPO / "scripts" / "verify" / "surface.py"
    proc = run_text(
        [sys.executable, str(script), "--self-check"],
    )
    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode != 0:
        fail("CLI 命令面 manifest 自检失败")
        print(out[-2000:])
        return False
    last = out.splitlines()[-1] if out else "surface manifest"
    print(last if last.startswith("[ok]") else f"[ok] {last}")
    return True


def check_compliance() -> bool:
    script = REPO / "scripts" / "sync_compliance.py"
    proc = run_text([sys.executable, str(script), "--check"])
    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode != 0:
        fail("合规文案漂移（运行 python3 scripts/sync_compliance.py 同步）")
        print(out[-2000:])
        return False
    last = out.splitlines()[-1] if out else "compliance"
    print(last if last.startswith("[ok]") else f"[ok] {last}")
    return True


def python3_usable() -> bool:
    """PATH 里的 `python3` 是否真能跑。

    Windows 上 `python3` 常是 Microsoft Store 占位符：能启动、退出码 0、但**什么都不输出**。
    `scripts/dev/check-platforms.sh` 用它解析 `Package.swift` 的 `.macOS(.vNN)`，遇到占位符
    会把「有声明」误判成「找不到声明」。这里先探一下，不可用就如实跳过。
    """
    try:
        proc = run_text(["python3", "-c", "print(1)"])
    except OSError:
        return False
    return proc.returncode == 0 and proc.stdout.strip() == "1"


def check_platforms() -> bool:
    """平台分层一致性：GUI = macOS 14，逻辑层（CLI/库）= macOS 13，发布包 Universal。

    只跑 `--declarations-only`（纯文本审计，Linux 也能跑）；产物层面的 minos / lipo
    检查要 macOS 工具，交给 `./scripts/dev/check-platforms.sh`（本地）与
    `swift/lib/OrzMCKit` 的 CI。规则与理由见 `docs/platform-support.md`。
    """
    script = REPO / "scripts" / "dev" / "check-platforms.sh"
    if not python3_usable():
        print("[skip] 平台分层审计（PATH 里的 python3 不可用，如 Windows Store 占位符；CI 上照常执行）")
        return True
    bash = shutil.which("bash")
    if bash and "system32" in bash.lower():
        # 本机只装了 WSL 的 bash：它看不到 `E:/...` 这类 Windows 路径，跑出来只会是假红。
        print("[skip] 平台分层审计（本机只有 WSL bash，需 Git-Bash；CI 上照常执行）")
        return True
    proc = run_text(
        ["bash", str(script.as_posix()), "--declarations-only"],
    )
    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode != 0:
        fail("平台分层被破坏（逻辑层/CLI 必须 macOS 13，GUI 必须 macOS 14，见 docs/platform-support.md）")
        print(out[-2000:])
        return False
    print("[ok] 平台分层一致（GUI = macOS 14，逻辑层/CLI = macOS 13）")
    return True


def check_app_dependency_pins() -> bool:
    """Compare Xcode's committed dependency revisions with staged umbrella gitlinks."""
    app_link = subprocess.run(["git", "ls-files", "-s", "--", "swift/app"], cwd=REPO,
                              capture_output=True, text=True, check=False).stdout.split()
    if len(app_link) != 4 or app_link[0] != "160000" or app_link[2] != "0":
        fail("父仓库缺少 swift/app 子模块指针")
        return False
    lock_path = "OrzMC.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    result = subprocess.run(["git", "show", f"{app_link[1]}:{lock_path}"], cwd=REPO / "swift/app",
                            capture_output=True, text=True, check=False)
    if result.returncode:
        fail("无法读取父仓库记录的 App 提交或其依赖锁文件；请初始化对应子模块")
        return False
    try:
        pins = {pin["identity"]: pin["state"]["revision"] for pin in json.loads(result.stdout)["pins"]}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        fail(f"无法读取 App 的依赖锁文件：{exc}")
        return False
    ok = True
    for identity, submodule in APP_DEPENDENCIES.items():
        result = subprocess.run(["git", "ls-files", "-s", "--", submodule], cwd=REPO,
                                capture_output=True, text=True, check=False)
        fields = result.stdout.split()
        expected = (fields[1] if result.returncode == 0 and len(fields) == 4
                    and fields[0] == "160000" and fields[2] == "0" else None)
        actual = pins.get(identity)
        if not expected or actual != expected:
            fail(f"App 依赖 {identity} 与父仓库 {submodule} 指针不一致：{actual or '缺失'} / {expected or '缺失'}")
            ok = False
    if ok:
        print(f"[ok] App 锁文件与 {len(APP_DEPENDENCIES)} 个自有依赖指针一致")
    return ok


def check_auth_appid() -> bool:
    """申请材料里的 client_id / tenant_id 与两套实现内置默认值一致（离线）。

    Mojang 申请表单里唯一能核对的字段就是这两个值，而它们同时存在于三处：
    `docs/auth-application.md`、Python `core/auth.py`、`OrzMCKit` `AuthConfig.swift`。
    任一处漂移都会让评审对不上号（历史上靠人肉在 Azure Portal 里目测）。
    具体逻辑在 `scripts/verify/auth-appid.py --offline`，这里只做接线，不重复实现。
    """
    script = REPO / "scripts" / "verify" / "auth-appid.py"
    result = run_text([sys.executable, str(script), "--offline", "--json"])
    try:
        payload = json.loads(result.stdout)
    except ValueError:
        fail(f"auth-appid 校验未输出 JSON：{result.stdout.strip()[:160]}{result.stderr.strip()[:160]}")
        return False
    if payload.get("ok"):
        print("[ok] 申请材料 client_id/tenant_id 与两套实现内置值一致")
        return True
    for row in payload.get("checks", []):
        if row.get("status") == "fail":
            fail(f"auth-appid：{row.get('item')} — {row.get('detail')}")
    return False


def check_remote() -> bool:
    """子模块记录指针是否**已推到远端**。

    不能用 `git ls-remote <url> <sha>`：ls-remote 只列 ref（分支/标签），
    传一个提交 SHA 进去永远匹配不到 —— 于是所有"钉在非 tip 提交"的子模块都会被误报
    （2026-10-25 实测：21 个子模块里 10 个假失败）。正确做法：在子模块里 fetch 之后
    问一句「这个提交在远端某个分支上吗」（`git branch -r --contains`）。
    """
    status = subprocess.run(
        ["git", "submodule", "status"],
        cwd=REPO, capture_output=True, text=True,
    ).stdout
    ok = True
    for line in status.splitlines():
        parts = line.strip().split()
        if len(parts) < 2:
            continue
        sha, path = parts[0].lstrip("+-"), parts[1]
        url = subprocess.run(
            ["git", "config", "-f", str(GITMODULES), "--get", f"submodule.{path}.url"],
            cwd=REPO, capture_output=True, text=True,
        ).stdout.strip()
        if not url:
            continue
        worktree = REPO / path
        if not worktree.is_dir():
            fail(f"子模块 {path} 未初始化，无法校验远端指针（先 git submodule update --init）")
            ok = False
            continue
        # 先确保对象库里有远端最新（离线时忽略失败，用本地已有的远端引用判断）。
        subprocess.run(
            ["git", "-C", str(worktree), "fetch", "--all", "--prune", "--quiet"],
            capture_output=True, text=True,
        )
        contained = subprocess.run(
            ["git", "-C", str(worktree), "branch", "-r", "--contains", sha],
            capture_output=True, text=True,
        ).stdout.strip()
        if not contained:
            fail(f"子模块 {path} 指针 {sha[:8]} 不在任何远端分支上：{url}")
            ok = False
    if ok:
        print("[ok] 所有子模块指针均存在于远端")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description="父仓库组合校验")
    ap.add_argument("--remote", action="store_true", help="追加远端指针存在性检查（需网络）")
    args = ap.parse_args()

    results = [
        check_registry(),
        check_reference(),
        check_surface_manifest(),
        check_parity_ledger(),
        check_compliance(),
        check_auth_appid(),
        check_platforms(),
        check_app_dependency_pins(),
    ]
    if args.remote:
        results.append(check_remote())
    return 0 if all(results) else 1


if __name__ == "__main__":
    # Windows 控制台默认按 cp936/cp1252 编码输出，含中文/替换字符时会 UnicodeEncodeError
    # （CI 是 UTF-8 无此问题）。显式切 UTF-8，避免本机门禁因“打印失败”而假红。
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
