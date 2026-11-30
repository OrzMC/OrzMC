# PluginTemplate 推进状态

> 更新时间：2026-11-29
> 代码仓库：[OrzMC/PluginTemplate](https://github.com/OrzMC/PluginTemplate)
> 父仓库集成路径：`tools/PluginTemplate`
> 当前子仓库 main：`149d1f4`（Hangar/Modrinth 发布集成、fail-closed 验证、多项目 Registry 验收、macOS 本地门禁修复、headless Folia 交互验收证据已合并）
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

### 命令方块用例：工具链已解决，卡在 Folia 执行（2026-11-30 补充）

- 无 GUI 客户端也能编程命令方块：`query_block_nbt` 读 NBT（替代 26.3 已移除的 `/data`），
  `bot.setCommandBlock()`（与 GUI 同一个包）写入 `Command`，读回确认。
- `setblock … {…}` 的 block-entity NBT 在 26.3 不生效，所以命令行编程不可行、数据包可行。
- **同一 fixture 对照**（同区块红石已验证正常）：Paper 26.3 build 263 `powered=1 SuccessCount=1` 并在控制台输出；
  Folia 26.3 build 29 `powered=1 SuccessCount=0`，命令方块完全不执行。根因未知（区域/红石上下文或 Folia 26.3 问题）。
- 因此该用例仍是 **BLOCKED**，但阻塞点已从"缺客户端"变为"Folia 不执行"；下一步尝试由玩家放置红石供电（此前
  服务端拒绝了 bot 的放置），或按 Folia 上游问题排查。

## 尚未完成 / 当前阶段

P2.6 源码审计与 MockBukkit 回归测试已通过子仓库 PR #58 合并（`9146338`）；P2.7 live Folia scheduler harness（PR #59）及跨 region EntityScheduler 验证（PR #60）均已合并。最新 PR #62 的 CI #46268280019 与 CodeQL #46268280047 均通过，包含 Paper 26.3 与 Folia 26.3 smoke。Folia 26.3 build 29 已验证 Global/Region/Entity/Async、region block read、实体任务、实体退休回调，以及 teleportAsync 跨 region 后复用 captured EntityScheduler。玩家命令回复已于 2026-11-29 用 headless 客户端验收通过；仍待命令方块 region 回复（26.3 命令面阻塞，需真实客户端）与真实 descriptor 最终验收，步骤见子仓库 `docs/folia-interactive-acceptance-handoff.md`。P4.4 发布实现与 fail-closed subprocess 验收已完成；真实项目 ID/Token 尚未配置，因此没有执行真实市场上传。

| 阶段 | 任务 | 退出条件 |
|---|---|---|
| P2.6 | 完成全量 Folia 线程安全审计；补足实体退休/取消竞态、玩家命令上下文、region 调度和跨区域状态测试 | Paper/Folia API 调用点与共享状态均有审查证据；自动化测试通过（玩家命令上下文 2026-11-29 已验证；命令方块上下文阻塞于 26.3 命令面） |
| P2.7 | 完整 Folia 26.3 运行时验收 | 玩家 EntityScheduler、RegionScheduler、Global/Async、退休回调、模块关闭、无线程违规；同一真实候选 JAR 在 Paper/Folia 均通过（玩家跨 region 回复已验证；命令方块 region 回复待真实 26.3 客户端） |
| P3 收敛 | 核对 Dependency Graph、Dependabot、Secret Scanning、Push Protection 等仓库安全设置 | **已完成（2026-11-30）**：Dependabot alerts ✅、Dependabot security updates ✅、Secret scanning ✅、Push protection ✅；**Dependency Graph 已由维护者手动开启**，`dependency-submission.yml` 重跑 **success**（run 46339424825，SBOM 97 个包），PR 上 `submit-gradle` 也绿；`non-provider patterns` / `validity checks` 仍 disabled（当前层级不可用） |
| P4.4 | Hangar + Modrinth 发布实现 | 实现与 CI 已完成；待配置项目 ID/Token 并完成真实三平台发布及 SHA-256 核验 |
| M3 | 新项目/Agent 独立接手验收、v1.0.0 发布 | 全新 clone 初始化、构建、测试、Paper/Folia 验收、三平台发布和 HANDOFF 全通过 |

## 当前配置约定

- Core 只依赖普通 Java 类型；不引用 Bukkit/Paper/Folia。
- Paper adapter 使用 Paper 26.3 与 Folia 26.3 共用的 Global/Region/Entity/Async Scheduler API。
- Entity work 使用 EntityScheduler；Location/block work 使用 RegionScheduler；全局协调使用 GlobalRegionScheduler；文件/网络 I/O 使用 AsyncScheduler。
- 异步工作不得访问 Bukkit/Paper 世界、方块、实体、背包或其他服务端状态。
- 配置 reload 的文件 I/O 在线程池执行；回复分别回到实体 scheduler、命令方块所在 region 或 console global scheduler。
- scheduler task handle 归属发起模块的 ResourceScope；模块停止时取消待执行任务。
- **当前 plugin.yml 尚未声明 `folia-supported: true`**。Folia smoke 使用 disposable 测试 JAR 临时补入 metadata；只有 P2.6/P2.7 全部通过后，才修改真实发布产物的 metadata。
- 模板升级仍严格只读规划/人工审核 PR；不自动 apply、不自动合并、不操作生产服务器。

## EULA 自动化

维护者已明确接受 Minecraft EULA，并在组织级 Variables 配置 `MINECRAFT_EULA_ACCEPTED=true`。Paper/Folia workflow job 与 Python runner 均执行独立 fail-closed 校验。CI 使用一次性隔离目录和本地专用端口，不读取生产服世界、配置或密钥。

## 下一步

1. P2.6/P2.7：玩家命令回复已验收；剩命令方块 sender 的 RegionScheduler 回复（26.3 需真实客户端编辑命令方块，headless 无法编程）；两者齐备后才添加真实 `folia-supported: true` 并用同一 JAR 双跑 Paper/Folia smoke。
2. P3：安全设置已全部核验完成（Dependency Graph 开启后 Dependency Submission 已转绿）；只剩 `non-provider patterns` / `validity checks` 不可用，无需处理。
3. P4：配置 `HANGAR_PROJECT_ID`、`MODRINTH_PROJECT_ID` 变量和 `HANGAR_API_TOKEN`、`MODRINTH_TOKEN` secrets；启用 Hangar Supports Folia 标签并执行一次真实发布验收。
4. M3：全新项目初始化、Agent 独立接手验收；Paper/Folia + 三平台发布均有证据后发布 v1.0.0 并冻结进入维护模式。

## 不变约束

- 不修改 `tools/RealTime`、`plugin`（OrzMCPlugin）或其他下游项目。
- 不连接或修改生产服务器。
- 不启用自动升级合并或生产部署自动化。
- 无真实证据不勾选完成。
