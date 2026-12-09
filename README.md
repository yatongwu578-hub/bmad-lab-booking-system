# bmad-lab-booking-system

实验室设备预约管理系统｜软件工程管理课程大作业｜3 人团队

学生、教师可以查询设备及占用、提交预约、查看本人结果或取消本人预约。管理员可以维护设备、按设备筛选预约、审核和取消、确认设备状态及查看历史。预约以具体设备和北京时间时段为准，申请成功不等于批准。

两轮 Sprint 是同一系统的两轮迭代，8 条与 5 条 Story 均已验收。本次课程最终提交以[公开仓库 `main`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/tree/main)上的系统源码、测试和交付材料为准。

## 项目交付材料

- [项目说明文档（Word）](readMe.docx)
- [系统演示视频（10 分钟，中文字幕）](docs/demo/实验室设备预约管理系统-演示视.mp4) · [直接下载 MP4](https://raw.githubusercontent.com/yatongwu578-hub/bmad-lab-booking-system/main/docs/demo/%E5%AE%9E%E9%AA%8C%E5%AE%A4%E8%AE%BE%E5%A4%87%E9%A2%84%E7%BA%A6%E7%AE%A1%E7%90%86%E7%B3%BB%E7%BB%9F-%E6%BC%94%E7%A4%BA%E8%A7%86.mp4)

视频无音轨。如 GitHub 文件页不提供预览，请下载后用本地播放器观看。

<a name="windows-本地启动"></a>

## Windows 本地运行

使用 **64 位 Windows、Windows PowerShell 5.1、Python 3.13.17 x64、PostgreSQL 17.12 x64、Git 和浏览器**。首次配置需要访问 GitHub 和 Python 包索引。可选的 `Connect` 检查使用 `curl.exe`。依赖锁定于 [requirements.txt](requirements.txt)，包含 Django 5.2.19、psycopg 3.3.9。页面样式随项目交付，不需要 Docker、SQLite、前端构建或公网 CDN。

### 1. 首次配置

**首次配置只用于新的本地演示环境。** 已配置的环境请跳到「2. 已有环境启动」。在同一个普通 Windows PowerShell 窗口按顺序执行以下步骤。

#### 准备工具并检查版本

- 安装 [Python 3.13.17 x64](https://www.python.org/downloads/release/python-31317/) 的 Windows 安装版（保留 `pip`），以及 [Git for Windows](https://git-scm.com/install/windows)。
- 从 [EDB 官方二进制下载页](https://www.enterprisedb.com/download-postgresql-binaries) 获取 **PostgreSQL 17.12 Windows x86-64**。可以只解压，不需要预先创建数据库或启动服务。解压时保留完整目录结构，包括 `bin`、`lib`、`share`，不要只复制 `bin` 或几个 EXE。如果工具报缺少 `VCRUNTIME140.dll` 等错误，从 [Microsoft Visual C++ Redistributable 官方页](https://learn.microsoft.com/zh-cn/cpp/windows/latest-supported-vc-redist) 安装 **x64** 运行库，再重试版本检查。 [工具安装来源及版本依据](docs/team/sprint-1-environment-preparation.md)

以下使用脚本的默认安装位置。若安装在其他位置，先修改 `$basePython` 为 `python.exe` 的完整路径，修改 `$pgBin` 为 PostgreSQL 的 `bin` 目录（不是安装根目录，也不是 `psql.exe`）。路径有空格时保留引号。

```powershell
$basePython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'
$pgBin = 'C:\Program Files\PostgreSQL\17\bin'
$PSVersionTable.PSVersion
Get-Command git.exe -CommandType Application -ErrorAction Stop | Out-Null
git --version
if ($LASTEXITCODE -ne 0) { throw '无法运行 Git，请确认已安装 Git for Windows。' }
if (-not (Test-Path -LiteralPath $basePython -PathType Leaf)) { throw '找不到 Python，请核对 $basePython。' }
& $basePython -c 'import struct, sys; assert sys.version_info[:3] == (3, 13, 17) and struct.calcsize(chr(80)) == 8; print(sys.version.split()[0], struct.calcsize(chr(80))*8)'
if ($LASTEXITCODE -ne 0) { throw '需要 Python 3.13.17 x64，请核对安装路径与版本。' }
foreach ($pgTool in 'postgres.exe', 'initdb.exe', 'pg_ctl.exe', 'pg_isready.exe', 'psql.exe') {
    $pgToolPath = Join-Path $pgBin $pgTool
    if (-not (Test-Path -LiteralPath $pgToolPath -PathType Leaf)) { throw "找不到 $pgTool，请核对 PostgreSQL 的 bin 目录。" }
    $pgVersion = & $pgToolPath --version
    if ($LASTEXITCODE -ne 0 -or $pgVersion -notmatch '\(PostgreSQL\) 17\.12\s*$') { throw "$pgTool 无法运行或版本不是 17.12。" }
    $pgVersion
}
```

首次配置要求 `5433` 和 `8000` 都未被占用。[应用连接配置](lab_booking/database_config.py) 固定使用 `127.0.0.1:5433`，Web 服务使用 `127.0.0.1:8000`。可运行下列命令检查；如有输出，先核对 `OwningProcess`，不要停止无关服务或在已有库上执行 Prepare。

```powershell
Get-NetTCPConnection -State Listen -ErrorAction Stop | Where-Object { $_.LocalPort -in @(5433, 8000) } | Select-Object LocalAddress, LocalPort, OwningProcess
```

#### 克隆项目

选一个较短、可写的父目录，例如 `D:\LabBooking`。下例默认用当前用户目录下的 `LabBooking`，可将 `$cloneParent` 改为实际可用的目录。长路径设置只写入这份克隆，不影响全局 Git 配置。

```powershell
$cloneParent = Join-Path $env:USERPROFILE 'LabBooking'
New-Item -ItemType Directory -Path $cloneParent -Force -ErrorAction Stop | Out-Null
Set-Location -LiteralPath $cloneParent -ErrorAction Stop
git clone --config core.longpaths=true --branch main --single-branch https://github.com/yatongwu578-hub/bmad-lab-booking-system.git
if ($LASTEXITCODE -ne 0) { throw '克隆失败，不使用可能已存在的同名目录继续。' }
Set-Location -LiteralPath '.\bmad-lab-booking-system' -ErrorAction Stop
git rev-parse HEAD
```

#### 初始化数据库并启动

在克隆后的仓库根目录执行 [本地配置与启动脚本](docs/setup-windows.ps1)。Prepare 会安装锁定依赖、新建专用 PostgreSQL 集群和数据库、完成迁移与最小权限检查，并预置演示账号，不必手工执行 SQL。

```powershell
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Prepare -BasePython $basePython -PgBin $pgBin
if ($LASTEXITCODE -ne 0) { throw "首次配置退出 $LASTEXITCODE，先核对日志，不继续启动。" }
```

脚本两次提示 `Type … to migrate it` 时，先核对库名、登录角色、服务版本和迁移计划，再输入以下对应库名并回车。

| 提示顺序 | 要输入的库名 | 核对的登录角色 |
| --- | --- | --- |
| 第一次 | `lab_booking` | `lab_booking_migrator`，演示库迁移与账号预置 |
| 第二次 | `test_lab_booking` | `lab_booking_test`，隔离测试库，不用于启动 Web |

配置成功的预期结果为每库 **19 条迁移记录、12 张 `public` 表**，演示库运行角色 `lab_booking_app` 的权限检查两次显示 `LOCAL_ACL_EXACT`，新增 4 个演示账号，测试库无演示账号和会话。 [预约基础 ACL](_bmad-output/implementation-artifacts/story-2-1-targeted-independent-recheck/d041-authorization-reviewed.sql) · [审核历史 ACL](_bmad-output/implementation-artifacts/story-2-5-review-support/story-2-5-w01-grant.sql) · [设备状态两列差集](_bmad-output/implementation-artifacts/story-3-1-formal-acl.sql)

Prepare 成功后运行 Serve，并保持该窗口开启。在浏览器访问 [本机登录页](http://127.0.0.1:8000/login/)，按「3. 登录和演示路线」验证。

```powershell
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Serve -PgBin $pgBin
```

若中途失败，查看 `%LOCALAPPDATA%\LabBooking\SetupLogs` 中最新的 Prepare 日志，保留现场，不清空目录或对已部分初始化的库直接重跑。

### 2. 已有环境启动

**由上述脚本配置的环境**，以后从仓库根目录只运行 Serve。它会核对本机监听、数据库、迁移和权限，必要时只启动自己管理的 PostgreSQL 集群，不会重新初始化。若当时使用非默认 PostgreSQL 路径，仍要传入相同的 `-PgBin`；下例使用默认路径。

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

### 3. 登录和演示路线

打开 [本机登录页](http://127.0.0.1:8000/login/)。首次配置生成的账号和口令只保存在本机。把 `%LOCALAPPDATA%\LabBooking\LocalSetup` 粘贴到文件资源管理器地址栏，在 `accounts.json` 中按下表用户名私下查阅口令。已有环境使用自己的演示账号，不需要重跑 Prepare。不要提交、共享或录制口令。

可另开一个 PowerShell 窗口，切换到同一仓库根目录后运行以下命令。**HTTP 200 只代表登录页可访问。** 请分别实际登录，在「我的身份」核对角色。切换角色前先退出，或使用独立浏览器会话。

```powershell
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Connect
```

| 顺序 | 角色 | 可操作路径 |
| --- | --- | --- |
| 1 | 管理员 `demo-admin` | 新增一件合成设备，从目录进入详情，编辑基础资料。 |
| 2 | 学生 `demo-student` | 查设备指定日期占用，提交一个合法未来时段，到「我的预约」查看待审核结果。另建一条不冲突的样本，验证本人可在开始前取消。 |
| 3 | 教师 `demo-teacher` | 对学生已占用的同一设备和时段提交一次，预期冲突；选择相邻的空时段提交成功。本人看不到他人的预约详情，管理入口不可操作。 |
| 4 | 管理员，再回师生 | 在「预约管理」按设备筛选，批准学生待审并核对仍占用，拒绝教师待审并保存原因，再取消学生批准后的未来样本。可从设备详情切换维修或停用、查看历史、恢复可用。师生回本人结果与占用页核对变化。 |

使用**未来的北京时间整点**，同日、至少一小时、最晚 23:00。以合成数据演示，不显示密码、令牌、会话标识或个人数据。示范时可将「同一时段冲突」「批准保留占用」「拒绝或取消释放占用」与两次 Sprint 的范围、真实人机取舍及实验 A 的方法和局限一起说明。

在 Serve 窗口按 Ctrl+C 关闭 Web 服务。如需停止由本脚本管理的 PostgreSQL，关闭 Web 后运行 `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\docs\setup-windows.ps1 -Phase Stop`，不会删除数据。非默认 PostgreSQL 安装同样传入 Prepare 使用的 `-PgBin`。自动化测试不属于启动步骤。如确需另行测试，使用预迁移且无账号、会话的 `test_lab_booking` 与 `LAB_BOOKING_DB_MODE=test`，不得切换正式或演示库执行。

### 常见启动问题

| 现象 | 先检查什么 |
| --- | --- |
| 克隆报 `Filename too long` | 在可写的短父目录内用上面的 `--config core.longpaths=true` 命令，选择新的目标目录，不进入检出失败的副本。 |
| 找不到 Python 或 PostgreSQL，或版本校验失败 | 检查 Python 补丁版本和位数、`psql --version` 以及 PostgreSQL 服务端版本。用 `-BasePython`、`-PgBin` 指定正确安装，别复制别人已有的 `.venv`。 |
| PostgreSQL 报缺少 DLL 或 `initdb` 找不到初始化文件 | 检查 x64 Visual C++ 运行库，以及 PostgreSQL 发行包的 `bin`、`lib`、`share` 是否完整且位于同一安装根目录。 |
| pip 安装失败 | 查看 Prepare 日志中首个失败阶段，核对包索引连通性及锁定版本能否取得 Windows x64 wheel。不要为了绕过错误改依赖版本。 |
| 5433 或 8000 已占用，或 Serve 报配置不完整 | 先核对监听进程和 Prepare 日志。脚本不会杀掉其他进程。只在环境完全新建时执行 Prepare，部分初始化后不要直接重跑或清空目录。 |
| 脚本提示 `PGHOST`、`PGPORT` 等变量冲突 | 只在本次部署的 PowerShell 窗口清除脚本列出的冲突变量，不覆盖应用的固定连接目标。 |
| 数据库认证、迁移或权限核对失败 | 核对既有库确为本应用的 `lab_booking`、应用角色为 `lab_booking_app`，并检查受保护的 `PGPASSFILE`、19 项迁移及预期 ACL。不要以迁移账号启动 Web，也不要手工扩大权限绕过检查。 |
| 页面打不开或能打开却无法登录 | 确认 Serve 窗口仍在运行，打开带末尾斜杠的 `/login/`，不是 Django 的 `/admin/`。HTTP 200 只说明登录页可访问。由 Prepare 安装的环境，在生成的 `accounts.json` 核对账号和口令；已有环境使用该环境的账号。 |

## 已有本机验证

以下技术结果对应源码提交 [69321fd](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66)。执行环境及覆盖范围见[技术验证记录](docs/final-acceptance-draft-69321fd.md#实际验证范围)。

| 项目 | 实际技术结果 |
| --- | --- |
| 项目集成 | 13 条 Story、18 条 FR 已映射。Django 定向测试 **12/12**，Chrome 三角色桌面／窄屏 **73 项带文档响应的走查、81 条 HTTP 回执**。历史回归 **172/172** 单独记录。 [集成报告与回执](docs/final-integration-and-nfr-evidence-69321fd.md) |
| NFR-001 并发一致性 | 可绑定的历史 **20 个独立请求 × 10 轮**，每轮 1 成功、19 明确冲突、1 条有效待审占用，零无应答、无重叠有效占用；边界竞争证据分列，未重跑，不作为延迟指标。 [原件版本绑定](_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json) |
| NFR-002 权限隔离 | **175/175，163 例复用、12 例收尾实测**，已登记适用项缺证 0。按角色、入口、方法、对象和授权阶段去重，合法对照、CSRF、格式及方法检查另列。 [收尾报告](docs/final-nfr-002-closeout-69321fd.md) · [逐例台账](docs/final-nfr-002-case-ledger-69321fd.md) |

[界面截图索引](_bmad-output/implementation-artifacts/ui-screenshot-index.html)

## 课程交付与团队

课程要求以[老师最新通知和课程基线](docs/course-requirements.md)为准。M1～M4 仅作内部管理，取消阶段性教师验收和实验 B，保留实验 A。两轮 Sprint 属于同一个系统的迭代开发。本作业最终提交唯一 GitHub 项目仓库链接，截止日期为 **2026 年 12 月 12 日**。

规划、评审与实施记录保留各阶段形成时的真实状态。项目最终实现以正式源码、Sprint 验收与测试证据为准，配置、启动及使用以本 README 为准。[交付文件清单](docs/final-delivery-manifest-69321fd.md)区分正式交付、历史过程与技术证据。

| 交付内容 | 入口与实际状态 |
| --- | --- |
| 产品与追溯 | [产品简报](_bmad-output/planning-artifacts/product-brief.md) · [正式 PRD](_bmad-output/planning-artifacts/PRD.md) · [FR → ADR → Story／AC → Test](docs/project-traceability.md) |
| 架构与就绪 | [Architecture／8 条 ADR](_bmad-output/planning-artifacts/architecture.md) · [project-context／14 条规则](_bmad-output/planning-artifacts/project-context.md) · [实施就绪 CONCERNS 及实际处置](_bmad-output/planning-artifacts/implementation-readiness.md) |
| 迭代 | [3 Epic／13 Story](_bmad-output/planning-artifacts/epics.md) · [Sprint 8／5 计划](_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 状态](_bmad-output/implementation-artifacts/sprint-status.yaml) · [Sprint 1 验收](_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 2 验收](_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) |
| 人机决策与实验 A | [根目录决策日志](decision-log.md) · [实验 A 封账、五项度量和局限](docs/team/experiment-a-implementation-evidence.md) · [延期台账](_bmad-output/implementation-artifacts/deferred-work.md) |
| 项目复盘与交付 | [根目录复盘](retrospective.md)包含两轮回顾及三名组员对复盘定稿的确认。[十类产物和 PPT 核查](docs/final-delivery-audit-69321fd.md) · [交付文件清单](docs/final-delivery-manifest-69321fd.md) · [技术验证记录](docs/final-acceptance-draft-69321fd.md)。 |

| 成员 | 实际分工与贡献 |
| --- | --- |
| 吴亚彤 | 组长和 Codex 主操作者，负责组织、环境与集成、取舍及阶段验收。|
| 罗思婕 | 需求覆盖和业务边界审核，提供 PRD、Epic/Story 和 Sprint 范围意见。|
| 周何馨 | 质量与风险审核，检查架构、并发、权限和实验取证方案。|

### 团队协作与提交方式

三名成员按分工独立审核，团队共同讨论重要需求、架构取舍和实施风险。讨论确定的修改主要由负责人吴亚彤汇总，通过 Codex 统一落实、集成，并使用负责人账号提交。罗思婕和周何馨也分别使用各自的 GitHub 账号提交了署名审核材料。

[罗思婕的业务审核](docs/team/sprint-planning-business-review.md) · [周何馨的质量审核](docs/team/sprint-planning-quality-review.md) · [PRD 审核意见处置](docs/team/round2-review-disposition.md) · [Sprint 计划审核意见处置](docs/team/sprint-planning-review-disposition.md) · [人机决策日志](decision-log.md) · [三名成员对复盘定稿的确认](retrospective.md#三名成员统一确认与历史反馈)

### AI 使用声明

项目使用 ChatGPT Plus 下的 Codex，配合安装版 BMAD-Method **6.12.4**，协助规划、设计、编码、独立评审、测试与证据整理。2026-11-28 实验 A 的 X/Y 开发、独立首评及复核共六个会话，元数据均记录 **Codex TUI 0.172.0 / `gpt-6.2-sol`**。这一版本声明不外推到未经同样核对的历史会话。AI 输出、实际测试、组员意见与人工决定分开保存。 [BMAD 安装清单](_bmad/_config/manifest.yaml) · [脱敏会话元数据与阶段证据索引](docs/team/final-delivery-evidence-notes-69321fd.md#ai-会话及版本) · [实验 A 封账](docs/team/experiment-a-implementation-evidence.md)
