# PluginTemplate 推进状态

> 更新时间：2026-11-29
> 代码仓库：[OrzMC/PluginTemplate](https://github.com/OrzMC/PluginTemplate)
> 父仓库集成路径：`tools/PluginTemplate`
> 当前子仓库 main：`67d3aaa`（**`v1.0.0` 已发布**：GitHub Release / Hangar / Modrinth 同一 JAR `8160d4f8…`；M3 全部验收通过，进入维护模式）
> v1.0.0 范围：Paper 26.3 + Folia 26.3；GitHub Releases + Hangar + Modrinth

## 已完成

| 阶段 | 内容 | 证据 |
|---|---|---|
| P0/P1 | Java 25、Gradle 多模块、Core/Paper 分层、plugin.yml、生命周期基线；Paper 26.3 build 263 隔离真机验收 | 子仓库 `docs/real-server-acceptance.md` |
| P2.1–P2.4 | ResourceScope、模块生命周期回滚/关闭、Typed Config、Paper YAML adapter、Lifecycle API/Brigadier 命令、原 Paper/Async scheduler 基线 | 子仓库 PR #4/#6/#8/#9 |
| P3 | JUnit/MockBukkit、Paper 26.3 smoke、nightly latest-STABLE、EULA 双门禁、JAR inspection、Dependabot、CodeQL | 子仓库 CI/CodeQL 历史运行记录；nightly Paper 首次成功 #46136136828 |
| P4.1–P4.3 | 安全项目初始化器、生成项目构建/JAR 验证、tag 驱动 GitHub Release（手动 workflow 仅 build） | 子仓库 PR #29–#31 |
| P5.1–P5.4 | ownership manifest、只读 planner、三方合并、事务式 staging、隔离 worktree/PR publisher、真实生成项目验收与缺陷修复 | 子仓库 PR #32–#41；真实验收记录 |
| P5.5.1–P5.5.4 | provenance、只读 Project Registry、GitHub 只读发现、版本 drift report、多项目 Registry disposable 验收 | 子仓库 PR #42–#50 |
| P5.6 | 只读多项目升级规划，串联 Registry、pinned drift 与三方 planner | [子仓库 PR #51](https://github.com/OrzMC/PluginTemplate/pull/51)，merge `cd9d060`；CI #46259549763 + CodeQL #46259549725 success |
| P5.6.1 | 七项目端到端 planner acceptance：plan_ready/current/blocked/unknown、冲突候选、共享 base comparison、项目文件/HEAD/worktree 位级不变 | [子仓库 PR #54](https://github.com/OrzMC/PluginTemplate/pull/54)，merge `07154a3`；CI 与 CodeQL 均通过；[验收记录](https://github.com/OrzMC/PluginTemplate/blob/main/docs/acceptance/p5-6-1-multi-project-planner.md) |
| P2.5 初始实现与证据文档 | Paper/Folia 共用 Global/Region/Entity/Async one-shot scheduler；任务归属 Module ResourceScope；配置 reload I/O 异步执行并按 sender context 回送；补齐 Folia audit、runtime acceptance 和 smoke 证据 | [子仓库 PR #56](https://github.com/OrzMC/PluginTemplate/pull/56)，merge `f7a7856`；[文档 PR #57](https://github.com/OrzMC/PluginTemplate/pull/57)，merge `ee2cf4f`；CI #46263737110/#46264280233、CodeQL #46263737149/#46264280249 均通过 |
| 本地质量门禁（macOS） | `resolve_checkout` 改为与 resolved workspace root 比较：先前只要 workspace 祖先含符号链接（macOS `tempfile` 的 `/var`、`/tmp -> /private/tmp`）就误判 `unsafe_checkout_path`，导致 P5.5 registry/drift/planner 11 个测试在本机必挂而 Linux CI 全绿。修复后本机 `python3 -m unittest discover -s tests -p 'test_*.py'` = **90 tests OK** | [子仓库 PR #66](https://github.com/OrzMC/PluginTemplate/pull/66)，merge `02f9ee8`；CI（build/paper-smoke/folia-smoke/Analyze Java）与 CodeQL 全绿 |
| P2.5 Paper smoke | Paper 26.3 build 263、Java 25：插件启用、`/template`、reload、正常关闭、退出码 0 | CI #46263737110 / paper-smoke |
| P2.5 Folia smoke | Folia 26.3 build 29、Java 25：插件启用、`/template`、reload、正常关闭、退出码 0；仅在 disposable JAR copy 注入测试用 `folia-supported: true`，原始产物不变 | CI #46263737110 / folia-smoke；[验收流程](https://github.com/OrzMC/PluginTemplate/blob/main/docs/folia-acceptance.md) |
| P4.4 Hangar + Modrinth 发布集成 | Hangar Publish Plugin 0.1.4、Minotaur 2.10.0；stable `vX.Y.Z` tag-only 发布；同一 JAR 上传；缺少项目变量/Token fail-closed；独立 Python preflight 和真实 subprocess 回归测试 | [子仓库 PR #62](https://github.com/OrzMC/PluginTemplate/pull/62)，merge `1b7d97e`；[PR #64](https://github.com/OrzMC/PluginTemplate/pull/64)，merge `34a31c1`；CI #46268852947、CodeQL #46268852948 均通过；[发布说明](https://github.com/OrzMC/PluginTemplate/blob/main/docs/release.md) |

## Folia sender-context 交互验收（2026-11-29）

在本地一次性 Folia 26.3（build 29 / Temurin 25.0.5.1）上，用 headless mineflayer 客户端（协议 1.20.6，
经 ViaVersion 5.12.3 + ViaBackwards 5.12.3 桥接 26.3）以离线 OP 身份执行：

- **玩家命令回复 PASS**：`/template reload` 在跨 region 传送（x=1.5 → 512.5）前后都完整收到
  “Reloading configuration...” + “Configuration reloaded.”；全日志 wrong-thread/region-violation/
  `IllegalStateException`/插件异常均为 **0**；服务器干净关闭、退出码 0。证据见子仓库
  `docs/folia-acceptance.md` 的「Interactive sender-context evidence」。
- **命令方块回复 BLOCKED**：26.3 已移除 `/data`，`setblock … {…}` 的 block-entity NBT 不生效，
  桥接客户端的 `update_command_block` 包也无效 —— 无法在无 GUI 客户端的情况下给命令方块编程。
  因此不标记通过；补齐需要真实 26.3 客户端。
- 顺带记录的可复用结论：桥接的 `1.21.9/1.21.4/26.1` 客户端会被 `invalid_player_movement` 秒踢，
  `1.20.6/1.19.4/1.16.5` 可保持会话；Folia 控制台的 `execute if block` 会 NPE，方块检查要由玩家执行。

### Folia 支持已收口（2026-11-30）

- **命令方块是平台限制，不是插件缺陷**：Folia 官方 FAQ 列出被禁用的命令族（Data/Function/Clone/Item/Loot/Tag/Team/Trigger…），
  维护者在 PaperMC/Folia#429、#473 明确说明命令方块被"根本性禁用"（区域线程执行不安全，属有意为之），#387/#485 特性请求
  closed as not planned。实测吻合：同 fixture 同供电，Paper 26.3 `SuccessCount=1` 并输出、Folia `SuccessCount=0`。
  因此该用例对 Folia 记为 **N/A**；`BlockCommandSender` 回复路径只在 Paper 侧有意义。
  （另纠正：不是"26.3 移除了 /data"，而是 Folia 禁用了 Data 命令；Paper 26.3 仍有。）
- **P2.5–P2.7 全部通过**：live harness（Global/Region/Entity/Async、实体退休、跨 region EntityScheduler 连续性）+
  交互式玩家用例（headless mineflayer 经 Via 桥接，跨 region 前后都收到 `/template reload` 回复，零线程违规）。
- **最终门槛 PASS**：真实发布 JAR 同时跑 Paper 26.3 build 263 与 Folia 26.3 build 30，**SHA-256 相同**
  （`db452ceb…`），`folia_test_metadata_injected: false`，两端插件启用/命令/reload/干净关闭均通过。
  据此真实 descriptor 声明 `folia-supported: true`（子仓库 PR #70）。

## 平台元数据对齐（2026-11-30）

子仓库新增权威清单 `docs/platform-listings.md` 与只读审计 `scripts/platform_audit.py`（10 个离线单测），
用于证明 Hangar/Modrinth 页面"现在是什么"：

```
python3 scripts/platform_audit.py        # 0=对齐 1=漂移 2=审计跑不了
```

首次审计后维护者已手工修正网页字段，复跑审计确认：名称、分类 `dev_tools`、许可证 MIT、一句话简介、关键词、
源码/Issue 链接、`PAPER` 26.3、版本渠道 `Release` **全部对齐**；`SUPPORTS_FOLIA` 已启用。

**项目图标已入库**（子仓库 PR #77，`6004afe`）：`assets/branding/icon.png`（1254×1254 单一高分辨率资产，已剥离供给侧 `caBX` 内容凭证；README 顶部居中展示，维护规则见 `assets/branding/README.md`）。平台图标无 API，已由维护者手工上传：**Hangar 已生效并人工比对**（`hangarcdn…/avatars/project/7932.webp`），**Modrinth 审核中**；审计会校验 `avatarUrl`/`icon_url`。

**页面同步已跑通**：Hangar 主页（891 字符）与 Modrinth `description`/`body` 均来自 `docs/platform-listings.md`；此前 401 的根因是**鉴权方式**（API key 不能直接当 Authorization 头，须先 `POST /api/v1/authenticate` 换 JWT），已按 `OrzMC/RealTime` 的 `hangar-page.sh` 对齐。复跑 `python3 scripts/platform_audit.py` → **aligned（exit 0）**。

**M3 验收（前四项，2026-11-30）**：证据见子仓库 `docs/acceptance/m3-v1-quality.md`。
全新 clone（`36a5261`）→ 初始化 `OrzMC Demo Plugin`（命令 `demo`）→ `./gradlew --no-daemon clean check build`
（JUnit 33 全过）→ JAR 检查通过（无 `cn/orzmc/template` 残留）→ **Paper 26.3 build 263 与 Folia 26.3 build 30
同一 JAR 双端 smoke 均 `passed`** → 干净 agent（`claude -p`，无上下文）独立跑通 119 个 Python 测试并自行判断下一步。
过程中发现并修复 D10（生成项目 smoke 写死 `template` 命令）、D11–D14（README/脚本/AGENTS/测试独立性）。

**`v1.0.0` 发布（2026-11-30）**：tag `v1.0.0` → 子仓库 `cdb237c`，`release.yml` run 46386858433 全部步骤 success。
GitHub Release 资产 `OrzMCPluginTemplate-1.0.0.jar` 35,998 B `sha256:8160d4f8…`；Hangar 版本 1.0.0（`Release` 渠道 / PAPER 26.3）
文件 SHA-256 **与 GitHub 相同**；Modrinth 版本 ID `YtOsCTk5` 上传受理（项目仍在审核，公开页待通过）。
不发布的手工构建产出**同一 SHA-256**，可复现。详见子仓库 `docs/acceptance/m3-v1-quality.md` §6。

**`v1.0.1` 已发布（2026-11-30，首个自动带说明的版本）**：tag `v1.0.1` → 子仓库 `1843e49`，run 46393573037 全绿。
三个目的地共用同一 JAR（35,998 B `sha256:832ba077…`）：GitHub Release 正文、Hangar 版本 changelog（869 字符）、
Modrinth 版本 `rsqJ1Pca` 均为 `CHANGELOG.md` 的 1.0.1 小节；Hangar 主页与 Modrinth 描述/正文同步后复读校验通过。
`template-manifest.json` 的 `template.version` 同步为 `1.0.1`。

**生成项目可用性修复（2026-11-30）**：`sync_platform_pages.py` / `platform_audit.py` 改为从仓库变量
（`HANGAR_PROJECT_ID` / `MODRINTH_PROJECT_ID`）解析目标，缺省才回落到模板 —— 此前新生成的项目发版会把**模板的**
市场页面当成目标（页面同步已改为必过，因此会直接发版失败）。`docs/initializer.md` 增加「生成项目后的首次发版」清单。

**发版内容规范化（2026-11-30）**：新增 `CHANGELOG.md`（面向用户）与 `scripts/release_notes.py`。现在打 tag 时
先提取对应版本小节，缺失即**发版失败**；同一段文字写入 GitHub Release 正文、Hangar 版本 changelog、Modrinth 版本
changelog；项目概览页（`docs/platform-listings.md`）同步改为必过，并在写完后复读两平台校验。`1.0.0` 的 GitHub 正文
已回填；Hangar 版本说明无 API（405，网页走 internal `saveDescription`）；Modrinth 审核中读取/编辑均 404。为此新增 `version-notes-backfill.yml`：每日重试，审核期记 `pending`，平台一恢复就自动写入，无需人工重试。

**长文本改为发版同步**（`scripts/sync_platform_pages.py`）：以 `docs/platform-listings.md` 为准，tag 发布后自动
`PATCH` Hangar 主页与 Modrinth `description`/`body`（`continue-on-error`），也可手动 `gh workflow run marketplace-pages.yml -f apply=true`。
首次执行结果：**Modrinth 同步成功（200）**；**Hangar 返回 401 —— `HANGAR_API_TOKEN` 缺 `edit_page`**，需维护者补权限后重跑。
Modrinth 项目 `khS9imv8` 仍在审核，公开 API 404（审计记为 unavailable）。

## 尚未完成 / 当前阶段

P2.6/P2.7 已完成：source scan + MockBukkit 回归（PR #58）、live scheduler harness（PR #59）、跨 region EntityScheduler（PR #60）、玩家 sender-context 交互验收（2026-11-29，headless 经 Via 桥接）、同 JAR 双端门槛（Paper 26.3 build 263 / Folia 26.3 build 30，SHA-256 一致、`folia_test_metadata_injected: false`）。命令方块按 Folia 平台限制记为 N/A。`folia-supported: true` 已随 PR #70 进入真实 descriptor。P4.4 真实发布已用 `v0.0.1` 完成。

| 阶段 | 任务 | 退出条件 |
|---|---|---|
| P3 收敛 | 核对 Dependency Graph、Dependabot、Secret Scanning、Push Protection 等仓库安全设置 | **已完成（2026-11-30）**：Dependabot alerts ✅、Dependabot security updates ✅、Secret scanning ✅、Push protection ✅；**Dependency Graph 已由维护者手动开启**，`dependency-submission.yml` 重跑 **success**（run 46339424825，SBOM 97 个包），PR 上 `submit-gradle` 也绿；`non-provider patterns` / `validity checks` 仍 disabled（当前层级不可用） |
| P4.4 | Hangar + Modrinth 发布实现与真实发布 | **已完成**：`v0.0.1`（tag → commit `9155ef3`，run 46346047024 全步骤成功）产物 SHA-256 `4f19045f…` 在 GitHub Release 与 Hangar（channel `Release`、PAPER 26.3、`reviewState: reviewed`）一致；Modrinth 已上传 version `KJwvrmID`（project `khS9imv8`），**项目尚未公开可解析（待维护者上架）** |
| M3 | 新项目/Agent 独立接手验收、v1.0.0 发布 | 全新 clone 初始化、构建、测试、Paper/Folia 验收、三平台发布和 HANDOFF 全通过 |

## 当前配置约定

- Core 只依赖普通 Java 类型；不引用 Bukkit/Paper/Folia。
- Paper adapter 使用 Paper 26.3 与 Folia 26.3 共用的 Global/Region/Entity/Async Scheduler API。
- Entity work 使用 EntityScheduler；Location/block work 使用 RegionScheduler；全局协调使用 GlobalRegionScheduler；文件/网络 I/O 使用 AsyncScheduler。
- 异步工作不得访问 Bukkit/Paper 世界、方块、实体、背包或其他服务端状态。
- 配置 reload 的文件 I/O 在线程池执行；回复分别回到实体 scheduler、命令方块所在 region 或 console global scheduler。
- scheduler task handle 归属发起模块的 ResourceScope；模块停止时取消待执行任务。
- **`plugin.yml` 已声明 `folia-supported: true`**（P2.5–P2.7 通过 + 同 JAR 双端门槛 PASS 之后）。Folia smoke 现在直接用真实产物运行，`folia_test_metadata_injected` 恒为 false。
- 模板升级仍严格只读规划/人工审核 PR；不自动 apply、不自动合并、不操作生产服务器。

## EULA 自动化

维护者已明确接受 Minecraft EULA，并在组织级 Variables 配置 `MINECRAFT_EULA_ACCEPTED=true`。Paper/Folia workflow job 与 Python runner 均执行独立 fail-closed 校验。CI 使用一次性隔离目录和本地专用端口，不读取生产服世界、配置或密钥。

## 下一步

1. ~~P2.6/P2.7 + `folia-supported`~~：已完成（玩家 sender-context 验收 + 同 JAR 双端门槛 PASS）。
2. P3：安全设置已全部核验完成（Dependency Graph 开启后 Dependency Submission 已转绿）；只剩 `non-provider patterns` / `validity checks` 不可用，无需处理。
3. P4：已用 `v0.0.1` 完成真实三平台发布并核对 SHA-256；剩两项人工动作 —— Modrinth 项目上架、视 Folia 支持公告再决定是否启用 Hangar `Supports Folia` 标签。
4. M3：全新项目初始化、Agent 独立接手验收；Paper/Folia + 三平台发布均有证据后发布 v1.0.0 并冻结进入维护模式。

## 不变约束

- 不修改 `tools/RealTime`、`plugin`（OrzMCPlugin）或其他下游项目。
- 不连接或修改生产服务器。
- 不启用自动升级合并或生产部署自动化。
- 无真实证据不勾选完成。
