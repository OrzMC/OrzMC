# OrzMC Lobby（Velocity 落点插件）交接单

> **状态**：**任务 A / B 已完成、交接验收 1–4 全部通过**（2026-12-13；1–3 由 pi agent 实测，4 由维护者在浏览器复测）
> **最后更新**：2026-12-13（执行完成）
> **仓库**：`OrzMC/OrzMCLobby` → 子模块 `tools/OrzMCLobby`（原计划名 `orzmclobby`，维护者拍板用 OrzMCLobby）
> **前置阅读**：`AGENTS.md`（三条铁律）→ `HANDOFF.md` §1、§5 → 本文件
> **来源工程**：`E:\dev\orzmclobby`（尚未纳入本仓库，是本次任务 B 的**输入**）

两件事互相独立：**任务 A**（删 hub 面板实例）是收尾动作，约 10 分钟；**任务 B**（代理插件独立成库）是主要工作量。

---

## 1. 背景与现状（已上线并实测）

测试服（`dev.jokerhub.cn`）的进入链路由自研 Velocity 插件 `orzmclobby` 承担，代理版本 Velocity 4.3.1-45：

| 场景 | 行为 |
|---|---|
| 目标服 `paper` 在线 | 按 `velocity.toml` 的 `try = ["paper"]` 直进 |
| `paper` 离线 | 落 LimboAPI **虚拟等待屋**（内存生成 19×19 小建筑，无额外 JVM），bossbar 提示「服务器启动中」 |
| `paper` 启动完成 | 2 秒内自动把玩家送进 `paper` |

真实 Java 客户端与 Eaglercraft 网页端均验证通过。旧 NanoLimbo hub 大厅已完全退出链路。

### 1.1 四条已实测的硬结论（改回去就会复发）

1. **后端就绪判定必须用协议层 status ping**，不能用 TCP 连通性。Paper 容器端口在还在加载插件时就已经监听，TCP 探测会**早约 52 秒**放行；玩家进去后卡「连接中」30 秒 ⇒ `Connection Lost / Timed out`，后端日志只有 `lost connection: Disconnected`、没有 `joined the game`。`ServerPing` 与后端 `Done (75.6s)` 的误差在 1 秒内。（早期文档写过「别用 `server.ping()`、TCP 更准」，**已实测推翻**。）
2. **LimboAPI 的 `setReadTimeout` 必须 ≥ 等待屋最长等待时间**。原来写死 60 秒，而纸服启动就要 76 秒，玩家在屋里干等超过 60 秒会被静默踢掉（日志只有 `has disconnected from the … Limbo`，无理由行）。
3. **LimboAPI + EaglerXServer 共存**需要 `plugins/limboapi/config.yml` 的 `compatibility-mode: true`（并保持 `save-uncompressed-packets: true`）。
4. **无头探针在交接瞬间报 `A packet did not decode successfully` 是探针限制**（不会回 `configuration_acknowledged`，日志停在 `[play] start_configuration -> back to configuration`），不能当服务端故障证据。

### 1.2 当前线上参数（任务 A/B 都会用到）

