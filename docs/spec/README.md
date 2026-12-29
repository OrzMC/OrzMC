# OrzMC 规范（`orzmc-spec` 雏形）

> **状态**：草案 `specVersion 0.3` ｜ **最后更新**：2026-12-12（新增 B12 客户端直连：`client --server/-s` 规范先行，两侧实现待补）
> **落点**：父仓库 `docs/spec/`（决策 Q2：成熟稳定后再下沉独立仓库 `OrzMC/orzmc-spec`）。
> **定位**：语言无关的**产品规范**——定义「一个 `orzmc` 产品」的核心数据、行为契约与产品面契约。

---

## 两套实现的并行台账

- [`parity.json`](parity.json)：每个命令的 `lead`（新功能只在哪侧写）、另一侧状态（`parity`/`behind`/`na`）、
  `behind` 的 `reason` 与 `review_by`。由 `scripts/verify/parity.py` 校验（父仓库 CI），
  策略与中期路线见 [`../two-cli-strategy.md`](../two-cli-strategy.md)。

## 0. 与 `backup/spec` 的分工

本目录规格的是**产品面**（`orzmc` CLI/GUI 的命令、数据模型、安装/打开契约）；
**世界优化/合并**这一块的行为规范在子模块内独立维护：

| 规范 | 位置 | 覆盖 | 消费者 |
|---|---|---|---|
| 产品面规范 | `docs/spec/`（本目录） | CLI 命令面、数据模型、前端契约 | `python`、`swift/*` |
| 世界优化规范 | [`backup/spec/SPEC.md`](../../backup/spec/SPEC.md) | `.mca` 格式、裁剪/合并语义、报告与退出码 | `backup/java`、`backup/rust`（`backup/upstream/thanos` 为参考） |

两者共享同一套方法学：**条款（可测断言）+ 黄金样例/向量 + 语言无关运行器 + 允许分歧登记**。
`backup/spec/` 的向量同样遵循本目录 [`conformance.md`](conformance.md) 的适配器协议约定
（实现只输出 manifest，比较由中立工具完成）。

---

## 1. 这个规范是什么

OrzMC 的工具产品（见 [`../product-architecture.md`](../product-architecture.md) §1.2）目标是
**一个 `orzmc`、CLI 与 GUI 两面、共用核心逻辑、可互相安装/打开**。本规范定义那个"核心逻辑"的
**语言无关契约**：

- **数据模型**：版本、下载、Java、路径、计划表的纯数据形状。
- **行为契约**：下载/校验/缓存/并行/启动等必须一致的行为。
- **产品面契约**：CLI 命令面、GUI 与 CLI 的互相安装/打开接口。
- **一致性样例**：黄金样例（golden fixtures），供各实现跨语言验证。

> **规范的唯一目的**：让不同语言、不同平台的实现**行为一致**，且可被独立验证。
>
> **形态模型**：规范唯一、**数据唯一**、前端多个——CLI（Python / Swift）、GUI、`orzmc mcp`、agent 与脚本
> 都是同一套数据的不同**前端**，共存与写入权规则见 [`frontends.md`](frontends.md)。

## 2. 原则

1. **规范不依赖实现**，实现必须可映射到规范；不把某语言的实现当成标准。
2. **语言无关**：以 Markdown + JSON 样例表达；稳定后再补 JSON Schema。
   **一种数据、多种前端**：实现（无论语言/形态）只允许作为**前端**读写同一套契约数据，不得长出自有格式
   （见 [`frontends.md`](frontends.md) F0）。
3. **可验证**：每个契约都有对应的一致性样例，实现跑样例即可证伪。
4. **最小**：只规范化"核心逻辑"；各产品面的差异化交互不进规范。
5. **版本化**：`specVersion` 独立演进，破坏性变更升 major。

## 3. 目录

