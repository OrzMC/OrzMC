# OrzMC 文档导航

> 父仓库（产品伞）的伞级文档总索引。按「读者角色 + 文档时效」组织。
> 每份文档头部标注「状态 / 最后更新」，先看状态再决定是否采信内容。
>
> **子模块文档不在此重复**——本索引给出入口，正文以各子模块仓库为准。

---

## 🧭 先读这些（所有人都需要）

| 文档 | 内容 | 位置 |
|:--|:--|:--|
| [README.md](../README.md) | 产品总览、目录结构、子项目一览 | 仓库根 |
| [AGENTS.md](../AGENTS.md) | **父仓库协作单一事实源**：仓库性质、三条铁律、子模块登记表、AI 协作流程 | 仓库根 |
| [HANDOFF.md](../HANDOFF.md) | **跨会话/跨设备交接文档**：当前焦点、状态快照、下一步、会话日志、待决策 | 仓库根 |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | 人/机贡献指南：子模块工作流、提交规范、PR 流程 | 仓库根 |
| [RELEASES.md](../RELEASES.md) | **发版组合**：`main` 基准组合的各子模块记录指针 | 仓库根 |
| [LICENSE](../LICENSE) | 父仓库许可证（各子模块另有各自许可证） | 仓库根 |

---

## 📐 架构与方案（进行中）

| 文档 | 状态 | 内容 | 位置 |
|:--|:--|:--|:--|
| [product-architecture.md](product-architecture.md) | 现行 | **产品架构**：仓库角色地图、分层模型（L0 规范 / L1 引擎 / L2 前端 / L3 产品伞）、引擎六阶段、**允许依赖方向与禁止事项**、治理与已知差异 | docs/ |
| [plugin-template/README.md](plugin-template/README.md) | P0/P1、P2.0–P2.4 已完成；Paper smoke 自动化与 CLI 探测已实现，首轮真实运行待 EULA 授权 | **OrzMC PluginTemplate**：架构、能力抽取、源文件映射、P0 决策、P1–P5 路线及 [当前推进状态](plugin-template/status.md)、[GitHub Actions Paper smoke 设计](plugin-template/github-actions-smoke.md) | docs/plugin-template/ |
| [engineering-review-2026-11-02.md](engineering-review-2026-11-02.md) | 核心整改已合入 | 核心链路工程审查、整改证据与未验证边界 | docs/ |
| [product-unification-plan.md](product-unification-plan.md) | 历史计划 | 客户端/服务端工具统一化的历史方案与决策；当前 CLI 分工以 `two-cli-strategy.md` 为准 | docs/ |
| [two-cli-strategy.md](two-cli-strategy.md) | 生效中 | **两套 CLI 并行策略**：四种模型对比、并行期规则 R1–R5、`lead` 分工表、台账机制、中期路线 M1–M3（Python 作发行通道） | docs/ |
| [cli-comparison.md](cli-comparison.md) | 生效中 | **两套 CLI 实测对比**：启动/CPU/内存、独立可运行性、依赖数、迭代效率、发布难易、结论与并行期分工；可复跑脚本 `scripts/bench/cli.py` | docs/ |
| [platform-support.md](platform-support.md) | 现行 | **平台支持矩阵**：macOS 版本 × 芯片架构分层（Intel 已支持 / 逻辑层 CLI 钉 macOS 13 / GUI 要求 14）、证据与复跑命令、Intel 冒烟清单、「要不要把 GUI 降到 13」的代价清单 | docs/ |
| [windows-port.md](windows-port.md) | 进行中 | **Windows 移植（Phase 6.5）**：8 轮探针的失败点与处理、冒烟结果、剩余 W1–W6、CI 前提（windows-2022 + Swift 6.2） | docs/ |
| [orzmclobby-handover.md](orzmclobby-handover.md) | 交接（待执行） | **Velocity 落点插件 `orzmclobby` 交接**：后端就绪判定（status ping，实测依据）+ 删 hub 面板实例 + 用 `tools/PluginTemplate` 抽库为 `tools/orzmclobby` 的模板改造清单、发布与验收标准 | docs/ |
| [github-iteration-workflow.md](github-iteration-workflow.md) | 现行（建议） | **GitHub 迭代流程**：短分支 + Draft PR + 子模块独立合并 + 父仓库显式锁定组合；合并前门禁、合并后清理分支与 bump 指针的规范动作 | 维护者 / AI |
| [iteration-efficiency.md](iteration-efficiency.md) | 生效中 | **迭代效率**：跨平台推进的实测耗时、根因（反馈回路太长）、已落地措施（秒级可移植性检查 / CI 缓存 / 本地容器脚本 / 发布后自动验收）与建议 | docs/ |
| [spec/README.md](spec/README.md) | 草案 | **语言无关规范**（`orzmc-spec` 雏形）：定位、原则、实现映射、已知差异 | docs/spec/ |
| [spec/data-model.md](spec/data-model.md) | 草案 | 核心数据模型（路径/版本/下载/Java/启动计划…）+ Python ↔ Swift 字段对照 | docs/spec/ |
| [spec/behavior.md](spec/behavior.md) | 草案 | 行为契约 B1–B11（缓存/并发/校验/路径/Java/启动/进度/非 TTY/错误） | docs/spec/ |
| [spec/cli-surface.md](spec/cli-surface.md) | 草案 | CLI 命令面契约：统一 Swift/Python 命令与参数、退出码、补全、迁移清单 | docs/spec/ |
| [spec/auth.md](spec/auth.md) | 草案 | 正版授权契约：Microsoft 设备码流程、令牌持久化、非 TTY、错误码、安全要求 | docs/spec/ |
| [auth-application.md](auth-application.md) | 待提交 | **Game Service API 申请材料**（Mojang 审核）：表单短答、项目描述、数据/合规说明、跟踪 | docs/ |
| [spec/install-update.md](spec/install-update.md) | 草案 | 安装/自升级/跨面安装：无 sudo、Shell 自动识别、补全、GUI↔CLI 双渠道兜底 | docs/spec/ |
| [spec/frontends.md](spec/frontends.md) | 草案 | **多前端与共享数据契约**：规范/数据唯一、数据归属、共存规则 F1–F9、隔离手段、新前端接入 | docs/spec/ |
| [spec/conformance.md](spec/conformance.md) | 草案 | 一致性套件与黄金样例：fixture 格式、断言规则、覆盖矩阵、CI 接线 | docs/spec/ |
| [spec/fixtures/README.md](spec/fixtures/README.md) | 草案 | **黄金样例**（76 个 `given→expect`）+ 钉住快照 + 样例格式 schema | docs/spec/fixtures/ |
| [swift-conformance-design.md](swift-conformance-design.md) | 草案 | **Swift 引擎一致性设计**：能力地图、与规范差距、适配器设计、跨仓库改造清单与顺序 | docs/ |