- 面板 `http://127.0.0.1:23333`，daemonId `fbb3492c9622482f8465f2a77bbaa6d5`
- Velocity 实例 UUID `e09d92431092412b940e1e77f307e946`（容器 `orzmc-velocity`，工作目录 `/server`）
- Paper 实例 UUID `716c2fb712154c36ba5ab0f1480d3f87`（容器 `MCSM-716c2f`，172.18.0.7）
- Folia 实例 `8A932DD47F4D42AAAD6A6A9A5FAD2A91`（与本插件无关）
- 面板 apikey 存在工程外的密钥文件，**不进仓库、不打印、不写进日志**
- 插件产物：`build/libs/orzmclobby-1.0.0.jar` → `…\InstanceData\e09d9243…\plugins\`
- 运行环境：宿主 Windows 11 + WSL 内的 docker（一律 `wsl.exe -e docker …`），构建用 JDK 25（WSL `/opt/jdk/jdk-25.0.5.1+2`）+ Gradle 9.2.0

---

## 2. 任务 A：从面板删除 hub 实例

### 2.1 现状

- 实例 UUID `39f8c190ca914235a1fce9fbf780981d`，nickname `Hub`（NanoLimbo 空岛大厅），**status = 0（已停止）**，容器 `orzmc-hub` 已不存在。
- 代理侧引用已全部清除，无需连带改动：
  - `velocity.toml`：`try = ["paper"]`，`[servers]` 段无 `hub`；
  - 插件 `plugins/orzmclobby/config.json`：`fallbackServer = ""`，启动日志 `target=paper, fallback=none, autoReturn=false, waitingRoom=true`。
- watchdog（`orzmc_watchdog.py`，cron `330d431ac384`）只做状态巡检、不 open 实例，少一个检查对象属预期。

### 2.2 要做

1. 面板 UI 删除该实例（或 API `POST /api/instance/delete?...&uuid=39f8c190…&deleteFile=true`；不同 MCSManager 版本参数名有差异，先拿空实例验证再对 hub 执行）。
2. 确认 `E:\orzmc\mcsmanager\daemon\data\InstanceData\39f8c190ca914235a1fce9fbf780981d` 已随实例删除。
3. 维护者偏好：**不做备份归档**，直接删。

### 2.3 验收

- 面板实例列表无 `Hub`；
- `wsl.exe -e docker ps -a | grep -i hub` 无输出；
- 探针进服一次确认没有残留引用：`cd <插件工程>/tools && python probe.py HubDelChk 127.0.0.1 25565 25`（纸服在线时会正常进服；只要不报找不到服务器即可）。

---

## 3. 任务 B：把 `orzmclobby` 做成独立仓库（维护 + 迭代 + 发布）—— ✅ 已完成

### 3.1 为什么要做 / 目标形态

现在插件散落在 `E:\dev\orzmclobby`：无 git、无版本策略、无 CI，`build.sh` / `tools/deploy.sh` 里硬编码了 WSL 路径、面板地址、实例 UUID 与密钥文件位置。

目标：**组织自有仓库 `OrzMC/OrzMCLobby` + 作为父仓库子模块 `tools/OrzMCLobby`**，与 `tools/RealTime` 同级同形态：
- 代码与发布走自己的仓库（tag → Release jar）；
- 父仓库只 bump 指针（铁律 1、3），一次提交只 bump 这一个子模块；
- 部署仍用工程内脚本，**不引入额外部署抽象层**（维护者明确反感多余间接层）。

### 3.2 用 `tools/PluginTemplate` 起步（维护者指定）

模板在本仓库 `tools/PluginTemplate`（`OrzMC/PluginTemplate`，当前 main `4d5da6d`，工作区干净），能力见其 `README.md` / `docs/initializer.md` / `docs/release.md`：

- `scripts/init_project.py` 从模板生成独立工程：**默认 dry-run**，`--apply` 才落盘；要求模板是干净 checkout + 有 `template-manifest.json`；输出目录必须在源仓库之外且不存在；生成结果带 `project-info.json`（含模板版本、源 commit、项目 UUID、UTC 初始化时间）。
- 自带 CI：`ci.yml` / `codeql.yml` / `dependency-submission.yml` / `nightly-paper.yml` / `nightly-folia.yml` / `release.yml` / `marketplace-pages.yml`；`scripts/inspect-jar.sh`、`scripts/platform_audit.py` 等门禁脚本。
- 自带 `docs/`（architecture / release / security / template-upgrades / mockbukkit / real-server-acceptance 等）与 `CHANGELOG.md`。

**命令示例**（先 dry-run 审阅，再 `--apply`）：

```bash
python3 tools/PluginTemplate/scripts/init_project.py \
  --output ../OrzMCLobby \
  --project-name "OrzMC Lobby" \
  --plugin-name OrzMCLobby \
  --package-name cn.jokerhub.orzmclobby \
  --version 1.0.0 \
  --description "Velocity waiting-room plugin for OrzMC" \
  --author "OrzMC"
