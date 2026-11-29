# PluginTemplate 实施路线与验收标准

> 当前阶段：P5 安全升级体系已收尾；P2.5 初始 Folia scheduler 基础已合并；推进 P2.6/P2.7。
> 最后更新：2026-11-29
> v1.0.0 正式范围：Paper 26.3 + Folia 26.3；GitHub Releases + Hangar + Modrinth。
> 详细范围与硬停止点以子仓库 [v1.0.0 Release Plan](https://github.com/OrzMC/PluginTemplate/blob/main/docs/v1.0.0-release-plan.md) 为准。

## 阶段总览

| 阶段 | 范围 | 当前状态 | 退出条件 |
|---|---|---|---|
| P1 | Java 25 / Gradle / Core + Paper 最小模板 | 已完成 | Paper 26.3 build 263 隔离真机验收通过 |
| P2 | 生命周期、配置、命令、调度和 Folia 线程安全 | P2.1–P2.5/P2.6 已合并；P2.7 live scheduler harness 已验证跨 region EntityScheduler，玩家/命令方块 sender-context 最终验收待完成 | 同一发布 JAR 在 Paper/Folia 26.3 完整验收；再声明 Folia 支持 |
| P3 | 测试、CI、CodeQL、依赖与安全设置 | CI/CodeQL/Paper+Folia smoke 已实现；仓库安全设置核验待完成 | 全量测试和安全门禁通过 |
| P4 | 初始化与发布 | 初始化器/GitHub Release 已实现；Hangar/Modrinth 待实现 | Tag 驱动同一 JAR 发布到 GitHub Releases、Hangar、Modrinth |
| P5 | 模板安全演进 | P5.1–P5.6.1 已完成 | 冻结 Registry/planner 架构，只修复证据支持的缺陷 |
| M3 | v1.0.0 正式发布 | 待执行 | 新项目/Agent 接手、Paper/Folia、三平台发布、父子仓库同步全部通过 |

## 已完成的关键里程碑

- [x] P1：Java 25、Gradle Kotlin DSL、`plugin-core` + `plugin-paper`、Paper 26.3 build 263 隔离服务器验收。
- [x] P2.1–P2.4：ResourceScope、生命周期回滚、Typed Config、Paper YAML、Lifecycle API/Brigadier、Paper scheduler baseline。
- [x] P3：JUnit/MockBukkit、EULA fail-closed、Paper smoke/nightly、JAR inspection、Dependabot、CodeQL。
- [x] P4.1–P4.3：安全初始化器、生成项目构建/JAR 检查、tag 驱动 GitHub Release workflow。
- [x] P5.1–P5.6：manifest、三方合并、事务 staging、隔离 worktree PR publisher、provenance、Registry、drift、multi-project planner。
- [x] P5.6.1：七项目 disposable acceptance，PR #54，merge `07154a3`。
- [x] P2.5 初始实现：PR #56，merge `f7a7856`；Global/Region/Entity/Async scheduler、模块任务归属、异步配置 reload、Paper/Folia smoke 工作流。
- [x] CI 证据：CI #46263737110、CodeQL #46263737149 success；Paper 26.3 build 263 smoke 与 Folia 26.3 build 29 smoke 均成功。Folia 测试副本临时注入支持 metadata，原始发布 JAR 未修改。

## P2.6 — Folia 线程安全审计与回归测试

- [ ] 审计所有 Bukkit/Paper API 调用点，确认无旧 BukkitScheduler、主线程假设或跨区域直接访问。
- [ ] 审计共享可变状态、配置快照、模块生命周期、异步回调和 shutdown 竞态。
- [ ] 补充实体退休、任务取消、资源关闭竞态测试。
- [ ] 验证 Player/Entity 命令回复使用 EntityScheduler。
- [ ] 验证命令方块回复使用对应 RegionScheduler；console 回复使用 GlobalRegionScheduler。
- [ ] 验证 region 调度以目标 Location 所属 region 执行。
- [ ] 证明异步任务不读取或修改 Bukkit 世界、实体、背包等状态。

**出口：** API 调用点和共享状态审计完成；MockBukkit/单测通过；未发现未处理的 Folia 线程违规。

## P2.7 — Paper/Folia 26.3 完整运行时验收

- [x] Paper 26.3 build 263 基础 smoke：插件加载、命令、配置 reload、正常关闭。
- [x] Folia 26.3 build 29 基础 smoke：插件加载、命令、配置 reload、正常关闭（当前为测试 JAR 注入 metadata）。
- [x] Live Folia harness: Global/Region/Entity/Async scheduler + region block read + live entity task + entity retirement callback (CI #46266136287; CodeQL #46266136232).
- [ ] Player command reply via EntityScheduler; entity task continuity while crossing regions.
- [x] Entity retirement callback and cancellation contract exercised by live harness.
- [x] Region/global/async scheduler paths exercised by live harness.
- [ ] BlockCommandSender response returns to its owning region.
- [ ] 模块关闭时待执行任务取消；运行中异步工作不得访问已停用的 Bukkit 状态。
- [ ] 无 thread-ownership/region violation 日志。
- [ ] 在真实发布候选 JAR 添加 `folia-supported: true` 后，重新执行 Folia smoke，确认不再需要测试 metadata 注入。

**出口：** 同一候选 JAR 在 Paper 26.3 和 Folia 26.3 全部通过，且有可复核日志/报告。此前不得宣称 Folia 正式支持。

## P3 — 质量与安全设置收敛

- [x] Python suite、Gradle `clean check build`、sample project build/JAR inspection。
- [x] Paper 26.3 和 Folia 26.3 基础 smoke。
- [x] CodeQL Java/Kotlin。
- [ ] 核对 Dependency Graph、Dependabot alerts/security updates、Secret Scanning、Push Protection。
- [ ] 确保 PR/手动 build workflow 不获得 Hangar/Modrinth 发布凭据。

## P4 — Hangar / Modrinth 发布

- [ ] 配置 Hangar Gradle publishing 插件。
- [ ] 配置 Modrinth Minotaur 或官方 API 发布实现。
- [ ] 定义非秘密项目 ID/slug、Minecraft 版本、平台/loader、release channel 和 changelog metadata。
- [ ] 使用 `HANGAR_API_TOKEN` 与 `MODRINTH_TOKEN` GitHub Actions secrets；绝不提交/打印凭据。
- [ ] 只在 `v*` tag 发布时执行正式发布；PR 和手动 workflow_dispatch 只构建、不发布。
- [ ] 验证 GitHub Releases、Hangar、Modrinth 的版本一致且 JAR SHA-256 完全相同。

## M3 — v1.0.0 正式交付与冻结

- [ ] 全新 clone 初始化独立插件项目，构建、测试和 JAR 检查通过。
- [ ] 新 Agent 只读 AGENTS/文档即可独立完成初始化、构建和测试。
- [ ] Paper 26.3 + Folia 26.3 完整运行时验收通过。
- [ ] CodeQL、依赖安全设置和全量测试通过。
- [ ] GitHub Releases + Hangar + Modrinth tag 发布成功，同一 JAR checksum。
- [ ] 父仓库 `tools/PluginTemplate` 子模块指针与文档同步。
- [ ] 发布 `v1.0.0`，更新 HANDOFF，进入维护模式。

## 明确不纳入 v1.0.0

- 自动合并模板升级 PR、自动应用下游升级。
- 生产服务器部署或自动升级。
- Paper/Folia 以外的平台。
- 每次 commit/branch push 的 marketplace 发布。
- 多模板目录、SDK/Build Logic 拆分、自治式项目运营。

## 不变约束

- `OrzMC/RealTime` 与 `OrzMC/OrzMCPlugin` 仅作只读参考；未经单独授权不修改。
- 不触碰生产服务器、世界、配置、备份或数据。
- 无实际验收证据不标记完成。