---

## 🧩 子模块入口（按领域）

> 每个子模块有自己的文档体系。改某子模块前，**先读它的 `AGENTS.md`**（若有）。

### 服务器核心
| 子模块 | 一句话职责 | 文档入口 |
|:--|:--|:--|
| [`plugin`](../plugin) | PaperMC 核心插件 | [README](../plugin/README.md) · [AGENTS](../plugin/AGENTS.md) · [架构](../plugin/docs/architecture.md) · [文档索引](../plugin/docs/README.md) |

### 玩家端
| 子模块 | 一句话职责 | 文档入口 |
|:--|:--|:--|
| [`python`](../python) | `orzmc` CLI：客户端启动 / 服务端部署 | [README](../python/README.md) · [AGENTS](../python/AGENTS.md) |
| [`swift/app`](../swift/app) | macOS/iOS 启动器（SwiftUI） | [README](../swift/app/README.md) · [项目文档](https://orzmc.github.io/OrzMCApp/) |
| [`swift/lib/OrzMCKit`](../swift/lib/OrzMCKit) | **Swift 引擎**（`Game`/`Fabric`）+ `orzmc` CLI | [README](../swift/lib/OrzMCKit/README.md) |
| [`webmc`](../webmc) | Web 客户端托管服务（Eaglercraft） | [README](../webmc/README.md) · [托管服务](../webmc/docs/client-hosting-service.md) · [文档索引](../webmc/docs/README.md) · [原理](../webmc/docs/eaglercraft-internals.md) · [方案](../webmc/docs/gateway-design.md) |

### 网络与部署
| 子模块 | 一句话职责 | 文档入口 |
|:--|:--|:--|
| [`proxy`](../proxy) | FRP 跨运营商中转 | [README](../proxy/README.md) · [架构](../proxy/docs/architecture.md) · [部署手册](../proxy/docs/setup-guide.md) |
| [`deploy`](../deploy) | Docker Compose 部署 | [README](../deploy/README.md) · [AGENTS](../deploy/AGENTS.md) · [架构/ADR](../deploy/docs/architecture.md) · [使用指南](../deploy/docs/usage.md) |

### 运维工具
| 子模块 | 一句话职责 | 文档入口 |
|:--|:--|:--|
| [`backup`](../backup) | 世界优化与备份单仓：`spec/`（语言无关规范）+ `java/` + `rust/` + `upstream/thanos`；分发：Homebrew tap `orzmc/core`、crates.io、单文件 `backup.jar` | [README](../backup/README.md) · [AGENTS](../backup/AGENTS.md) · [SPEC](../backup/spec/SPEC.md) · [产品页](https://orzmc.github.io/OrzMCBackup/) |

### 游戏内插件（工具集）
| 子模块 | 一句话职责 | 文档入口 |
|:--|:--|:--|
| [`tools/EzShops`](../tools/EzShops) | 商店插件（派生） | [README](../tools/EzShops/README.md) · [AGENTS](../tools/EzShops/AGENTS.md) |
| [`tools/GetMeHome`](../tools/GetMeHome) | 家的传送（派生） | [README](../tools/GetMeHome/README.md) |
| [`tools/LoginSecurity`](../tools/LoginSecurity) | 登录认证（派生） | [README](../tools/LoginSecurity/README.md) |
| [`tools/DeathChest`](../tools/DeathChest) | 死亡掉落箱子（派生） | [目录](../tools/DeathChest) |
| [`tools/RealTime`](../tools/RealTime) | 现实时间服务插件（Paper/Folia，自研） | [README](../tools/RealTime/README.md) · [AGENTS](../tools/RealTime/AGENTS.md) |
| [`tools/PluginTemplate`](../tools/PluginTemplate) | 可复用 Paper 插件模板（Java 25 / Gradle，多模块） | [README](../tools/PluginTemplate/README.md) · [AGENTS](../tools/PluginTemplate/AGENTS.md) |
| [`tools/OrzMCLobby`](../tools/OrzMCLobby) | **Velocity 落点插件**：虚拟等待屋（LimboAPI）+ 目标服就绪自动送入/回送 | [README](../tools/OrzMCLobby/README.md) · [AGENTS](../tools/OrzMCLobby/AGENTS.md) · [交接](orzmclobby-handover.md) |

### 站点与组织
| 子模块 | 一句话职责 | 文档入口 |
|:--|:--|:--|
| [`site`](../site) | 官方 Hugo 网站 | [README](../site/README.md) · [AGENTS](../site/AGENTS.md) |
| [`profile`](../profile) | GitHub 组织主页 | [目录](../profile) |

---

## 🗂️ 其它父仓库内容

| 路径 | 内容 |
|:--|:--|
| [`scripts/`](../scripts) | 服务器运维脚本（crontab / raspberrypi / rsync / ubuntu） |
| [`scripts/conformance/`](../scripts/conformance/README.md) | **一致性运行器** `run.py` + 规范参考适配器 `reference.py`（语言无关） |
| [`images/`](../images) | README 引用图片 |
| [`skins/`](../skins) | Minecraft 玩家皮肤 |

---

## 维护约定

- 新增父仓库文档 → 加入本索引，并按读者角色归类。
- 文档头部标「状态 / 最后更新」；状态建议用：`草案` / `现行` / `已归档`。
- AI 指引只维护 `AGENTS.md`（pi / Codex 读取）；`CLAUDE.md` 是 Claude 的桥接，不写内容。
- 子模块文档不在本仓库复制；本索引只给入口。