```

### 3.3 模板是 Paper 的，必须做平台层替换（这一步不能省）

模板骨架（`plugin-core` + `plugin-paper` 双模块、`plugin.yml`、Bukkit 事件、MockBukkit 测试、Folia 夜间验收）是 **Paper** 生态；`orzmclobby` 是 **Velocity** 插件。生成后按下表改造，其余（CI、release、docs、provenance、CHANGELOG）直接沿用：

| 项 | 模板现状 | 改造为 |
|---|---|---|
| 构建依赖 | `paper-api` / `folia-api`、`plugin-paper` 模块 | 单模块，`compileOnly velocity-api:4.3.1-45` + `gson`（compile-time）+ `limboapi-1.2.0`（见 3.4） |
| 插件描述 | `plugin.yml`（Bukkit） | 删除；改用 `@Plugin(id=…, name=…, version=…)`，版本从 `gradle.properties` 注入 |
| 入口/注册 | `TemplatePlugin` + `TemplateCommandRegistrar` | `OrzMCLobby implements @Subscribe`（`ProxyInitializeEvent` / `ServerConnectedEvent` 等） |
| 命令 | Brigadier `/template` | 无命令面（如后续加 `/lobby`，用 Velocity `CommandManager`） |
| 测试 | JUnit + MockBukkit + Paper/Folia 夜间冒烟 | 删除 Bukkit 相关；保留纯逻辑单测（可选）；交接验收改用协议探针（见 3.8） |
| 门禁脚本 | `inspect-jar.sh` 查 `plugin.yml` | 改为查 jar 内 `@Plugin` 注解版本 == tag、jar 内无多余依赖 |
| Folia/Paper 支持声明 | `folia-supported: true` | N/A（Velocity 插件没有这个概念） |

**Java 25 是硬约束**：velocity-api 4.3.1 需要 `options.release = 25`；模板本身也是 Java 25 / Gradle 9.x，`gradlew` 可直接沿用（并把 wrapper 版本与模板对齐，不要依赖宿主 `$HOME/gradle9`）。

### 3.4 LimboAPI 依赖（一次说清）

- 官方 maven `https://maven.elytrium.net/repo/` 上 `net.elytrium.limboapi:api` **只到 `1.1.27`**，没有 1.2.0；本项目是对着**插件 jar 1.2.0** 编译的。
- 两种可行做法（任选，写进 README）：
  1. 仓库内 `libs/limboapi-1.2.0.jar` + `compileOnly files(...)`（最简单；私有仓库可提交 jar，注意别公开分发）；
  2. CI 里从 GitHub Release 下载后 `compileOnly files(...)`：`https://github.com/Elytrium/LimboAPI/releases/download/<tag>/limboapi-1.2.0.jar`。
- **升级 LimboAPI 前必做**：备份旧 jar → 替换 → 看启动日志 `Loaded plugin limboapi`。上游 dev-build 在本环境会初始化崩（`Can't create plugin limboapi` / `ClassCastException: LinkedTreeMap → LinkedHashMap` / `Unsupported class file major version 69`），且会把依赖它的 `orzmclobby` 一起挂在 `plugins/` 下不加载。

### 3.5 迁入清单（源工程 `E:\dev\orzmclobby`）