| 文件 | 内容 | 状态 |
|:--|:--|:--|
| [`README.md`](README.md) | 本文件：定位、原则、目录、贡献方式 | 草案 |
| [`data-model.md`](data-model.md) | 核心数据模型 + 字段对照（Python ↔ Swift） | 草案 |
| [`behavior.md`](behavior.md) | 行为契约 B1–B11（缓存/并发/校验/路径/Java/启动/进度/非 TTY/错误） | 草案 |
| [`cli-surface.md`](cli-surface.md) | CLI 命令面契约（统一 Swift/Python 命令与参数；含机器可读 manifest [`cli-surface.json`](cli-surface.json)） | 草案 |
| [`auth.md`](auth.md) | 正版授权契约（Microsoft 设备码流程 / 令牌 / 错误码 / 安全） | 草案 · 离线优先 |
| [`install-update.md`](install-update.md) | 安装 / 自升级 / 跨面安装（GUI↔CLI、双渠道兜底、补全） | 草案 |
| [`frontends.md`](frontends.md) | **多前端与共享数据契约**：数据归属、共存规则 F1–F9、隔离手段、新前端接入清单 | 草案 |
| [`conformance.md`](conformance.md) | 一致性套件与黄金样例 | 草案 |
| [`fixtures/`](fixtures/README.md) | 黄金样例（`given→expect`）+ 快照 + schema + 运行器说明 | 草案 · 已落地 86 例 |

## 4. 实现映射（谁实现这份规范）

| 规范范围 | Python 实现 | Swift 实现 |
|:--|:--|:--|
| 数据模型 | `orzmc/domain/*`、`orzmc/core/*` | `OrzMCKit` `Game`/`Fabric` + `MojangAPI`/`PaperMC` |
| 行为契约 | `orzmc/services/*`、`orzmc/infra/*` | `Game` + `OrzSwiftKit` |
| CLI 面 | `orzmc-app`（typer；`orzmc mcp` = stdio JSON-RPC，`cli/mcp.py`） | `OrzMCKit` 的 `orzmc` 可执行（`MCPServer`/`MCPCommand`） |
| 正版授权 | `orzmc/core/auth.py`（离线已实现；`client_id` 已注册但 **Mojang 审核被拒**，真实登录不可用） | `swift/lib/OrzMCKit/Sources/Game/Auth/*`（离线已实现；同上） |
| GUI 面 | —（无） | `OrzMCApp`（SwiftUI） |
| 安装/自升级 | `orzmc/services/selfinstall.py`、`selfupdate.py`、`docs/install.sh\|ps1` | App 安装器 + `OrzAppUpdater`；CLI 自升级 `SelfUpdate`（已对齐 §6：staging / 分离助手 + `.orzmc-update.log` / 安装记录护栏） |

## 5. 已知差异（规范要统一的靶子）

见 [`../product-architecture.md`](../product-architecture.md) 第 8 章。

- **根目录布局**：**已统一**——两侧均为 `versions/<v>/{client,server/<type>}/…`（`GamePlan.Layout` ↔ `PathLayout`，`layout/*` 6 例通过）。
- **类型支持**：**已对齐**——客户端两侧 `vanilla/fabric/forge`（Swift 的 Forge 仅现代 ForgeBootstrap 1.20.4+/49.x，旧版显式报错）；
  服务端两侧 `vanilla/paper/fabric/forge`（Swift 于 0.11.0 补齐 fabric/forge：fabric-installer / 官方安装器，含 shim+`libraries/` 与旧版 universal 两种产物布局）。
- **Java 获取**：**已对齐**——两侧都托管到 `java/<major>/`（Swift `Game/Java/JavaRuntime` 经 `RuntimeKit` 装 Adoptium JRE）。
- **缓存策略**：**已对齐**——Swift `CacheKit.MetadataCache` 与 Python `infra/cache.py` 同 TTL/refresh/离线回退契约（B1）。
- **进度与选择器**：**已对齐**——Swift `ProgressReporter` 区分 count/bytes、不定长走状态行（B8）；版本选择器支持 release/snapshot、搜索与分页导航（B10）。
- **仍待统一**：无（B1–B11 两侧均已对齐；仅交互形态不同，不属契约）。

## 6. 如何贡献 / 修改规范

1. 改规范前先读 [`../product-architecture.md`](../product-architecture.md) 与 `data-model.md`。
2. 任何规范变更**必须**同步对应的一致性样例（后续 `conformance.md`）。
3. 规范变更记录在 [`../product-unification-plan.md`](../product-unification-plan.md) 的变更记录，并同步 `HANDOFF.md`。
4. 未定项用 **`【待定】`** 显式标注，不要用实现细节"悄悄"充当标准。
