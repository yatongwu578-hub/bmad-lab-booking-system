# bmad-lab-booking-system

实验室设备预约管理系统｜软件工程管理课程大作业｜3 人团队

学生、教师可以查询设备及占用、提交预约、查看本人结果或取消本人预约。管理员可以维护设备、按设备筛选预约、审核和取消、确认设备状态及查看历史。预约以具体设备和北京时间时段为准，申请成功不等于批准。

## Windows 本地运行

使用 **64 位 Windows、Windows PowerShell 5.1、Python 3.13.17 x64、PostgreSQL 17.12 x64、Git 和浏览器**。准备依赖时需能访问项目所用的 Python 包索引，`Connect` 可选步骤需 `curl.exe`。PostgreSQL 的 `127.0.0.1:5433` 是 [应用连接配置](lab_booking/database_config.py) 固定值，不是历史测试临时端口；README 启动路径使用本机 `127.0.0.1:8000`。依赖锁定于 [requirements.txt](requirements.txt)，包含 Django 5.2.19、psycopg 3.3.9。页面样式随项目交付，不需要 Docker、SQLite、前端构建或公网 CDN。 [工具安装来源及版本依据](docs/team/sprint-1-environment-preparation.md)

### 1. 首次配置

在普通 Windows PowerShell 运行。先安装指定 Python 版本，以及提供 `postgres.exe`、`initdb.exe`、`pg_ctl.exe`、`pg_isready.exe`、`psql.exe` 的 PostgreSQL 二进制。可以只解包 PostgreSQL，不需要让安装器在 5433 启动服务。**首次配置只用于新的本地演示环境**。如 5433 或 8000 已有监听，先核对归属。不要停止无关实例，不要在已有库上重跑首次配置。

```powershell
git clone https://github.com/yatongwu578-hub/bmad-lab-booking-system.git
if ($LASTEXITCODE -ne 0) { throw '克隆失败，不使用可能已存在的同名目录继续。' }
Set-Location -LiteralPath '.\bmad-lab-booking-system'
git rev-parse HEAD

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Prepare
if ($LASTEXITCODE -ne 0) { throw "首次配置退出 $LASTEXITCODE，先核对日志，不继续启动。" }

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Serve
```

脚本默认从当前用户的 `%LOCALAPPDATA%\Programs\Python\Python313\python.exe` 找 Python，从标准安装位置 `C:\Program Files\PostgreSQL\17\bin` 找 PostgreSQL。安装位置不同时，向 Prepare 传入 `-BasePython` 和 `-PgBin`，分别指向你机器上的解释器文件及 PostgreSQL 的 `bin` 目录。Serve 和 Stop 继续使用相同的 `-PgBin`。脚本如提示 `PGHOST`、`PGPORT`、`PGPASSWORD` 等变量冲突，请只在当前专用 PowerShell 移除提示的变量，不覆盖固定连接目标。 [本地配置与启动脚本](docs/setup-windows.ps1)

Prepare 按以下顺序执行。它记录阶段与原生命令退出码，失败时停止，不需要去旧 Story 文档逐条重放授权。

1. **安装依赖并建库建角色。** 新建项目 `.venv`、独立 SCRAM PostgreSQL 集群和本机凭据，集群只监听环回地址。两库撤销 PUBLIC 的库级权限，三个角色均无集群级特权。
2. **分别迁移两库。** 按下表核对两次提示中的实际库、登录角色、服务版本和迁移计划，确认后输入对应库名。运行检查、迁移及回读后，每库应有 **19 条迁移记录、12 张公共表**，且无待执行迁移。
3. **一次性补齐新库最小权限。** 演示库迁移后，由库所有者在一个事务中授予完整的运行权限，再由应用角色独立复核。预期两次出现 `LOCAL_ACL_EXACT`。权限含账号认证、会话、设备新增及编辑、设备状态单列写入、预约读取／创建／状态更新和处理历史读／追加；不授业务表整表写入、历史修改删除、序列权或转授权。 [预约基础 ACL](_bmad-output/implementation-artifacts/story-2-1-targeted-independent-recheck/d041-authorization-reviewed.sql) · [审核历史 ACL](_bmad-output/implementation-artifacts/story-2-5-review-support/story-2-5-w01-grant.sql) · [设备状态两列差集](_bmad-output/implementation-artifacts/story-3-1-formal-acl.sql)
4. **预置本地演示账号。** 使用迁移角色读取本机新生成的受保护 JSON。预期新增 4、跳过 0；独立测试库不写演示账号或会话。不要拷贝正式凭据、数据库或虚拟环境。