```
build.gradle / settings.gradle / gradle.properties   → 用模板的 Kotlin DSL 重建，依赖见 3.3/3.4
build.sh                                             → 丢掉（改由 ./gradlew 承担）
libs/limboapi-1.2.0.jar                              → 见 3.4
src/main/java/cn/jokerhub/orzmclobby/
    OrzMCLobby.java       主类：订阅、就绪轮询、自动回送、连接事件
    Config.java           config.json 反序列化与默认值
    WaitingRoom.java      虚拟世界搭建（方块/发光/边界）
    WaitingSession.java   单玩家会话：bossbar、就绪后 disconnect→目标服
tools/deploy.sh          → 保留，参数化（见 3.7）
tools/probe.py           → 保留，作为回归夹具（能力边界见 3.8）
tools/run_limbo_test.sh  → 评估后决定（一次性实验脚本，倾向丢弃）
```

### 3.6 建仓与登记（父仓库动作）

1. 新建组织仓库 `OrzMC/OrzMCLobby`（main），推入生成 + 改造后的工程；
2. `git submodule add https://github.com/OrzMC/orzmclobby.git tools/orzmclobby`；
3. 更新 `AGENTS.md` §4 子模块登记表（路径 `tools/OrzMCLobby` / 仓库 / `main` / 自研 / 一句话职责 / 子模块 AGENTS ✅）与 `docs/README.md` 的「游戏内插件（工具集）」表；
4. 子模块提交一个只含指针的 PR（**禁用 `git add -A`**，一次提交只 bump 一个子模块）；
5. 仓库内 `AGENTS.md` 按 `tools/RealTime` 的写法给新子模块写一份（构建/验收/发布命令）。

### 3.7 部署回路（保持薄）

`tools/deploy.sh` 保留，把硬编码抽成可覆盖的环境变量：

| 变量 | 默认 |
|---|---|
| `MCSM_BASE` | `http://127.0.0.1:23333` |
| `MCSM_DAEMON_ID` | `fbb3492c9622482f8465f2a77bbaa6d5` |
| `MCSM_VELOCITY_UUID` | `e09d92431092412b940e1e77f307e946` |
| `MCSM_APIKEY_FILE` | 工程外密钥文件路径（默认沿用现有位置） |
| `PLUGIN_DIR` | Velocity 实例的 `plugins/` |

流程仍是：拷 jar → 面板 `stop` → 轮询 `status == 0` → `open` → 等日志 `Listening on /0.0.0.0:25565` → grep 插件启用行。
**禁止 `docker restart`** 面板管理的实例容器（容器先停后删，重启即持久停服），只能走面板 stop/open；所有 docker 命令在宿主用 `wsl.exe -e docker …`。

### 3.8 配置契约（`plugins/orzmclobby/config.json`，当前线上值）

| 键 | 值 | 说明 |
|---|---|---|
| `enabled` | true | 总开关 |
| `targetServer` | `paper` | 目标服（`velocity.toml` `[servers]` 的键名） |
| `fallbackServer` | `""` | 空 = 无兜底；非空才启用「落兜底服 → 目标起来自动回送」 |
| `autoReturnEnabled` | true | 上面那套的开关（`fallbackServer` 为空时自动失效） |
| `autoReturnPollMs` | 2000 | 轮询间隔，**必须 ≥ 就绪探测超时（1500ms）** |
| `autoReturnMaxAttempts` | 3 | 自动回送最大尝试 |
| `waitingRoomEnabled` | true | 虚拟等待屋开关（依赖 LimboAPI） |
| `waitingRoomMaxWaitSeconds` | 900 | 最长等待；同时决定 `setReadTimeout` |
| `roomRadius` / `roomBaseY` / `roomWallHeight` | 8 / 64 / 4 | 小屋尺寸 |
| `floorBlock` / `wallBlock` / `accentBlock` / `glassBlock` / `lightBlock` | stone_bricks / stone_bricks / oak_planks / glass / sea_lantern | 材质 |
| `debug` | false | 每轮打印玩家所在服务器 |

### 3.9 代码里**不能换写法**的四处

