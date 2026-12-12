# OrzMC 客户端/服务端工具统一化推进计划

> **状态**：历史计划（部分决策已被替代） ｜ **创建**：2026-10 ｜ **复核**：2026-11-02
>
> 当前 CLI 分工以 [`two-cli-strategy.md` §6](two-cli-strategy.md#6-2026-10-20-方向调整当前生效) 为准：
> Python 是实现主体和唯一对外分发渠道，Swift 同步迭代但不对外分发。
> 本文 D13、D14 及 Phase 6 的退场计划属于被该决策替代的历史；进度和样例数是当时快照，
> 当前工作状态以 [`HANDOFF.md`](../HANDOFF.md) §1 和实时校验结果为准。

---

## 0. 如何使用本文档

本文保留统一规范及历史架构决策的背景；继续工作前先读取当前策略和交接文档，
不要把本文的历史复选框或版本视为实时状态。

---

## 1. 背景与目标

### 1.1 触发问题

`OrzPythonMC`（python 子模块）与 `OrzMCApp`（app 子模块）在**产品层面**都对外提供
「Minecraft Java 版 客户端启动 / 服务端部署」能力，用户提出：是否应合并为一个统一子方向、
同一仓库承载、统一架构/平台支持/模块划分，对外形成统一产品、对内形成可组合组件，
并沉淀一套语言无关标准。

### 1.2 核验后的结论（详见第 2 章）

- 两者**不在同一层**：app 是 GUI 前端，引擎在**外部 Swift 依赖链**（`OrzMCKit` →
  `MojangAPI` / `PaperMC` / `OrzSwiftKit`）；python 是「引擎 + CLI + 安装器 + 自升级」全栈。
- 真正的重复在**引擎层**（Python `orzmc.core` ↔ Swift `OrzMCKit` 链），不在「python vs app」。
- 因此**不合并仓库**；改为「一份规范 + 多套实现 + 多个前端 + 一个产品伞」。

### 1.3 目标（可验收）

- G1：沉淀语言无关规范 **`docs/spec/`**（= `orzmc-spec` 雏形）：统一数据模型、中间表示（计划表）、行为契约、版本化；成熟后再下沉独立仓库。
- G6：产品形态统一为**一个 `orzmc`**：CLI 与 GUI 两面、**共用核心逻辑**、可**互相安装/打开**；允许差异化功能，但主体核心逻辑一致。
- G2：建立**跨语言一致性套件**（黄金样例），Python 与 Swift 实现跑同一套用例，差异即红灯。
- G3：引擎收敛为**可分阶段调用的可组合组件**（resolve → plan → download → verify → assemble → launch）。
- G4：前端各自独立发布，父仓库提供**统一产品伞**（品牌 / 文档索引 / 版本列车）。
- G5：**不**强制统一版本号、**不**牺牲平台灵活性（iOS 不跑 Python、Windows/Linux 不跑 Xcode）。

### 1.4 非目标（明确排除）

- ❌ 把 Swift GUI 与 Python CLI 塞进同一个仓库（工具链/CI/签名/平台矩阵不兼容，理由见第 3 章）。
- ❌ 统一 UI 代码或架构（前端各异是合理的）。
- ❌ 用一套版本号给所有子件发版。

---

## 2. 现状事实（已核验）

> 证据口径：仓库内实际文件与 `Package.swift` / `project.pbxproj` / `AGENTS.md` 中的声明。

| 维度 | `python/` (OrzPythonMC) | `swift/app/` (OrzMCApp) |
|---|---|---|
| 角色 | 引擎 + CLI + 安装器 + 自升级，全栈自持 | GUI 外壳；引擎**不在本仓库** |
| 引擎位置 | 仓内 `orzmc/orzmc/core/`（`mojang.py` / `fabric.py` / `forge.py` / `client/*` / `server/*`） | 外部 **Swift 依赖链**：`OrzMC/OrzMCKit`（`Game` / `Fabric`，**并自带 `orzmc` 可执行 CLI**）→ `OrzMC/MojangAPI`、`OrzMC/PaperMC`（`DownloadAPI`/`HangarAPI`）、`OrzGeeker/OrzSwiftKit`（`JokerKits`/`Utils`，通用基础设施）；app 仓内仅 `GUIClient: Game.Client`、`GUIServer: Game.Server` 适配器 |
| 关键引擎符号归属 | `orzmc/services/{client,server,versions,downloader,java}.py` | `Game.ClientInfo` / `Game.ServerInfo` / `GameDir` / `generateDownloadItemInfos()` / `parseBootArgs()` 来自 `Game` 包（仓内 grep 无定义） |
| 本仓组件 | 库 `orzmc`（PyPI）+ 应用 `orzmc-app`（typer CLI） | 本地 SwiftPM 模块：`OrzMCFoundation` / `OrzMCLauncher` / `OrzMCProtocol` / `OrzMCRemoteHosting` / `OrzMCDesignSystem`（`Package.swift`），另有 iOS SLP/RCON/Query、Exaroton 云集成、`OrzAppUpdater` |
| 代码量 | ~5.6k LOC Python（`orzmc` + `orzmc_app`） | ~5.7k LOC Swift，且大半是 SwiftUI |
| 平台 | Windows / Linux / macOS × x86_64 / arm64（6 目标） | macOS + iOS（Apple only） |
| 发布 | PyPI 双包（OIDC + PEP740 provenance）+ 6 平台 PyInstaller 二进制 + `install.sh/ps1`；release-please | Developer ID 签名 + notarize + appcast；CI 固定 `macos-26` + Xcode 26.3 |
| 架构成熟度 | 分层严格（domain/infra/core/services），AGENTS.md 为单一事实来源，测试/验收/CI 完整 | 引擎已抽出，前端已做本地 SwiftPM 模块化，但引擎仍在编外仓库 |
| 父仓库关系 | git 子模块，branch=main | git 子模块，无 branch 声明 |

**引擎链与治理发现（2026-10-13 浅克隆 `OrzMCKit` 核验）**：
- `OrzMCKit` 产出 `Game` / `Fabric` 两个库 **外加一个 `orzmc` CLI 可执行**（swift-argument-parser，命令 `client`/`server`/`fabric`/`plugin`）——与 Python `orzmc` CLI **功能重叠**，是第三个前端面。
- 引擎并非单仓：`Game` 依赖 `MojangAPI`（元数据）、`PaperMC`（`DownloadAPI`/`HangarAPI`）、`OrzSwiftKit`（`JokerKits`/`Utils`）。其中 `MojangAPI` / `PaperMC` **已迁入 `OrzMC`**；`OrzSwiftKit` 是**通用基础组件**，仍在维护者自有的 `OrzGeeker` 组织（不对产品绑定）。
- **根目录布局两边不一致**：Swift `~/minecraft/manifest/<v>/client/<type>/...` vs Python `~/minecraft/versions/<v>/client/...`；类型支持也不同（Swift 服务器仅 vanilla/paper）。详见 [`product-architecture.md`](product-architecture.md) 第 8 章。

**引擎重复点（G1/G2 的靶心）**：Mojang 版本清单、version JSON、libraries/assets 下载计划、
natives OS-arch 规则、Java 版本推导、Fabric/Forge/Paper provider、启动参数拼装——两边各写了一套。

**已有可复用先例**：父仓库中 `plugin` 已有独立 `orzmc-api`（零 Bukkit、可发布）；`backup/upstream/thanos`
与 `backup/spec` + `backup/java`/`backup/rust` 是「上游 + 规范 + 多实现」的对照模式，证明本组织接受「多实现 + 对齐」。

---

## 3. 核心决策

| # | 决策 | 理由（摘要） |
|---|---|---|
| D1 | **不合并 python 与 app 仓库** | 工具链（uv vs Xcode/SwiftPM）、CI runner（6 廉价 vs `macos-26`+证书）、发布通道（PyPI vs notarize/appcast）、平台矩阵（6 平台 vs Apple only）不兼容；iOS 不能跑 Python，「同一仓库=同一产品」不成立 |
| D2 | 目标架构 = **一份规范 + 多套实现 + 多个前端 + 一个产品伞** | 消灭引擎重复且不牺牲平台灵活性 |
| D3 | **语言无关标准**落到父仓库 `docs/spec/`（Q2 已决；成熟稳定后再下沉独立仓库 `orzmc-spec`） | 先降低落地成本不新增仓库；成熟后独立可避免寄居某语言仓库 |
| D4 | 一致性靠**黄金样例 + 跨语言 conformance 套件**，不靠人肉对表 | 唯一能长期防漂移的手段 |
| D5 | `OrzMCKit`（Swift 引擎）应纳入 org 治理视野（子模块登记或迁移） | 目前是「编外引擎」，是上下文丢失的最大来源之一 |
| D6 | 父仓库（OrzMC）承担**产品伞**：品牌 / 文档索引 / 版本列车 | 父仓库本就是统一入口，无需代码合并 |
| D7 | 产品形态：**一个 `orzmc`**，CLI + GUI 两面，**共用核心逻辑**、可**互相安装/打开**；允许差异化功能、核心统一 | 用户期望的是一个可自洽的产品，而非两个同名工具 |
| D8 | `OrzMCKit` 定位为 **Swift 语言下可复用的基础组件**（非 App 私有引擎）：既服务 Swift CLI，也服务 GUI | 使其可被其它 Swift 项目复用，改善治理 |
| D9 | CLI 需**可被 AI 调用**：全局 `--json` + 能力发现（`capabilities`）+ 非交互确定性；**评估 MCP**，不追 “open-cli” 空名 | AI 协作者需要可解析、可发现的接口 |
| D10 | Swift/SwiftPM 依赖一律用 `OrzMC/*` **规范路径**（禁重定向）；`OrzMCKit` 本地覆盖**仅供开发态、不提交** | 消除重定向误读，同时不破坏 app 独立构建 |
| D11 | **外部 Swift 依赖版本策略：HEAD 制**——`OrzMCKit` 的 `MojangAPI`/`PaperMC`/`OrzSwiftKit` 改用 `branch: main` | 与 Q7 一致，支撑快速迭代 |
| D12 | **`MojangAPI` 平台下限抬到 macOS 13 / iOS 16**（消费 `CacheKit`） | 统一缓存层跨包复用；预稳定期可接受 |
| D13（已替代） | **Swift `orzmc` CLI 作为发行产品**：独立 release 线（`OrzMCKit` 的 release-please + tag `vX.Y.Z`），资产 `orzmc-macos-{arm64,x86_64}`，与 Python 同规范（install.conf / PATH / 补全 / `update` / `uninstall` / `app`）；版本身份暂用 OrzMCKit 版本线（是否与 Python 统一待定） | 兑现 D7「一个 `orzmc`」：两面都发行 |

| D14（已替代） | **迭代收敛到单一 CLI 实现**：以 **Swift `orzmc`** 为唯一 CLI 方向，**Python CLI 进入维护模式**（只修安全/致命缺陷，不再新增功能）；Swift 侧跨平台验证通过后**停掉 Python CLI 的迭代** | 维护「一份规范 + 两套实现」的双份迭代成本已高于收益（2026-10 的 CLI 契约 0.2 就要在两侧各改一遍）；Swift 长期会走向跨平台，且 GUI 已共用 `Game` 引擎，收敛后引擎只有一份。**但收敛必须由验证驱动**，见 D14.1 的退场判据 |

**D14.1 Python CLI 退场判据（历史，已替代）**：以下为旧方案，并非当前执行规则。

1. **Linux 官方资产**：`orzmc-linux-{x86_64,arm64}` 有 release 产物，`scripts/accept_cli.py` 在**真实二进制**上全绿；
2. **Windows 官方资产**：`orzmc-windows-{x86_64,arm64}` 同上（含 `install.ps1` / 补全 / 自升级）；
3. **能力对齐**：`conformance` 76 例 + `surface.py --strict` 0 漂移 + `capabilities` 枚举一致（同一版本内）；
4. **安装链路可用**：`install` / `update` / `completion install` / `uninstall` 在 3 平台上都通过（含非交互 `--yes` 语义）。

> 过渡期规则（避免双份迭代继续膨胀）：**新功能只在一侧实现**（默认 Swift），规范先改；Python 只做「防崩溃/安全」修补。
> 触发 D14.1 第 1 条前，跨平台用户仍应使用 Python 通道（它是唯一 6 平台已验证的实现）。

> 决策若被推翻，必须在本章追加「~~D#~~ 已推翻，原因…」并说明替代方案，不得直接删除。

---

## 4. 目标架构

```
Layer 3  产品伞（父仓库 OrzMC + profile + site）          ← 品牌 / 版本列车 / 文档索引
            ▲                        ▲
Layer 2  前端 orzmc-app (typer CLI)   OrzMCApp (SwiftUI GUI + iOS 助手)
                 ↑ 维护模式(D14)：只修缺陷    ↑
                 └────────── 收敛目标：orzmc (Swift CLI) 作为唯一 CLI 实现 ──────────┘
            │                        │
Layer 1  引擎 orzmc (PyPI lib)        OrzMCKit (Game / MojangAPI)   ← 各自实现，同过 conformance
            │                        │
Layer 0  ─────────────  orzmc-spec  ─────────────
         数据模型 / 归一化中间表示 / 行为契约 / 版本号 / 黄金样例
```

**可组合阶段（G3 的统一抽象）**：

```
resolve   解析元数据（版本清单 / version JSON / loader / Java 需求）
  → plan      生成纯数据计划表（download items / launch args / server plan）
  → download  按计划下载（并发 / Range 分块 / 缓存）
  → verify    SHA-1 等完整性校验
  → assemble  组装运行时（类路径 / natives / 配置）
  → launch    启动客户端 / 服务端并托管生命周期
```

每个阶段都应能被**单独调用**（二次开发接缝），实现内部可跨语言不同，但**输入/输出符合 spec**。

---

## 5. 阶段计划

> 每阶段给出：目标 / 交付物 / 验收标准 / 影响仓库 / 依赖。
> 影响仓库标注：`parent`=OrzMC 父仓库，`spec`=待建，`python`=OrzPythonMC，`app`=OrzMCApp，`kit`=OrzMCKit。

### Phase 0 — 冻结边界与决策（文档）

- **目标**：把第 2/3/4 章固化，定义各层所有权与"不该做什么"。
- **交付物**
  - `parent:docs/product-unification-plan.md`（本文件）
  - `parent:docs/product-architecture.md`（分层、所有权、前端/引擎/平台件边界；供协作者与用户阅读）
  - 在父仓库 README 增补一行指向上述文档（可选，待确认）
- **验收**：评审通过第 3 章决策；`product-architecture.md` 中列出每层的"允许依赖方向"与"禁止事项"。
- **依赖**：无。
- **产出物状态**：☑ 计划文档 ☑ 架构文档（`docs/product-architecture.md`）☑ README 链接

### Phase 1 — `docs/spec/`（orzmc-spec 雏形）：数据模型与中间表示

- **目标**：抽出跨语言共用的纯数据契约，并定义统一的 CLI/产品面契约。
- **落点（Q2 已决）**：父仓库 `docs/spec/`，成熟稳定后再考虑下沉独立仓库 `OrzMC/orzmc-spec`。
- **交付物**（均落在 `docs/spec/`）
  - [`spec/data-model.md`](spec/data-model.md)：核心数据模型（`RootLayout` / `VersionManifest` / `VersionEntry` /
    `GameType` / `JavaRequirement` / `DownloadItem` / `LibraryRule` / `ProgressEvent` / `ClientLaunchPlan` /
    `ServerDeployPlan` / `ServerLaunchPlan` / `CachePolicy` / `InstallRecord`）+ **Python↔Swift 字段对照**。
  - [`spec/behavior.md`](spec/behavior.md)：行为契约 B1–B11。
  - [`spec/cli-surface.md`](spec/cli-surface.md)：CLI 命令面统一契约 + 冲突解决表 + 迁移清单。
  - [`spec/install-update.md`](spec/install-update.md)：安装/自升级/跨面安装（无 sudo / Shell 自动识别 / 补全 / 双渠道兜底）。
  - [`spec/conformance.md`](spec/conformance.md)：黄金样例格式与一致性套件契约。
- **验收**：python `orzmc/domain/*` 与 Swift `Game`/`MojangAPI` 的公共字段都能**无损映射**到该模型（`data-model.md` 字段对照总表）。
- **依赖**：Phase 0；`OrzMCKit` 类型已核验（Q1 已决）。
- **产出物状态**：☑ `docs/spec/` 建立 ☑ 数据模型 ☑ 字段对照表 ☑ 字段映射验证（76 例样例跑通）

### Phase 2 — 黄金样例 + 跨语言 conformance 套件

- **目标**：把「计划表」变成可断言的对象，防实现漂移。
- **交付物**
  - `docs/spec/fixtures/`：钉住快照（`version_manifest.json` / `versions/*.json`）——已落地。
  - `docs/spec/fixtures/<area>/`：`given→expect` 黄金样例（**76 例**：layout / version-resolve / java / verify / cache / download / client-plan / client-download / server-plan / server-launch / server-lifecycle / non-tty / progress / error / auth）。
  - `scripts/conformance/`：语言无关**运行器** `run.py` + **规范参考适配器** `reference.py`（子集 / Contains / Order / Count / Set 断言、点号路径、错误码）。
  - `python`：适配器断言 plan == 期望（复用 `orzmc` 内部 API）。
  - `kit`：适配器断言 `Game` 纯计划 == 期望。
  - 已接入：两个真实适配器（Python、Swift）均已跑通全部 fixtures。
- **验收**：参考适配器自检全绿（76/76）；两个真实适配器在 CI 跑 fixtures 全绿；**故意改坏一处能被红灯抓到**（负向用例）。
- **依赖**：Phase 1。
- **产出物状态**：☑ fixtures ☑ 期望输出 ☑ 运行器/参考适配器 ☑ Python 适配器 ☑ Swift 适配器 ☑ CI 接线

### Phase 3 — 引擎对齐与收敛

- **目标**：消除 Phase 2 暴露的差异，补齐行为契约。
- **交付物**
  - 行为契约文档（并入 spec）：SHA-1 校验、缓存 TTL/refresh 语义、小文件并发批量、
    大文件 `Range` 分块与 200 回退、重试退避、natives OS-arch 规则、Java 版本推导。
  - python：把内部「计划」阶段显式暴露为可测试/可复用接缝（现已有 `PathLayout` 纯函数基础）。
  - kit：确保 plan 生成可独立调用、可序列化。
  - 差异清单 + 逐条决策（谁改、为什么）。
- **验收**：Phase 2 全部矩阵绿；行为契约中每条都至少有一个跨语言用例。
- **依赖**：Phase 2。
- **产出物状态**：☑ 行为契约 ☑ Python 接缝 ☑ Swift 接缝 ☑ 差异清单清零（B1–B11 两侧全部对齐）

### Phase 4 — 前端组件化（方便二次开发）

- **目标**：把「基础功能组件」做成可独立复用/组合的稳定 API。
- **交付物**
  - python：维持库/应用双层（已达成），补齐公共 API 契约与文档；确保 6 阶段可单独调用。
  - swift/app/kit：延续本地 SwiftPM 模块化（`OrzMCFoundation/Launcher/Protocol/RemoteHosting/DesignSystem`），
    冻结稳定协议（如 `RemoteServerHosting`），引擎 `Game` 的公共 API 语义化。
  - 一份「二次开发指南」：如何只用引擎、如何只用计划阶段、如何接入新前端。
- **验收**：存在一个**最小示例**（Python 与 Swift 各一），仅依赖组件完成「解析→生成计划」而不启动游戏。
- **依赖**：Phase 3。
- **产出物状态**：☐ Python 公共 API 冻结 ☐ Swift 协议冻结 ☐ 二次开发指南 ☐ 双语言最小示例

### Phase 5 — 统一产品发布列车

- **目标**：对外形成统一产品认知，但不合并仓库/版本号。
- **交付物**
  - `parent:RELEASES.md`：各子件版本对应关系（product release train）
  - 父仓库统一文档索引（引擎/前端/规范/工具）
  - `site` 上统一产品介绍页（可选）
- **验收**：任意一次发版，`RELEASES.md` 能说明"本轮产品 = 哪些子件版本"。
- **依赖**：Phase 1 起即可并行（内容型）。
- **产出物状态**：☑ RELEASES.md ☑ 文档索引 ☐ 官网产品页

---

### Phase 6 — 跨平台收敛（D14：Swift 唯一 CLI 实现）

> **历史方案，已替代**：当前 CLI 方向见文首和 `two-cli-strategy.md` §6。以下进度保留作为当时记录。

| 步骤 | 内容 | 影响仓库 | 验收 |
|---|---|---|---|
| 6.1 | 依赖链去 Apple-only：`CryptoKit → Crypto`、`URLSession → FoundationNetworking`、`Shell` 放开到非 Windows | `lib/MojangAPI`、`lib/PaperMC`、`lib/OrzSwiftKit` | Linux 上 `swift build` 通过 |
| 6.2 | 平台外部工具收拢（`unzip` 等）、`app` 子系统改 macOS 限定并在其它平台给 `E_UNSUPPORTED` | `lib/OrzMCKit` | Linux 上 `orzmc` 可执行、`app` 返回 `E_UNSUPPORTED` |
| 6.3 | Linux CI 常态化（`swift:6.0` 容器）+ `accept_cli.py` 在 Linux 真跑 | `lib/OrzMCKit` | CI 绿；非 macOS 用例按规范 SKIP 或断言 `E_UNSUPPORTED` |
| 6.4 | Linux 资产进 `release.yml`（`orzmc-linux-{x86_64,arm64}`） | `lib/OrzMCKit` | 资产可下载、验收全绿 |
| 6.5 | Windows：`WinSDK` 分支 + `install.ps1` + 资产 | `lib/OrzMCKit` | 同 6.4 |
| 6.6 | 达标后 Python CLI 停迭代（维护模式→冻结），`docs/spec` 标注 Swift 为唯一实现 | `python`、`parent` | D14.1 四条全绿 |

**进度（2026-10-18）**

| 步骤 | 状态 | 证据 |
|---|---|---|
| 6.1 依赖去 Apple-only | ☑ | `PaperMC#5/#6`、`MojangAPI#8/#9`、`OrzSwiftKit#12/#13` |
| 6.2 平台工具收拢 / `app` 收口 | ☑ | `OrzMCKit#57`（`Game.PlatformTools`、非 macOS → `E_UNSUPPORTED`） |
| 6.3 Linux CI 常态化 | ☑ | `ci.yml` 的 `linux` job（lint + build + 91 单测 + 验收 20/20，缓存后 ~2 分钟） |
| 6.4 Linux 资产 | ☑ | **v0.14.0** 起有 `orzmc-linux-{x86_64,arm64}` + `SHA256SUMS` |
| 6.4+ 发布后自动验收 | ☑ | `release.yml` 的 `verify-linux`（真实资产 → 验收 → 安装/卸载全链路） |
| 6.5 Windows | ☐ | 需 `WinSDK` 分支、`/bin`→`cmd` 抽象、`install.ps1`、内置 zip/unzip |
| 6.6 Python 停迭代 | ☐ | 等 6.5 |

## 6. 进度与里程碑状态表

| 阶段 | 关键里程碑 | 状态 |
|---|---|---|
| Phase 0 | 计划文档落库 | ☑ 已完成（本文件） |
| Phase 0 | `product-architecture.md` | ☑ 已完成 |
| Phase 0 | 第 3 章决策评审通过 | ☐ 待评审 |
| Phase 1 | `docs/spec/` 规范建立 | ☑ 已完成 |
| Phase 1 | 数据模型 + 字段对照表 | ☑ 已完成（`data-model.md`） |
| Phase 1 | CLI/安装/行为/一致性契约 | ☑ 已完成（`cli-surface.md`/`install-update.md`/`behavior.md`/`conformance.md`） |
| Phase 1 | 字段映射验证（样例跑通） | ☑ 已完成（76/76） |
| Phase 2 | fixtures + 运行器/参考适配器 | ☑ 已完成（76/76 自检绿） |
| Phase 2 | Python 适配器接入 | ☑ 已完成（76/76） |
| Phase 2 | Swift 适配器接入 | ☑ 已完成（76/76，OrzMCKit CI） |
| Phase 2 | CI 接线 | ☑ 已完成（两侧 `--strict`：conformance + surface） |
| Phase 3 | 差异清零 + 行为契约 | ☑ 已完成（B1–B11 两侧对齐） |
| Phase 4 | 双语言最小示例 | ☐ 未开始 |
| Phase 5 | RELEASES.md | ☑ 已完成 |

> **2026-10-17 复核**：上表按实跑结果刷新（`check.py` / `surface.py` 两侧 0 漂移 / conformance 76×3 / 两侧 CI 已接）。
> 命令面与引擎语义的「一份规范约束两套实现」已可执行校验；剩余未闭环项见 §7 待办与 `behavior.md` B8/B10。

---

## 7. 开放问题（推进前须清）

| # | 问题 | 影响 | 建议默认 | 状态 |
|---|---|---|---|---|
| Q1 | `OrzMCKit` 仓库是否可读/可改？（决定 Phase 1 能否核对 Swift 类型） | 解阻塞 Phase 1 | ✅ 已确认：可访问（`main`），已浅克隆核验；注意其引擎依赖 `MojangAPI`/`PaperMC`/`OrzSwiftKit` 在个人仓库 | ✅ |
| Q2 | `orzmc-spec` 落点？ | 决定 Phase 1 落点 | ✅ 已决：**父仓库 `docs/spec/`**，成熟后再下沉独立仓库 | ✅ |
| Q3 | `OrzMCKit` 如何定位？ | 治理与复用 | ✅ 已决：**Swift 可复用基础组件**（非 App 私有引擎），服务 Swift CLI 与 GUI | ✅ |
| Q4 | app 仓库 `.gitmodules` 已空、且曾移除 OrzMCKit 子模块——是否要恢复登记以避免"引擎游离"？ | D5 具体做法 | ✅ 已决：**登记为父仓库子模块**（`OrzMCKit`，路径 `swift/lib/OrzMCKit/`，`main`，钉 `e302d4e`） | ✅ |
| Q5 | spec 数据模型用 JSON Schema 还是「Markdown + JSON 样例」起步？ | Phase 1 工作量 | ✅ 已决：先 **Markdown + JSON 样例**（已落 `docs/spec/data-model.md`），稳定后再补 Schema | ✅ |
| Q6 | conformance 是否要求 Swift 侧也进父仓库 CI（跨仓库触发）？ | Phase 2 复杂度 | ✅ 已决：**各实现仓库 CI 内跑**——OrzMCKit CI 检出父仓库 fixtures 后跑 `run.py --strict`；父仓库只做状态汇总 | ✅ |
| Q7 | “伞内引擎版本”定为 tag（`0.0.6`）还是分支 HEAD？子模块钉 HEAD，app 的 `Package.resolved` 钉 tag，当前不一致 | Phase 2/3 对齐 | ✅ 已决：**HEAD 制（B）**——子模块与 app 都跟随 `OrzMCKit` 的 `main` HEAD（app 改用 `branch = main`），因需快速迭代 | ✅ |

---

## 8. 风险与缓解

| 风险 | 影响 | 缓解 |
|---|---|---|
| 过度抽象：spec 比实现还重 | 拖慢两条产品线 | 先只覆盖「计划表」纯数据，行为契约按需增补 |
| spec 漂移（实现偷偷偏离） | 一致性套件失效 | fixtures 进 CI，差异即红灯；spec 自身带版本号 |
| 单点维护者带宽（单人项目） | 计划搁置 | 分阶段可独立交付；Phase 5 内容型可与 Phase 1 并行 |
| 跨仓库改动难协调 | PR 割裂 | 用父仓库「版本列车」记录一次产品变更涉及哪些子件 PR |
| 方案被误读为"必须合并仓库" | 走错方向 | 第 3 章 D1 + 第 1.4 节非目标显式排除 |

---

## 9. 上下文包（关键源文件清单，供后续会话按需读取）

> 新会话续接时，读本文件 + 下列文件即可，**不要**整仓扫描。

**python 引擎与分层**
- `python/AGENTS.md`（单一事实来源：分层/缓存/进度/下载并发/发布链路）
- `python/orzmc/orzmc/domain/{types,paths,java,launch,libraries,options}.py`
- `python/orzmc/orzmc/core/{mojang,fabric,forge}.py`、`core/client/*`、`core/server/*`
- `python/orzmc/orzmc/services/{client,server,versions,downloader,java}.py`
- `python/orzmc/orzmc/__init__.py`（公共 API 契约）

**app 前端与引擎边界**
- `swift/app/README.md`、`swift/app/OrzMC/Common/documentation.docc/Architecture.md`
- `swift/app/Package.swift`（本地 SwiftPM 模块划分）
- `swift/app/OrzMC/Launcher(MacOS)/Controller/{GUIClient,GUIServer}.swift`（引擎适配器，看 `Game`/`MojangAPI` 用法）
- `swift/app/OrzMC/Launcher(MacOS)/Model/{GameModel,GameCatalogService,GameLaunchService,JavaRuntimeService,SettingsModel}.swift`
- `swift/app/OrzMC.xcodeproj/project.pbxproj`（外部包：`OrzMC/OrzMCKit`、`OrzGeeker/OrzSwiftKit`、`OrzGeeker/OrzAppUpdater`、`OrzMC/ExarotonAPI`）
- `swift/app/Sources/OrzMCRemoteHosting/RemoteServerHosting.swift`（稳定协议示例）
- `swift/app/Package.resolved`

**父仓库与先例**
- `README.md`、`.gitmodules`
- `plugin/docs/architecture.md`（orzmc-api 分层先例）
- `backup/upstream/thanos` ↔ `backup/spec` ↔ `backup/java`/`backup/rust`（多实现 + 规范对齐先例）

---

## 10. 变更记录

| 日期 | 变更 | 作者 |
|---|---|---|
| 2026-10 | 初始草案：核验现状、确立 D1–D6、列出 Phase 0–5 与开放问题 | — |
| 2026-10-13 | Phase 0：产出 [`product-architecture.md`](product-architecture.md)（分层/依赖/治理） | pi |
| 2026-10-13 | 决策 Q1（OrzMCKit 可访问）+ 新增 D7（一个 `orzmc`、CLI+GUI 两面、共核、互相安装/打开）/ D8（OrzMCKit 定位） | pi |
| 2026-10-13 | 决策 Q2（规范落 `docs/spec/`）/ Q3（OrzMCKit=Swift 可复用基础组件）/ Q5（Markdown+JSON 起步）；Phase 1 启动，产出 `docs/spec/` | pi |
| 2026-10-13 | Phase 1 规范草案完成（`data-model`/`behavior`/`cli-surface`/`install-update`/`conformance`） | pi |
| 2026-10-13 | 清 待定：`--root-dir/--verbose` 全局、`--json`、`--auth` 纳入、`server` 默认 vanilla、CLI 支持 AI 调用（D9）；Windows 落点 `%LOCALAPPDATA%\Programs\orzmc`、引入 `beta` 渠道、GUI 计划中；布局一次性对齐不迁移、arch 支持 x86 | pi |
| 2026-10-13 | 定稿 `--json` 信封（`cli-surface.md` §6.1：`{ok,command,data,error}`）；`capabilities` / `orzmc mcp` 列为**计划、低优先级** | pi |
| 2026-10-13 | Phase 2 启动：产出 `docs/spec/fixtures/`（26 样例 + 快照 + schema）与 `scripts/conformance/{run.py,reference.py}`（语言无关运行器 + 参考适配器，自检 26/26 绿） | pi |
| 2026-10-13 | Python 适配器接入：`OrzPythonMC#32` 新增 `orzmc/tests/conformance/adapter.py`（26/26 绿，6 平台 CI 过） | pi |
| 2026-10-13 | **Q4 已决**：登记 `OrzMCKit`（`OrzMC/OrzMCKit`，`main`，钉 `e302d4e`）为父仓库子模块；核实 `MojangAPI`/`PaperMC` 已入组织 | pi |
| 2026-10-13 | 依赖 URL 统一迁到组织规范路径（`OrzMC/MojangAPI`、`OrzMC/PaperMC`、`OrzMC/ExarotonAPI`、`OrzMC/OrzMCKit`、`OrzMC/OrzMCApp`，含 `SUFeedURL`）；明确本地覆盖仅供开发态（D10） | pi |
| 2026-10-13 | **Q7 已决（B/HEAD 制）**：伞内引擎版本 = `OrzMCKit` `main` HEAD；`app` 的 SwiftPM 依赖改用 `branch = main` | pi |
| 2026-10-13 | **D11**：外部 Swift 依赖也改 HEAD 制（`OrzMCKit` → `MojangAPI`/`PaperMC`/`OrzSwiftKit` 用 `branch: main`） | pi |
| 2026-10-13 | Swift 基础①：`OrzSwiftKit` 新增 `CacheKit`（统一元数据缓存，D-c；PR #2 已合，CI 绿）；放宽 OrzGeeker 保护（关 `enforce_admins`） | pi |
| 2026-10-13 | Swift 基础①(续)：`OrzSwiftKit` 新增 `RuntimeKit`（Java 获取原语，D-b）与 `TransferPolicy`（B2 纯策略）（PR #3 已合，CI 绿） | pi |
| 2026-10-13 | Swift 基础②（`MojangAPI`）：渠道归一 + 真实清单离线解码 + `JavaRequirement`；消费 `CacheKit` 落盘缓存（D-c/D12，CI 绿） | pi |
| 2026-10-13 | Swift 引擎③起步（`OrzMCKit`）：`GameType` 四值 + 能力矩阵 + `serverJarName`；新增规范对齐的 `GamePlan.layout` 纯计划契约（D-a，strangler-fig） | pi |
| 2026-10-13 | Swift 引擎③续：`GamePlan.planClientLaunch`（B6 纯计划，含 `VersionPlan`/rules/令牌/classpath） | pi |
| 2026-10-13 | Swift 适配器④：`OrzMCKit` `ConformanceAdapter` 26/26 绿；OrzMCKit CI 新增 `conformance` job（Q6） | pi |
| 2026-10-13 | Phase 3：`GameDir` 改为**委托 `GamePlan` 的兼容层**（路径切规范布局，CLI/app 无需改动）；Swift 引擎布局对齐 | pi |
| 2026-10-13 | `OrzMCApp` 新增**构建校验 CI**（xcodebuild build），验证布局切换后 app 仍可编译（绿） | pi |
| 2026-10-13 | 运行时：`JavaRuntime` 托管 JRE（B5）接入引擎（服务端/客户端/CLI/GUI），移除 `which java`；修 `OrzAppUpdater` 平台声明并发 0.0.3 | pi |
| 2026-10-13 | 网络层统一：`OrzSwiftKit` 新增 `TransferKit`（B2，URLSession），**移除 Alamofire**（Swift 侧不再有三方 HTTP 客户端） | pi |
| 2026-10-13 | `TransferKit` 新增**断点续传**：`.part` 持久化 + `Range` 续传（单流与 4 路分块均支持） | pi |
| 2026-10-13 | `TransferKit` 新增**结构化进度 `TransferProgress`**（B8）：单流报 `bytes`、批量报 `count` | pi |
| 2026-10-13 | 一致性扩到服务端：新增 `server-plan/`（`planServerDeploy`，31 例）；Swift/参考/Python 三适配器均实现（OrzMCKit `507d467`、`OrzPythonMC#33`） | pi |
| 2026-10-14 | B7 进程原语：`OrzSwiftKit` 新增 `ProcessRunner`/`ManagedProcess`（优雅停止 → SIGTERM → SIGKILL、退出码归一、`onLine` 透传；含测试） | pi |
| 2026-10-14 | B7 接线：引擎 `Server` 生命周期切到 `ManagedProcess`（CLI 前台等待 + 打印退出码；app `GUIServer` 返回 `ManagedProcess`） | pi |
| 2026-10-14 | B9 非 TTY：CLI 不阻塞——显式版本命中即用/找不到报错、否则最新 release；用户名默认 `guest`；不做交互式授权 | pi |
| 2026-10-14 | B11 错误语义：CLI 把底层错误归一为用户可读信息，写 stderr、退出码 1 | pi |
| 2026-10-14 | `planServerLaunch` 样例（31 例）+ **服务端启动参数跨实现统一**（userJvm→-Xms/-Xmx；nogui→userArgs→--forceUpgrade）；Swift `Server+Launch` 去 `-server`/`--pidFile` | pi |
| 2026-10-14 | **退役 `GameDir`**：路径统一到 `GamePlan`（`GamePlan+Paths` 便捷 API）；OrzMCKit CLI 与 app 调用点全部迁移 | pi |
| 2026-10-14 | B2 硬化：`TransferKit` 引入可注入 `TransferTransport` + 离线测试（单流/4 路/200 回退/断点续传/校验） | pi |
| 2026-10-14 | 产品伞治理：`RELEASES.md`（发版组合）+ `scripts/verify/check.py`（登记表一致性 + 一致性自检）+ 父仓库 CI | pi |
| 2026-10-14 | Phase 4 前端收敛：引擎抽出共用 `Client.launchClient()`（参数→托管 JRE→受管进程），CLI `Launcher` 与 app `GUIClient` 共用 | pi |
| 2026-10-14 | 一致性扩到类型/自定义 root：新增 `layout/fabric-1.20.4-custom-root`、`layout/forge-1.20.4-windows`（**31 例**） | pi |
| 2026-10-14 | **D13：Swift `orzmc` CLI 发行化** —— 发版基建（release-please + tag→macOS 二进制资产 + SHA256SUMS）+ 一键安装器 `scripts/install.sh` + README（`OrzMCKit#6`） | pi |
| 2026-10-15 | 规范 `docs/spec/auth.md` 定稿（Microsoft 设备码流程 / 令牌 / 错误码）；两端离线实现 + `auth/*` 20 例 | pi |
| 2026-10-15 | 规范 `cli-surface.md` §8.2 定稿（`orzmc mcp`，stdio JSON-RPC 2.0）；Python/Swift 两端 `orzmc mcp` 实现 | pi |
| 2026-10-15 | 一致性再扩：运行器新增 `absent` 断言；`planLayout` 无 `type` 省略 server 字段；`planClientLaunch`/`planClientDownload` 版本源统一为显式 `given.version`（三适配器 **76/76**） | pi |
| 2026-10-15 | 命令面单一化（路线 A）：`cli-surface.json` 机器可读 manifest + `scripts/verify/surface.py`（结构自检接 CI；`deviations` 收敛 backlog；`--strict` 只对未声明漂移失败）；Python/Swift 各收敛一批（server demo/online-mode、jvm-opts、remove --yes、self-uninstall --root-dir 等） | pi |
| 2026-10-17 | app Phase A：GUI 收回成纯适配器——服务端四类型走 `Game/Server/Deploy/*`、进度改 `Game.LaunchProgress`（B8 语义）、Java 只认托管 JRE `java/<major>`（删除系统 JDK 探测与手动下载） | pi |
| 2026-10-18 | **CLI 契约 0.2**：`cli-surface.md` 新增 §4.5（`completion` 全契约：shell 只读环境变量、落点/幂等/`E_UNSUPPORTED`/`data.hint`、禁框架自带补全开关）、解析错误退出码归一为 1、错误一律 stderr、`-h` 等价；`behavior.md` B9 定稿「非 TTY 破坏性操作缺 `--yes` → `E_CANCELLED`」、B11 补退出码/流规则；`frontends.md` F6 补全细则（禁改执行策略/禁进程探测）；`conformance.md` §12 CLI 行为验收（acceptance）分组。Python 侧落地并新增 `scripts/accept_cli.py`（源码 + 冻结二进制，CI 双接线）；Swift 待对齐清单见 §10.1 | pi |
| 2026-10-18 | **Swift 侧对齐 CLI 契约 0.2**：非交互 `remove`/`uninstall`/`app uninstall` 缺 `--yes` → `E_CANCELLED`；`completion install` 补 `data.hint`、未知 shell → `E_USAGE`、powershell/pwsh → `E_UNSUPPORTED`、登记 `completion_file`、`pwsh` 回显请求值；安装器 `ORZMC_NO_COMPLETION=1`；新增 `OrzMCKit/scripts/accept_cli.py`（与 Python 侧同分组同语义）+ CI `cli-acceptance`。同轮：Python `--json` 无子命令 → `E_USAGE`、`remove` 未装版本 → `E_NOT_FOUND`（两端一致）；Python README 与 GitHub Pages 同步 | pi |
| 2026-12-12 | **规范 0.3：B12 客户端直连**（issue `#337`）：`client --server/-s` + `--connect-mode auto\|quick-play\|legacy`；参数族按版本分界 **1.20**（≤1.19 `--server/--port`，≥1.20 `--quickPlayMultiplayer`，不传 `--quickPlayPath`），依据官方客户端 `Main` 反编译取证（1.19.4 / 1.20 / 1.20.4 / 26.3）；`ClientLaunchPlan` 增 `connect`、`gameArgs` 末尾承载产物参数；`cli-surface.json` 加选项 + `deviations` 标两侧 `missing`（规范先行，实现待补）；`reference.py` 同步实现 | pi |