| 模式 | 库／角色 | 用途 |
| --- | --- | --- |
| `migration` | `lab_booking`／`lab_booking_migrator` | 演示库所有者，迁移与预置 |
| `runtime` | `lab_booking`／`lab_booking_app` | 实际网页登录及操作，只获运行权限 |
| `test` | `test_lab_booking`／`lab_booking_test` | 预建空隔离库，仅用于独立自动化，不用于启动 Web |

Prepare 的日志在 `%LOCALAPPDATA%\LabBooking\SetupLogs`。本地新凭据、演示账号清单及集群数据在受保护的 `%LOCALAPPDATA%\LabBooking\LocalSetup`，不在仓库内。按用户名在该目录的 `accounts.json` 私下查找口令，不输出或录屏。脚本无法检查端口、发现已有监听或目录、不匹配自己创建的 PostgreSQL 数据目录或进程时会停止。若首次配置中途失败，保留日志并核对当前阶段，不清空路径、不把整套命令直接重放到已部分初始化的库。

### 2. 已有环境启动

**由上述脚本配置的环境**，以后从仓库根目录只运行 Serve。它要求首次配置完成，再核对本机监听、连接、迁移账本和权限。必要时启动自己的 PostgreSQL 集群，不会再建库、迁移、授权或预置。

```powershell
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Serve
```

**先前已准备好的其他本地环境**，先确认既有 PostgreSQL 已在 `127.0.0.1:5433` 运行、演示库的 19 项迁移及完整 ACL 已到位，使用那套环境原有的受保护凭据和解释器，不执行 Prepare。下例为原环境的默认凭据路径，实际不同时替换成对应的绝对路径。

```powershell
$venvPython = (Resolve-Path -LiteralPath '.\.venv\Scripts\python.exe').Path
$env:PGPASSFILE = Join-Path $env:LOCALAPPDATA 'LabBooking\PostgreSQL17\pgpass.conf'
$env:LAB_BOOKING_DB_MODE = 'runtime'
if (-not $env:LAB_BOOKING_SECRET_KEY) {
    $env:LAB_BOOKING_SECRET_KEY = & $venvPython -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
    if ($LASTEXITCODE -ne 0) { throw '生成本机应用密钥失败。' }
}
& $venvPython -B manage.py runserver 127.0.0.1:8000 --noreload
```

运行服务时保持前台窗口打开。若 8000 已有监听，核对归属，不启动重复进程。重新生成应用密钥后需重新登录。运行只允许 `runtime`，不使用迁移角色、测试库或公网监听。 [启动守卫](accounts/management/commands/runserver.py) · [应用配置](lab_booking/settings.py)

### 3. 实际登录和演示路线