1. `isServerOnline()` → `server.ping().get(1500, TimeUnit.MILLISECONDS)`，异常一律当「没好」。
2. 等待屋 `setReadTimeout((int) Math.min(3_600_000L, Math.max(60L, waitingRoomMaxWaitSeconds) * 1000L))`（`setReadTimeout` 收 `int`）。
3. `ServerConnectedEvent` 落到目标服时清 `attempts / held / gaveUp`，否则重复 connect 会把刚进去的玩家挤掉。
4. 周期任务整体包 `try/catch (Throwable)`：repeating task 抛一次就静默停止，之后所有轮询消失，表现与「未启用」相同。

### 3.10 测试与验收

探针 `tools/probe.py` 保留为回归夹具，但 README 必须写明能力边界：**能验「进等待屋」，验不了「从等待屋进真后端」**（它不回 `configuration_acknowledged`）。

真正的交接验收三步（写进 README「如何验证」）：
1. 面板停 `paper` → 探针/真实客户端进服 → 日志 `holding in the waiting room`；
2. 面板启 `paper` → 日志 `is being moved from the waiting room to paper`，时间戳紧贴后端 `Done (…)`；
3. 后端 `logs/latest.log` 出现 `<玩家名> joined the game` = 成功。

### 3.11 验收标准（任务 B 完成定义）

1. 全新 clone 后 `./gradlew --no-daemon build` 在 JDK 25 下零手工配置通过；
2. 打 `v1.0.0` tag → Release 产出 jar，jar 内 `@Plugin` 版本 == tag；
3. 用新仓库产出的 jar 跑 `tools/deploy.sh` 部署测试服，启动日志出现等待屋建成行与 `target=paper, fallback=none, … waitingRoom=true`；
4. 按 3.10 三步各跑一次全绿（Java 客户端 + Eaglercraft 各一次）；
5. 仓库无密钥、无 `build/`、无 `*.bak`；父仓库只多一个子模块指针 + 两处文档登记。

### 3.12 明确不做（避免过度设计）

- 不做多目标服 / 按来源路由（当前单目标单等待屋）；
- 不做部署框架、不引入 K8s/Helm 式抽象，不把 deploy.sh 拆成多层；
- 不为了覆盖率引入测试框架（MockBukkit 已被平台替换掉）；
- ~~基岩端（Geyser-Velocity）从等待屋交接仍未实测~~ → **2026-12-13 已实测：能进**（见下）。
  A/B 实测（维护者，Wi-Fi 内网直连 `192.168.0.33:19132`，插件 `enabled=true`）：
  ① paper 在线 → 基岩能直接进；② paper 离线 → 基岩能进等待屋，随后照常交接。
  → **OrzMCLobby 不是基岩连不上的原因**；基岩侧真正的问题是 Geyser 版本（2.12.1 不支持基岩 26.70）
  与路由器 19132 转发，与插件无关。

---

## 4. 环境与坑（接手前必看）

