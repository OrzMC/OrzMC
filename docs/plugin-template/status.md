# PluginTemplate 推进状态

> 更新时间：2026-11-29
> 代码仓库：[OrzMC/PluginTemplate](https://github.com/OrzMC/PluginTemplate)
> 父仓库集成路径：`tools/PluginTemplate`
> 当前子仓库 main：`062944c`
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
| P2.5 Paper smoke | Paper 26.3 build 263、Java 25：插件启用、`/template`、reload、正常关闭、退出码 0 | CI #46263737110 / paper-smoke |
| P2.5 Folia smoke | Folia 26.3 build 29、Java 25：插件启用、`/template`、reload、正常关闭、退出码 0；仅在 disposable JAR copy 注入测试用 `folia-supported: true`，原始产物不变 | CI #46263737110 / folia-smoke；[验收流程](https://github.com/OrzMC/PluginTemplate/blob/main/docs/folia-acceptance.md) |

## 尚未完成 / 当前阶段

P2.6 源码审计与 MockBukkit 回归测试已通过子仓库 PR #58 合并（`9146338`）；CI #46265024016 与 CodeQL #46265024047 success。P2.7 live Folia scheduler harness（PR #59，`0a011b5`）及跨 region EntityScheduler 验证（PR #60，`5705e48`）均已合并；CI #46266576646/#46267048835 与 CodeQL #46266576654/#46267048837 success。Folia 26.3 build 29 实际验证 Global/Region/Entity/Async、region block read、实体任务、实体退休回调，以及 teleportAsync 跨 region 后复用 captured EntityScheduler。交互验收交接见子仓库 `docs/folia-interactive-acceptance-handoff.md`。仍待 player command response、command-block region response 和真实 descriptor 最终验收。

| 阶段 | 任务 | 退出条件 |
|---|---|---|
| P2.6 | 完成全量 Folia 线程安全审计；补足实体退休/取消竞态、玩家命令上下文、region 调度和跨区域状态测试 | Paper/Folia API 调用点与共享状态均有审查证据；自动化测试通过 |
| P2.7 | 完整 Folia 26.3 运行时验收 | 玩家 EntityScheduler、RegionScheduler、Global/Async、退休回调、模块关闭、无线程违规；同一真实候选 JAR 在 Paper/Folia 均通过 |
| P3 收敛 | 核对 Dependency Graph、Dependabot、Secret Scanning、Push Protection 等仓库安全设置 | 安全设置核验完成并记录；当前 Dependency Submission workflow 因 repository Dependency Graph 未启用而失败 |
| P4.4 | Hangar + Modrinth 发布实现 | 同一 tag、同一版本、同一 JAR SHA-256 发布到 GitHub Releases/Hangar/Modrinth；PR/手动构建不发布 |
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

1. P2.6：完成全量线程模型审计与剩余 scheduler/retirement/player-context 测试。
2. P2.7：在隔离 Folia 26.3 环境完成完整验收；不使用生产 OrzMC 服务器。
3. P3：核实 GitHub 安全设置。
4. P4：Hangar/Modrinth 发布插件、项目 ID/metadata 配置、tag-only 同制品发布。
5. v1.0.0：全新项目和 Agent 接手验收；Paper/Folia + 三平台发布均有证据后冻结进入维护模式。

## 不变约束

- 不修改 `tools/RealTime`、`plugin`（OrzMCPlugin）或其他下游项目。
- 不连接或修改生产服务器。
- 不启用自动升级合并或生产部署自动化。
- 无真实证据不勾选完成。