打开 [本机登录页](http://127.0.0.1:8000/login/)。可在另一个窗口运行 `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Connect` 核对登录页 HTTP 200。**能打开页面不等于登录成功**。使用本地准备的账号登录，在「我的身份」核对角色。切换角色时先退出或使用独立浏览器会话。

| 顺序 | 角色 | 可操作路径 |
| --- | --- | --- |
| 1 | 管理员 `demo-admin` | 新增一件合成设备，从目录进入详情，编辑基础资料。 |
| 2 | 学生 `demo-student` | 查设备指定日期占用，提交一个合法未来时段，到「我的预约」查看待审核结果。另建一条不冲突的样本，验证本人可在开始前取消。 |
| 3 | 教师 `demo-teacher` | 对学生已占用的同一设备和时段提交一次，预期冲突；选择相邻的空时段提交成功。本人看不到他人的预约详情，管理入口不可操作。 |
| 4 | 管理员，再回师生 | 在「预约管理」按设备筛选，批准学生待审并核对仍占用，拒绝教师待审并保存原因，再取消学生批准后的未来样本。可从设备详情切换维修或停用、查看历史、恢复可用。师生回本人结果与占用页核对变化。 |

使用**未来的北京时间整点**，同日、至少一小时、最晚 23:00。以合成数据演示，不显示密码、令牌、会话标识或个人数据。示范时可将「同一时段冲突」「批准保留占用」「拒绝或取消释放占用」与两次 Sprint 的范围、真实人机取舍及实验 A 的方法和局限一起说明。

结束应用用前台 Ctrl+C。仅需停止由本脚本管理的 PostgreSQL 时，应用关闭后运行 `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Stop`；不会删除数据。自动化测试不属于启动步骤。如确需另行测试，使用预迁移且无账号、会话的 `test_lab_booking` 与 `LAB_BOOKING_DB_MODE=test`，不得切换正式或演示库执行。

### 常见启动问题

| 现象 | 先检查什么 |
| --- | --- |
| 找不到 Python 或 PostgreSQL，或版本校验失败 | 检查 Python 补丁版本和位数、`psql --version` 以及 PostgreSQL 服务端版本。用 `-BasePython`、`-PgBin` 指定正确安装，别复制别人已有的 `.venv`。 |
| pip 安装失败 | 查看 Prepare 日志中首个失败阶段，核对包索引连通性及锁定版本能否取得 Windows x64 wheel。不要为了绕过错误改依赖版本。 |
| 5433 或 8000 已占用，或 Serve 报配置不完整 | 先核对监听进程和 Prepare 日志。脚本不会杀掉其他进程。只在环境完全新建时执行 Prepare，部分初始化后不要直接重跑或清空目录。 |
| 数据库认证、迁移或权限核对失败 | 核对既有库确为本应用的 `lab_booking`、应用角色为 `lab_booking_app`，并检查受保护的 `PGPASSFILE`、19 项迁移及预期 ACL。不要以迁移账号启动 Web，也不要手工扩大权限绕过检查。 |
| 页面打不开或能打开却无法登录 | 确认 Serve 窗口仍在运行，打开带末尾斜杠的 `/login/`，不是 Django 的 `/admin/`。HTTP 200 只说明登录页可访问。由 Prepare 安装的环境，在生成的 `accounts.json` 核对账号和口令；已有环境使用该环境的账号。 |

## 已有本机验证

证据绑定已测源码候选 [69321fd](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66)，不是重跑结果或负责人全项目签收。

| 项目 | 实际技术结果 |
| --- | --- |
| 最终集成 | 13 条 Story、18 条 FR 已映射。候选定向 Django **12/12**，Chrome 三角色桌面／窄屏 **73 项带文档响应的走查、81 条 HTTP 回执**。历史 **172/172** 不是该候选最终实测结果。 [集成报告与回执](docs/final-integration-and-nfr-evidence-69321fd.md) |
| NFR-001 并发一致性 | 可绑定的历史 **20 个独立请求 × 10 轮**，每轮 1 成功、19 明确冲突、1 条有效待审占用，零无应答、无重叠有效占用；边界竞争证据分列，未重跑，不作为延迟指标。 [原件版本绑定](_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json) |
| NFR-002 权限隔离 | **175/175，163 例复用、12 例收尾实测**，已登记适用项缺证 0。按角色、入口、方法、对象和授权阶段去重，合法对照、CSRF、格式及方法检查另列。 [收尾报告](docs/final-nfr-002-closeout-69321fd.md) · [逐例台账](docs/final-nfr-002-case-ledger-69321fd.md) |

[最终验收记录草稿](docs/final-acceptance-draft-69321fd.md) · [D-069 UI 专项决定](decision-log.md#d-069-2026-12-01-负责人最终验收全系统-ui-优化) · [界面截图索引](_bmad-output/implementation-artifacts/ui-screenshot-index.html)

本 README 的 [启动脚本](docs/setup-windows.ps1) 不在已测业务候选 `69321fd` 的 Git 树中。已有独立的 [Connect 脱敏回执](docs/team/final-delivery-evidence-notes-69321fd.md#已有-connect-回执) 只证明原机 `GET /login/` 返回 200。含 README 和脚本的交付版从干净克隆执行 Prepare → Serve → 登录尚无实证。

## 课程交付与团队

课程要求以 [2026-11-05 通知和课程基线](docs/course-requirements.md) 为准。M1～M4 仅作内部管理，取消阶段性教师验收和实验 B。实验 A 保留。最终提交唯一 GitHub 项目链接，团队转述的截止日期为 2026-12-02。

| 交付内容 | 入口与实际状态 |
| --- | --- |
| 产品与追溯 | [产品简报](_bmad-output/planning-artifacts/product-brief.md) · [正式 PRD](_bmad-output/planning-artifacts/PRD.md) · [FR → ADR → Story／AC → Test](docs/project-traceability.md) |
| 架构与就绪 | [Architecture／8 条 ADR](_bmad-output/planning-artifacts/architecture.md) · [project-context／14 条规则](_bmad-output/planning-artifacts/project-context.md) · [实施就绪 CONCERNS 及实际处置](_bmad-output/planning-artifacts/implementation-readiness.md) |
| 迭代 | [3 Epic／13 Story](_bmad-output/planning-artifacts/epics.md) · [Sprint 8／5 计划](_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 状态](_bmad-output/implementation-artifacts/sprint-status.yaml) · [Sprint 1 验收](_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 2 验收](_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) |
| 人机决策与实验 A | [根目录决策日志](decision-log.md) · [实验 A 封账、五项度量和局限](docs/team/experiment-a-implementation-evidence.md) · [延期台账](_bmad-output/implementation-artifacts/deferred-work.md) |
| 项目收尾 | [根目录复盘](retrospective.md)包含两轮回顾，Sprint 2 与项目复盘已由三名组员统一确认定稿。[十类产物和 PPT 核查](docs/final-delivery-audit-69321fd.md) · [交付文件清单](docs/final-delivery-manifest-69321fd.md) · [最终验收记录草稿](docs/final-acceptance-draft-69321fd.md)。 |

| 成员 | 实际分工与贡献 |
| --- | --- |
| 吴亚彤 | 组长和 Codex 主操作者，负责组织、环境与集成、取舍及阶段验收。 [人工决定](decision-log.md) |
| 罗思婕 | 需求覆盖和业务边界审核，提供 PRD、Epic/Story 和 Sprint 范围意见。 [需求审核](docs/team/round2-requirements-review.md) · [Sprint 业务审核](docs/team/sprint-planning-business-review.md) |
| 周何馨 | 质量与风险审核，检查架构、并发、权限和实验取证方案。 [架构质量审核](docs/team/m2-architecture-quality-review.md) · [Sprint 质量审核](docs/team/sprint-planning-quality-review.md) |

### AI 使用声明

项目使用 ChatGPT Plus 下的 Codex，配合安装版 BMAD-Method **6.12.4**，协助规划、设计、编码、独立评审、测试与证据整理。2026-11-28 实验 A 的 X/Y 开发、独立首评及复核共六个会话，元数据均记录 **Codex TUI 0.172.0 / `gpt-6.2-sol`**。这一版本声明不外推到未经同样核对的历史会话。AI 输出、实际测试、组员意见与人工决定分开保存。 [BMAD 安装清单](_bmad/_config/manifest.yaml) · [脱敏会话元数据与阶段证据索引](docs/team/final-delivery-evidence-notes-69321fd.md#ai-会话及版本) · [实验 A 封账](docs/team/experiment-a-implementation-evidence.md)