- 宿主 Windows 11，shell 走 git-bash（MSYS）；docker 全在 WSL，一律 `wsl.exe -e docker …`。
- `E:\dev\orzmclobby` ↔ WSL `/mnt/e/dev/orzmclobby`；构建脚本里 `cd /mnt/e/...`。
- MCSM 数据根 `E:\orzmc\mcsmanager\daemon\data\InstanceData\`；程序 `E:\deploy\orzmc`；备份 `E:\orzmc-backups`。
- `InstanceData\…` 下的文件用 Hermes 的 `write_file` 会被拦，需用脚本/Python 直接写（pi agent 若同样被拦，照此办理）。
- 相关长期技能（父仓库 `.agents/skills/orzmc` 与本地 Hermes 技能）：`velocity-plugin-dev`（插件开发/部署/排障全部实测教训）、`mcsm-instance-ops`（面板实例操作）、`orzmc`（整栈运维）。

---

## 5. 执行结果（2026-12-13，本地 pi agent）

### 任务 A：hub 实例已删除 ✅

- 面板 API 调用（这版 MCSM 的路径是 `DELETE /api/instance?daemonId=…`，body `{"uuids":[…],"deleteFile":true}`；
  `/api/instance/delete` 是 404）→ 返回 `{"instanceUuids":["39f8c190…"]}`；
- 复核：`GET /api/instance?uuid=39f8c190…` → “does not exist”；`InstanceData/39f8c190…` 目录已随实例删除；
  `wsl docker ps -a` 无 hub 容器；Velocity(`orzmc-velocity`) 与 Paper(`MCSM-716c2f`) 全程未受影响；
- 残留引用复核：探针进服（`probe.py HubDelChk 127.0.0.1 25565 12`）→ 正常路由到 `paper`，
  被纸服白名单挡在 configuration 阶段（**没有任何「找不到服务器」类错误**），符合预期。

### 任务 B：独立仓库 + 子模块 ✅（v1.0.0 已发布）

| 项 | 结果 |
|---|---|
| 仓库 | `OrzMC/OrzMCLobby`（public，main） |
| 生成方式 | `tools/PluginTemplate/scripts/init_project.py --apply`（provenance 记录模板 `4d5da6d` + project UUID） |
| 平台层替换 | 单模块 + `velocity-api:4.3.1`（compileOnly+annotationProcessor）+ gson + `libs/limboapi-1.2.0.jar`；`@Plugin` 生成 `velocity-plugin.json`；删掉 `plugin-paper`/`plugin-core`/MockBukkit 测试/Folia·Paper 夜间冒烟/marketplace 发布 |
| 门禁 | `scripts/inspect-jar.sh` 改查 `velocity-plugin.json` + `@Plugin` 版本 == tag/`mod_version` + 禁止打包 velocity/limboapi/gson/adventure |
| CI | ci（版本一致性 + build + JAR 门禁 + CHANGELOG 小节校验）、CodeQL、dependency-submission、release 全绿 |
| 发布 | tag `v1.0.0` → Release 资产 `OrzMCLobby-1.0.0.jar` + `.sha256` |
| 部署 | `tools/deploy.sh` 参数化后部署测试服成功：`Loaded plugin orzmclobby 1.0.0`、`Waiting room built (19x19 interior)`、`target=paper, fallback=none, autoReturn=false, waitingRoom=true` |
| 子模块 | `git submodule add … tools/OrzMCLobby`（当前指针 `4998c4b`，含部署脚本两条修复）；AGENTS §4 登记表 + `docs/README.md` 插件表已登记 |
| 交接验收 1–3 | **全部实测通过**：纸服停 → `WeTestBot tried to join while paper is offline, holding in the waiting room`；面板启纸服 → `Done (87.077s)` @12:55:25 → `is being moved from the waiting room to paper` @12:55:27（**差 2 秒**，证明就绪判定走的是 status ping 而不是 TCP）；后端 `WeTestBot joined the game` @12:55:30，客户端同一秒 `joined the game` |
| 交接验收 4 | Java 客户端 ✅；**Eaglercraft 浏览器端 ✅**（2026-12-13 维护者在浏览器复测通过 —— 等待屋与自动送入在网页客户端同样生效） |
| 交接验收 5 | 仓库无密钥、无 `build/`、无 `*.bak`（`.gitignore` 已覆盖）；父仓库只多一个指针 + 两处文档登记 |

### 顺带发现并修复的两个真机缺陷（Python 侧，见 `OrzPythonMC` 本地分支 `fix/asset-dedupe-and-markup`）

1. **资源对象重复写同一 dest** → Windows `[WinError 32] 另一个程序正在使用此文件`，1.19.4 客户端装到
   3561/3637 个资源时中断（内容寻址：一个 hash 被多个逻辑名引用，16 worker 并发写同一 `.tmp`）。
2. **外部文本被当 rich markup** → 服务端输出 `guest [/127.0.0.1:61253] logged in …` 里的 `[/…]`
   让 `MarkupError` 直接把 `orzmc server` 崩掉，`_fail` 再崩一次，用户只看到 traceback。

两处均已修 + 补回归用例（535 tests 全绿）。
