# PluginTemplate 推进状态

> 更新时间：2026-11-29
> 代码仓库：[OrzMC/PluginTemplate](https://github.com/OrzMC/PluginTemplate)
> 父仓库集成路径：`tools/PluginTemplate`
> 当前子仓库 main：`cd9d060`

## 已完成

| 阶段 | 内容 | 证据 |
|---|---|---|
| P0 | 架构/能力审计、边界与路线 | 父仓库 docs/plugin-template |
| P1 | Java 25、Gradle 多模块、Paper plugin.yml、命令、基础生命周期 | 子仓库 real-server-acceptance：Paper 26.3 build 263 |
| P2.0 | Runtime 架构设计 | 子仓库 PR #3 |
| P2.1 | ResourceScope、模块资源逆序清理、启动失败回滚 | 子仓库 PR #4、CI Run #41 |
| P2.2 | Typed config、校验、schema v0→v1 migration、Paper YAML adapter、事务式加载/reload | [子仓库 PR #6](https://github.com/OrzMC/PluginTemplate/pull/6)，CI Run #45，merge `a21fe30` |
| P2.3 | Paper listener ownership、权限节点、`/template reload` | [子仓库 PR #8](https://github.com/OrzMC/PluginTemplate/pull/8)，CI Run #49，merge `43dffe3` |
| P2.4 | Paper 主线程/异步 one-shot scheduler、TaskHandle 状态机、ResourceScope 自动取消 | [子仓库 PR #9](https://github.com/OrzMC/PluginTemplate/pull/9)，CI Run #53，merge `9c593fe` |
| P3.0 | 固定 Paper smoke runner、EULA 门禁和 CI job | [子仓库 PR #10](https://github.com/OrzMC/PluginTemplate/pull/10)，CI Run #56 build/JUnit/JAR/script syntax 全部通过；Paper smoke 因授权变量未设置而 skipped |
| P3.1 | Paper `--help` 有界探测、Java/启动参数/网络隔离配置写入验收报告 | [子仓库 PR #11](https://github.com/OrzMC/PluginTemplate/pull/11)，CI Run #58 success |
| P3.2 | Paper smoke EULA 双重 fail-closed 门禁：workflow job 与 Python runner 独立校验；报告准确标记 help probe 是否返回 | [子仓库 PR #12](https://github.com/OrzMC/PluginTemplate/pull/12)，CI Run #60 success，merge `6552f12` |
| P3.3 | Paper smoke artifact 仅保留 JSON 报告、server log、server.properties、eula.txt，排除临时世界和缓存 | [子仓库 PR #13](https://github.com/OrzMC/PluginTemplate/pull/13)，CI Run #62 success，artifact 从 217 MB 降至约 5.1 KB，merge `60a3fa4` |
| P3.4 | EULA fail-closed 负向回归测试：未授权时必须抛错，且不得写入 eula/server.properties 或启动 Paper 进程；纳入 CI | [子仓库 PR #14](https://github.com/OrzMC/PluginTemplate/pull/14)，CI Run #64/#65 success，merge `cdb5c41` |
| P3.5 | Daily Paper 26.3 latest-STABLE 兼容性工作流：解析最新 STABLE build、双重校验 SHA-256、EULA 门禁、隔离 smoke 和 evidence artifact | [子仓库 PR #15](https://github.com/OrzMC/PluginTemplate/pull/15)，CI Run #45962506274 success；main CI #45962677819 success，merge `997d68e` |
| P3.6 | 启动超时、命令响应超时、异常进程清理（stop → terminate → kill）回归测试纳入 CI | [子仓库 PR #15](https://github.com/OrzMC/PluginTemplate/pull/15)，CI Run #45962506274 success，merge `997d68e` |
| P3.7 | 更新质量路线、nightly 运维说明和 README；明确首次定时 nightly 运行仍待验证 | [子仓库 PR #16](https://github.com/OrzMC/PluginTemplate/pull/16)，CI Run #45962758422 success，merge `61dba0e` |
| P3.8 | Paper 26.3 MockBukkit listener lifecycle 集成测试；test-only API 版本对齐；skipped tests fail CI；JUnit 报告上传 | [子仓库 PR #17](https://github.com/OrzMC/PluginTemplate/pull/17)，CI #45963729927、main #45963913893 success，merge `3b07b7c` |
| P3.9 | MockBukkit 测试范围、Paper API build 对齐策略及真实 Paper 验收边界文档 | [子仓库 PR #18](https://github.com/OrzMC/PluginTemplate/pull/18)，CI #45963974109 success，merge `6d9a917` |
| P3.10 | Dependabot Gradle/Actions weekly updates、Gradle dependency graph submission workflow、SECURITY.md 和 security 操作指南 | [子仓库 PR #19](https://github.com/OrzMC/PluginTemplate/pull/19)，PR CI #45964267995、main CI #45964427338 success，merge `3911980`；Dependency Submission 因 GitHub Dependency Graph 未启用而失败 |
| P3.11 | CodeQL Java/Kotlin 高级配置：JDK 25 + Gradle manual build，PR/main/weekly 扫描，fork PR 分析与 SARIF 上传权限隔离 | [子仓库 PR #24](https://github.com/OrzMC/PluginTemplate/pull/24)，PR CI #45965508559、CodeQL #45965508460、main CI #45965755540、main CodeQL #45965755620 均 success，merge `d7b8e71`；main SARIF 上传成功 |
| P3.12 | 合并 Dependabot 首批 4 个更新：Actions download-artifact、JUnit、MockBukkit、Gradle Wrapper 9.9.2 | 子仓库 PR #20–#23，四个 PR 的 build 和真实 Paper smoke 均通过 |
| P3.13 | MockBukkit Paper YAML adapter 测试：标量/嵌套 Map/List 往返、时间戳备份、原子替换和临时文件清理；同步 MockBukkit 4.124.0 文档 | [子仓库 PR #25](https://github.com/OrzMC/PluginTemplate/pull/25)，CI #45966575091 build、Paper smoke、CodeQL 均 success；main CI #45966818241、CodeQL #45966817803 success |
| P3.14 | 修复 CodeQL 在 Gradle FROM-CACHE 场景下无法捕获 Java 编译的问题；CodeQL 专用构建关闭 build cache 并 rerun tasks | [子仓库 PR #26](https://github.com/OrzMC/PluginTemplate/pull/26)，PR CI #45967584648、CodeQL #45967584670 success；main CI #45967828428、CodeQL #45967828374 success，main SARIF 上传成功，merge `577b264` |
| P3.15 | Fork PR 也执行 CodeQL 查询；仅关闭 fork PR 的 SARIF 上传，可信任 PR/main/schedule 正常上传 | [子仓库 PR #27](https://github.com/OrzMC/PluginTemplate/pull/27)，PR CI #45968419043、CodeQL #45968419045、main CI #45968683011、CodeQL #45968682975 均 success，merge `384f3b5` |
| P3.16 | 首次定时 Nightly Paper Compatibility 全链路验收：最新 STABLE 解析、SHA-256 校验、Paper 启动、插件命令/reload、干净关闭及 evidence artifact | [CI Run #46136136828](https://github.com/OrzMC/PluginTemplate/actions/runs/46136136828)，2026-11-28 scheduled run success；Paper 26.3 build 263、Java 25；artifact 5,170 bytes |
| P4.1 | 安全项目初始化器：项目/插件名、Java package、命令、权限前缀参数化；默认 Dry Run、显式 Apply、原子 staging、禁止覆盖既有目录；生成项目自动 Gradle build 与 JAR 检查 | [子仓库 PR #29](https://github.com/OrzMC/PluginTemplate/pull/29)，已合并 `a4a411c`；CI #46226392803 build + Paper smoke success，CodeQL #46226392798 success；生成样例项目构建和 JAR 检查通过 |
| P4.2 | 项目版本/描述/作者/MIT License 元数据参数化；Gradle `-Pversion` release override；tag 驱动 GitHub Release 自动构建、JAR 检查、SHA-256 和 Release assets；手动运行只构建不发布 | [子仓库 PR #30](https://github.com/OrzMC/PluginTemplate/pull/30)，已合并 `11d84d8`；CI #46226928679 build + Paper smoke success，CodeQL #46226928634 success；Release workflow YAML syntax validated，实际 tag 发布验收仍待首个测试 tag |
| P4.3 | 生成项目集成测试显式传入 version/description/author，使用 `-Pversion=1.2.3` 构建，并从最终 JAR 验证 plugin.yml version 和 description | [子仓库 PR #31](https://github.com/OrzMC/PluginTemplate/pull/31)，已合并 `1d89a21`；CI #46227171146 build + Paper smoke success，CodeQL #46227171096 success |
| P5.1 | Template ownership manifest、受保护路径、默认 user-owned、three-way-merge-only、冲突停止策略；只读 validator 在源仓库与生成项目中执行 | [子仓库 PR #32](https://github.com/OrzMC/PluginTemplate/pull/32)，已合并 `9c372c8`；CI #46227599489 build + Paper smoke success，CodeQL #46227599488 success；生成项目 manifest 包路径校验通过 |
| P5.2 | 只读三方升级规划器：校验 base/project/target 模板身份和版本；归一化初始化器替换；分类 update/add/already-current/user-modified/conflict/delete-candidate/protected；不写文件、不联网、不自动解决冲突 | [子仓库 PR #33](https://github.com/OrzMC/PluginTemplate/pull/33)，已合并 `c444107`；CI #46228069478 build + Paper smoke success，CodeQL #46228069500 success |
| P5.3 | 基于真实模板副本和 initializer 生成项目的升级演练：模板修改/新增/删除、package path 归一化、user-owned 文件忽略、用户改动冲突、server.properties 保护；验证规划器只读 | [子仓库 PR #34](https://github.com/OrzMC/PluginTemplate/pull/34)，已合并 `81dfb11`；CI #46228534292 build + Paper smoke success，CodeQL #46228534264 success |
| P5.4 设计 | 明确事务式 PR-only 升级边界；拆分 P5.4a 本地三方合并/暂存与 P5.4b 隔离 worktree、验证、推送和 PR 创建；禁止主工作区写入、自动删除、强推和自动合并 | [子仓库 PR #35](https://github.com/OrzMC/PluginTemplate/pull/35)，已合并 `d60ca67`；CI #46229149966 build + Paper smoke success，CodeQL #46229149960 success |
| P5.4a | 本地升级准备器：三方文本合并，保留不重叠的用户修改；冲突/不安全路径整体中止；显式输出项目外 staging bundle；删除候选只报告，不写回项目 | [子仓库 PR #36](https://github.com/OrzMC/PluginTemplate/pull/36)，已合并 `8f972d5`；CI #46229554226 build + Paper smoke success，CodeQL #46229554228 success；首次测试失败后修正 fixture 并复跑全绿 |
| P5.4b | 隔离 worktree PR 发布器：校验模板/项目 HEAD 与 clean Git snapshots；merge 文件必须已跟踪、add 目标必须不存在；显式 `--publish` 后才运行构建、推送分支并创建 PR；失败保留恢复状态，不自动合并 | [子仓库 PR #37](https://github.com/OrzMC/PluginTemplate/pull/37)，已合并 `0981595`；CI #46230291415 build + Paper smoke success，CodeQL #46230291449 success；本地 bare remote + fake gh CLI 集成测试通过 |
| P5.4c | 真实生成项目端到端验收，两轮执行后 PASS：preflight ready、planner 零误报、三方合并/staging/dry-run/publish 符合安全边界，生成项目 CI 与 41 个 Python 测试通过，8 个负向/恢复用例全部通过；一次性验收仓库已删除，原始证据留在仓库外 | [验收记录](https://github.com/OrzMC/PluginTemplate/blob/main/docs/acceptance/p5-4c-real-project.md)；子仓库 PR #38；验收 PR head `2aded86`，3 文件 allowlist、`+7/-2`，从未合并 |
| P5.4d | 修复真实验收发现的模板缺陷：身份替换双向对称/整词匹配、生成项目 CI、Python 缓存产物过滤、符号链接 manifest 拒绝及 push 状态提示；自动升级仍关闭 | [子仓库 PR #39](https://github.com/OrzMC/PluginTemplate/pull/39)、[#40](https://github.com/OrzMC/PluginTemplate/pull/40)、[#41](https://github.com/OrzMC/PluginTemplate/pull/41)，均已合并；CI build/Paper smoke/CodeQL 均通过 |
| P5.5.1 | 生成项目来源元数据：template ID/version/repository、精确 source commit、project UUID、UTC 初始化时间写入 `project-info.json`；要求模板源为 clean Git checkout，旧项目保持兼容 | [子仓库 PR #42](https://github.com/OrzMC/PluginTemplate/pull/42)，已合并 `6a59bca`；CI #46255051415 build + Paper smoke success，CodeQL #46255051409 success；[元数据规范](https://github.com/OrzMC/PluginTemplate/blob/main/docs/project-provenance.md) |
| P5.5.2 | 只读 Project Registry：本地显式登记与安全工作区扫描；GitHub 授权范围内远程发现（visibility 必须显式选择 public/private/all），只读取 template-manifest/project-info，报告 provenance/legacy/mismatch/registered 状态；不克隆、不 fetch、不写 Registry 或项目 | [子仓库 PR #43](https://github.com/OrzMC/PluginTemplate/pull/43)、[#44](https://github.com/OrzMC/PluginTemplate/pull/44)、[#45](https://github.com/OrzMC/PluginTemplate/pull/45) 均已合并；CI #46256013729、#46256627863、#46256845945 与 CodeQL #46256013716、#46256627884、#46256846007 均 success；[Registry 规范](https://github.com/OrzMC/PluginTemplate/blob/main/docs/project-registry.md) |
| P5.5.3 | 只读版本漂移报告：目标版本与 40 位 target commit 必须一致；基于项目 provenance.source_commit 与 GitHub commit ancestry 分类 current/behind/unknown/blocked；脏工作树和不一致来源阻断，不触发升级 | [子仓库 PR #46](https://github.com/OrzMC/PluginTemplate/pull/46)、[#47](https://github.com/OrzMC/PluginTemplate/pull/47) 已合并；CI #46257637699、#46257863458 build + Paper smoke success，CodeQL #46257637714、#46257863505 success；[报告规范](https://github.com/OrzMC/PluginTemplate/blob/main/docs/template-drift-report.md) |
| P5.5.4 | disposable 多项目 Registry 端到端验收：本地 scanner + fake GitHub discovery + pinned drift report，覆盖 current/behind/legacy/dirty/template mismatch/missing/archive/template-source exclusion；验证 dirty checkout 未变更，所有扫描只读 | [子仓库 PR #49](https://github.com/OrzMC/PluginTemplate/pull/49)、[#50](https://github.com/OrzMC/PluginTemplate/pull/50) 已合并；CI #46258467795 build/Python suite/sample build/Paper smoke success，CodeQL #46258467678 success；[验收记录](https://github.com/OrzMC/PluginTemplate/blob/main/docs/acceptance/p5-5-4-registry.md) |
| P5.6 | 只读多项目升级规划：串联本地 Registry、固定 commit 漂移报告与三方 planner；使用本地已存在的 immutable commit 快照，逐项目输出 current/plan_ready/blocked/unknown 和 managed-path 分类；校验 provenance、checkout HEAD/cleanliness 与 template origin；不联网、不 fetch、不写项目、不 staging/PR/自动应用 | [子仓库 PR #51](https://github.com/OrzMC/PluginTemplate/pull/51)，已 squash 合并 `cd9d060`；CI #46259549763（build + Paper smoke）success，CodeQL #46259549725 success；[规划说明](https://github.com/OrzMC/PluginTemplate/blob/main/docs/multi-project-upgrade-planning.md) |

## 当前配置约定

- Core 仅依赖普通 Java 类型与 `Map<String,Object>`；不引用 Bukkit/Paper。
- Paper adapter 负责 YAML 读写、迁移备份与原子文件替换。
- schema 当前为 v1：`enabled`、`message`。
- reload 校验或持久化失败时不发布候选配置，active settings 保持不变。
- 未知 key 输出 warning；未来 schema version 拒绝加载。
- `ConfigService` 提供显式 reload API，并由 `/template reload` 使用；不做文件监听。

## Scheduler 边界

- Paper adapter 只提供主线程和 async one-shot 调度。
- 异步任务不得访问 Bukkit/Paper 世界、实体、背包或其他服务端状态。
- 待执行任务注册到所属模块 ResourceScope，模块停止时取消。
- 不模拟 region/entity scheduler，不声明 Folia 支持。

## EULA 自动化

Minecraft Java/Paper 没有标准 `--accept-eula` 启动参数。维护者已确认阅读并接受 EULA，并已在 OrzMC 组织级 Variables 设置 `MINECRAFT_EULA_ACCEPTED=true`。需确保该组织变量的 Repository access 覆盖 `OrzMC/PluginTemplate`。workflow job 与 `scripts/smoke-paper.py` 在写入 `eula.txt` 前分别执行严格 `true` 校验；任一校验失败都不得启动 Paper。真实 Paper smoke 已连续通过至少 22 次（CI Runs #61–#65、#45962506274、#45962677819、#45962758422、#45963729927、#45963913893、#45964267995、#45964427338）：Paper 26.3 build 263、Java 25、插件启用、`/template`、`/template reload`、干净关闭均通过，Paper 进程退出码为 0。

## 下一步

1. 管理员需在 `OrzMC/PluginTemplate` → Settings → Security → Code security and analysis 启用 Dependency graph，并核对 Dependabot alerts/security updates、Secret scanning/push protection；CI Run #45968683137 已确认依赖图生成成功，但提交因 Dependency graph disabled 被 GitHub 拒绝。启用后重新运行 Dependency Submission workflow。
2. 首次定时 nightly 已于 2026-11-28 成功（CI Run #46136136828）：Paper 26.3 build 263、Java 25、插件启动、命令/reload、干净关闭及 5,170-byte evidence artifact 全部通过；继续观察后续每日运行。
3. CodeQL 已合并，PR 和 main 扫描均成功，专用构建禁用 Gradle build cache 并强制重跑任务，避免 FROM-CACHE 导致源码提取为空。
4. P4.3：执行一次手动 Release workflow build-only 验收；如需验证自动创建 Release，需先确认允许推送测试 tag（会在 GitHub 创建 Release 和公开资产）。Hangar/Modrinth 发布作为可选后续阶段，必须由用户提供项目 ID 和发布凭据，不在模板中保存密钥。
5. P5.4c：**已执行并通过**（2026-11-29，模板基线 `2edf640`）。两轮执行：第一轮暴露模板既有缺陷 D1/D2/D4/D5/D6，修复后（子仓库 #39 `2edf640`）第二轮 PASS；随后 #40（`5b4bd22`）修掉 D8/D9 两个 planner 健壮性问题。第二轮 preflight ready、planner 零误报、staging/dry-run/publish 全按预期、生成项目 CI 绿、8 个负向/恢复用例全通过；一次性验收仓库已删除，原始证据留在仓库外，摘要见子仓库 `docs/acceptance/p5-4c-real-project.md`。**自动升级暂不启用**：口径为“全自动合并，否则不做”，门槛见子仓库 `docs/template-upgrades.md`；tag 仍不打，待功能稳定后再评估。
6. P5.5.1–P5.5.4 已全部完成；P5.6 只读多项目升级规划已合并（子仓库 PR #51，`cd9d060`，CI #46259549763 + CodeQL #46259549725 全绿）。下一步 P5.6.1：增加多项目端到端规划验收，覆盖多状态项目、共享 base commit、冲突/自定义文件分类及全程只读不变性；仍不创建 PR、不写项目。
7. P2.5 Folia 仍单独评估：先补充 Paper Lifecycle API/Brigadier 命令可测性评估，再设计 global/region/entity/async 独立实现、线程安全审查和真实 Folia smoke；完成前不声明 Folia 支持。

## 不变约束

- 不修改 `OrzMC/RealTime`、`OrzMC/OrzMCPlugin`。
- 不连接或修改生产服务器。
- PR CI 通过后可合并；不得把未实际运行的测试标记为通过。
