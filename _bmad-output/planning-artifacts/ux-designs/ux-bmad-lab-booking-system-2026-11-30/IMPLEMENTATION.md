# 全系统 UI 优化 · 实施与验收提案

**负责人已批准下列展示层方案并授权隔离实施。** [D-068](../../../../decision-log.md#d-068-2026-11-30-负责人批准全系统-ui-设计与隔离实施) · [实施差异与验证交接](../../../implementation-artifacts/ui-implementation-handoff.md)。方案及批准不代表独立评审或最终验收，不授权正式数据库操作、Git 提交或推送。

## 基线与现状

- `HEAD`、本地 `origin/main` 引用和 `49f0b94` 解析出的完整提交一致，均为 **`49f0b94b236a70073e20e5fe10f883ed6e11f62c`**。当前依据为本地 Git 对象，未联网验证远端实时状态。工作区有既有历史日志与未跟踪证据，目标应用、正式规划及当前文档未见既有修改，不清理或纳入本轮差异。[Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/49f0b94b236a70073e20e5fe10f883ed6e11f62c)
- 按 [课程约束](../../../../docs/course-requirements.md)、[UI 交接](../../../../docs/ui-optimization-handoff.md)、[最终验收交接](../../../../docs/final-acceptance-prep.md)、[正式 PRD](../../PRD.md)、[Architecture 及 8 ADR](../../architecture.md)、[Architecture Spine](../../architecture/architecture-bmad-lab-booking-system-2026-11-05/ARCHITECTURE-SPINE.md)、[project-context](../../project-context.md)、[Epics/Stories](../../epics.md)、[决策日志](../../../../decision-log.md)、[延期台账](../../../implementation-artifacts/deferred-work.md)、[README](../../../../README.md) 及实际路由、模板、静态清单、视图/表单和 Django 测试编制。README 中早期的“3.1 backlog”等为历史语境，实际状态以 D-067、3.1 正式验收及基线为准。
- [3.1 最终验收](../../../implementation-artifacts/story-3-1-final-acceptance.md) 的历史口径是 Django 172 项中 171 通过、0 失败、1 既有可选 Chrome 跳过，另有 45/45 探针、50/50 HTTP 权限负例。它们不是本轮结果。源码基线共 14 个 Django 测试模块、172 个测试方法。

| 源码观察 | 设计措施／实测重点 |
| --- | --- |
| 设备目录系以 `equipment/catalog_base.html` 提供简单壳，其余多数模板自行写 HTML；新增设备表单和结果缺少与其余页面一致的 main/viewport。 | 全局壳、标题、品牌、角色导航及返回位置共用。登录及通用故障用轻量壳。回链按既有对象和角色条件保留。 |
| 目录依靠编号链接和普通文字；占用三组同级列表；预约长表两类状态及操作安置分散。 | 状态样式和语义标题明确，目录可页内检索，占用以实际区间分组，预约把对象、状态、原因及合法动作排开。状态不因颜色隐藏文字。 |
| 表单、确认、成功和故障各自布局；同一 URL 可返回多个不同页面；未知结果可能无对象可导航。 | 统一对象摘要、原生表单、显式确认与放弃、结果反馈。仅复用现有安全核查信息。严格区分 201、302、400、403、404、405、409、503 及框架 500。 |
| 长表没有统一滚动区。设备说明内联 `pre-wrap`，管理员列表仅给操作列 `nowrap`。 | 表格独立滚动可键盘操作，长说明/原因换行显示，保留计算后的 `white-space: pre-wrap` 和 HTML 自动转义。焦点与中文排版须实测后确认。 |
| 本基线无项目 CSS/JS/字体图标资源，无 `django.contrib.staticfiles`、`STATIC_URL`、`STATIC_ROOT`；`DEBUG=False`，运行入口有运行库保护。 | 共用仓库本地 CSS 模板片段，随 HTML 同响应交付，不新增静态路由/CDN/前端构建。保留作用域和运行保护，实际查 CSS 命中、不发公网请求、控制台与网络无意外失败。 |
| 默认框架错误、直接返回的中文错误和模板内错误并存。 | 三类各有覆盖，不能只增加 `403.html`、`404.html` 就算完成。按下面限定的最小渲染改动处理。 |

## 一次确认的设计边界

1. **设备目录检索只做展示增强。** 用已渲染的设备编号、名称、类别、位置及现有设备状态做本地匹配，原 GET 不变。预约管理的 `equipment` 是原有服务端精确筛选，不共用目录逻辑。如果需要新后端搜索、查询参数或持久化，另列范围，不在此轮实施。
2. **师生历史只到正式授权。** 保留本人全部预约、已有状态及处理原因，不投影管理员完整审计记录、执行者或未授权时间。管理详情与设备历史保留完整原字段与原权限。管理员批准/拒绝维持 POST-only，批准的对象确认在原详情内，放弃只回原合法页面或不提交，不增加批准/拒绝 GET 确认路径。
3. **共用 CSS 随模板交付。** 首选单一仓库 CSS 片段，由基模板引入到 `<style>`，无第三方依赖、无 URL、无新静态设置。`DEBUG=False` 下必须在实际 Chrome 核实。少量目录脚本如果采用同策略，仅筛已在 DOM 内的行，不读取账户或预约信息，无后台网络。若团队坚持独立静态 HTTP 文件，需另列本机/离线交付方案及影响再确认，不启用 `DEBUG` 或放宽 runserver/WSGI 守卫。
4. **明确批准错误展示与导航触点。** 现有业务视图显式返回对象不会经过 Django 错误处理器，单改模板无法完全统一。建议只在 `equipment/views.py`、`reservations/views.py` 明确错误响应出口调用展示助手，不改服务调用、异常捕获、授权、事务或返回分支。优先用 Django 默认发现的 `400.html`、`403.html`、`403_csrf.html`、`404.html`、`500.html`，不覆写错误 handler 或 CSRF 机制，不回显异常、路径或内部 CSRF 原因，500 不依赖 request 或 DB。框架 405 仅在请求呈现边缘统一外观，保留原 `Allow`，不得改写方法装饰器、HEAD/OPTIONS、表单格式校验或 redirect。若需中间件，仅适配默认 405，不改其它响应、不读写 DB 或解析表单。全局业务导航需要 Django 的 request 模板上下文处理器，因为当前未配置且部分模板未传账户，角色与活跃路径仅在正常业务壳求值，通用错误壳不读取身份。没有安全类型上下文时可用中性反馈，不解析中文内容推断事务结果。所有错误未准确对齐原状态、原必要文案、缓存/其他相关头、无敏感信息之前不送审。
5. **开放延期仍开放。** 3.1-D01 只把当前状态和历史分别标清，不宣称同一快照、不改读取方式，2.3-P05 可做本人原因的安全换行并复核但不自动销账，2.8-D01 未知取消结果不发明对象回链；既有全量/清除筛选入口继续可用，未知页面不引导重复操作。其余延期不搭车改变。出现正式 AC、权限或数据一致性影响，暂停该差异并请团队决定，不把展示轮次当重新验收旧 Story。

## 预计文件差异与实施顺序

| 批次 | 预计触点 | 完成条件 |
| --- | --- | --- |
| A. 外壳与共用组件 | 25 个基线模板均纳入覆盖，不要求每个原文件有字节变更。建议在已启用的 app 模板目录新增共享 `ui/base.html`、`ui/plain_base.html`、`ui/_styles.html` 及少量 nav/反馈局部，原 `catalog_base.html` 保持兼容。 | 登录、身份、角色外壳和两个状态组件一致。没有新 URL 或公共应用服务。 |
| B. 核心页面与结果 | `accounts/templates/accounts/`、`equipment/templates/equipment/`、`reservations/templates/reservations/` 的现有模板。目录本地脚本可用 `ui/_catalog_filter.html`。 | 按 U01–U19、T01–T25 顺序完成，不停在登录、目录和几张主要页。389px 等临界宽度不影响必要动作。 |
| C. 错误渲染最小差异 | 已启用 app 的 `templates/400.html` 等通用错误模板、必要的共用局部及 `lab_booking/error_pages.py`。仅在批准范围内修改上述两份 views 的显式出口，`lab_booking/settings.py` 只挂业务模板的 request 上下文处理器及必要的 405 展示适配，不动 `lab_booking/urls.py` 或其它 URLconf。 | 比对基线与候选 HTTP 方法、状态、Allow、原 Location、必要 Cache-Control、Vary/Cookie、CSRF 和内容拒绝语义，保持 500 非敏感。 |
| D. 验证与交接 | 必须时只等价调整 14 个既有测试模块中的结构定位，不触碰历史结果；独立新增 UI 浏览器验证及 PowerShell 归档入口（测试工具目录），新增证据目录 `_bmad-output/implementation-artifacts/ui-run-<时间>-<id>/`。README 只补与本轮有关的运行/证据说明。 | 开发真实自测及可重跑批次完成，形成候选差异、已知限制和新会话独立评审交接。 |

非范围：模型、迁移、服务、策略、事务、连接/数据库设置、依赖锁定、正式 PRD/FR/NFR、Story/AC、ADR、Sprint 状态、历史验收和实验数据。若区分错误类型所需的任何信息当前视图没有提供，只允许已批准的展示元数据和同分支渲染；新增业务源码能力需先说明并暂停相关差异。

## 规则保护与可执行证据

| 保护契约 | 实施自测断言 |
| --- | --- |
| 19 路由、原方法、认证与角色 | 输出改前/改后路由名、路径和方法对照，包含 405 的 `Allow`、HEAD/OPTIONS、登录安全 `next`。学生甲/乙、教师、管理员、匿名和失效会话负例不扩权，不以 Django staff 标志充当业务身份。 |
| 原生表单与 CSRF | 核对 action/method/enctype、名称/提交体及跳转，包括 `username`、`password`、`next`、`date`、`equipment`、`start_at`、`end_at`、`status`、`reason`、`csrfmiddlewaretoken` 及设备字段。本人取消 POST 只有 CSRF；设备状态 POST 恰为 `status`+CSRF；设备编辑不发送编号或状态；批准无新增隐藏字段；拒绝/管理员取消原因保留，不给提交按钮加 name。放弃不发业务 POST。 |
| 同一时区、区间与状态 | 按 FR-004/006/007 复验时间边界、有效/历史/补集、原生日期控件和相邻可申请的实际行为。Chrome 不生成新的业务时间，不把可用或空闲解释成许可。所有设备/预约状态保留正式名称。 |
| FR-018、设备锁、唯一判定、状态历史原子 | 检查最终差异未触及核心实现，对合法访问、无授权访问、时刻边界、失败和交错使用原有 PostgreSQL 断言和必要探针。任何新资源请求、hover、载入、刷新脚本不触发业务 GET/POST。对比状态、有效占用、历史，不以“本次不是写按钮”假定所有 GET 都无副作用。 |
| 结果失败与确认 | 验证 201/302、通过/不变、明确失败、未知及失效后拒绝。审批、拒绝、两类取消、状态变更和放弃分别以隔离候选核请求方法/次数。未知没有写入重发路径，服务无自动重试。 |
| 既有浏览器与测试契约 | 保留 172 个原测试 ID。重点复核 `main`、`dt/dd`、`tbody tr`、角色/编号、设备说明 id 和换行计算样式、详情无多余 form、原路由 `href`、无受限记录、CSRF、权限和缓存。结构调整在新旧断言对照中给出等价理由，不仅把旧断言改成泛泛文本。历史脚本和回执只读。 |

追溯线索（详细条款查 [Epics](../../epics.md) 和 [项目追溯矩阵](../../../../docs/project-traceability.md)，这里不重定义 AC）：身份和设备 U01–U07 对应 1.1～1.4；申请 U10/U13 对应 2.1 AC1/3–5/8–10；占用 U11 对应 2.2 AC1/4–8；本人列表、结果和取消 U12–U14 对应 2.3 AC1–3/6–8、2.4 AC1–3/5/6/8；管理员 U15–U19 对应 2.5～2.8；设备状态、历史与人工处置 U06/U08/U09/U15 对应 3.1 AC1–8。定向回归要涵盖 2.3-P04 两角色 201 的编号/设备/完整北京时间、2.2-P4 原生日期控件、2.4-P08 取消及放弃网络方法与次数，作为新的实证，不提前关闭延期。

### 真 Chrome 与隔离库执行方案

1. 先记录候选 diff、环境版本、测试名清单、源输入散列和命令。用锁定 venv 和预建 `127.0.0.1:5433/test_lab_booking`、测试角色，核查当前数据库/用户、无 runtime CONNECT、19 迁移和隔离基线，串行独占，不和旧测试/探针并跑。不得用运行库、重放旧正式冒烟、建/清库、增权或填充正式样本。
2. 完整 Django suite 走 `IsolatedPostgresRunner`，期望 172 个基线方法均保留、零失败，实际新增测试另列。启用既有可选 Chrome 项，旧测试以 `file://` 打开实际响应快照，模板内样式应随响应保留；同一计算样式、连续空格、换行和文本转义另在真实 HTTP 核对。若环境导致旧项目跳过，明确写原因并以实时 Chrome 覆盖同一断言，不能把跳过算过。核对文件差异及 `makemigrations --check --dry-run`，后者仅按隔离验证入口执行，不执行迁移。
3. Chrome 批次单独建隔离 HTTP 验证工具，仿照 [设备状态隔离入口](../../../../equipment/management/commands/verify_equipment_status.py) 的本机 WSGI 方式，在校验隔离模式后用 loopback 和 Chrome 独立临时 profile；不要在正式 `runserver` / WSGI 取消隔离保护。复用仓库已有 Chrome CDP 抓 DOM、网络及截图的方法，不依赖另装公网组件。用可识别的临时学生甲/学生乙/教师/管理员、设备三态、预约五态、长中文和多行原因、生效及终态样本。用可控服务/DB 故障测试获得实际 HTTP 错误响应，并标明故障注入，不能直接静态渲染假错误截图。探针前后核账号、会话、设备、预约、有效占用、历史及权限快照，按夹具所有权清理，不全表清库，不删除原有记录。
4. 以 U/T 清单建立用例清单，每个页面模板至少一次真实可达渲染，两个局部及基模板通过真实宿主页覆盖；基线与新增错误模板分开登记。三角色各自跑登录、身份、导航、目录、详情、原生占用；学生和教师各跑本人提交/结果/取消，管理员跑设备和预约全流程。按 [交互列表](EXPERIENCE.md) 覆盖空、满、非法、缺失、越权、失效、明确回滚和未知；按角色打开独立会话，不公用身份 Cookie。
5. 桌面全模板，1280×800 和 390×844/320×720 代表性复验登录、目录、详情、占用、本人、管理长表、确认、结果和错误；键盘 Tab/Shift+Tab/Enter、原生日期输入、200% 文本/页面缩放、可见焦点、颜色对比、长文本、局部滚动及点击区域。断言 document scrollWidth 不超过 viewport（允许 1px 像素舍入），必要表格可独立滚动。按网络和控制台事件记录预期 4xx/5xx 与意外错误的区别，任何意外 JS 异常、资源错误或外部请求均单列。实际 Chrome 打开 CSS/JS 载体页面并核计算样式、禁用脚本退化；内嵌 CSS 方案不存在独立资源请求，报告如此记录。
6. 自动归档阶段命令、执行时间、stdout/stderr、原生退出码、机器/版本、SHA/diff、DOM/网络/控制台脱敏要点、每行 URL/模板/角色/视口/预期与实际状态、快照及归档散列。截图至少覆盖独立登录、三角色入口、目录/详情、占用三类区间、师生列表/结果、管理员列表及历史、典型确认/冲突/未知和移动端。可截图完整模板覆盖，代表性图片单列索引。不得存真实凭据、Set-Cookie、CSRF 值、令牌、正式用户信息。失败批保留，整改新建批次，不修改基线证据。

### 普通 PowerShell 备用命令

本轮仅探测了解释器，项目 venv 在沙箱内返回 **103**，没有启动 Django 或连接数据库。下方为已填项目 / venv / Chrome 路径的基线或实施后完整回归入口。**仅在设计批准后**于原机普通 PowerShell 执行；项目路径和 Chrome 路径已核对，密码文件使用 README 所列的本机位置，不读取或显示内容。此前未实施的 UI 浏览器归档入口在开发完成时再提供实际路径，不把旧正式脚本当替代。

```powershell
Set-Location -LiteralPath 'F:\softwork\SE-Management\bmad-lab-booking-system'
$uiPython = 'F:\softwork\SE-Management\bmad-lab-booking-system\.venv\Scripts\python.exe'
& $uiPython --version
if ($LASTEXITCODE -ne 0) { throw '项目解释器不可用，未连接数据库。' }
$env:LAB_BOOKING_DB_MODE = 'test'
$env:PGPASSFILE = Join-Path $env:LOCALAPPDATA 'LabBooking\PostgreSQL17\pgpass.conf'
if (-not (Test-Path -LiteralPath $env:PGPASSFILE -PathType Leaf)) { throw '未找到 README 指定的受保护密码文件。' }
$env:LAB_BOOKING_R1_CHROME = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
if (-not $env:LAB_BOOKING_SECRET_KEY) {
    $env:LAB_BOOKING_SECRET_KEY = & $uiPython -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
    if ($LASTEXITCODE -ne 0) { throw '无法生成本进程测试密钥。' }
}
& $uiPython manage.py test --keepdb --parallel 1 -v 2
$uiTestExit = $LASTEXITCODE
if ($uiTestExit -ne 0) { throw "Django 隔离回归退出码 $uiTestExit" }
```

## UI 完成标准

| ID | 必须可核验的完成条件 |
| --- | --- |
| UI-A01 | U01–U19、T01–T25 和所有适用错误表面都有结果、证据和未测原因登记，无缺失页面、结果、确认、历史和空态。未测基线页面不算完成。 |
| UI-A02 | 登录、身份、目录、列表、表单、历史和结果使用同一视觉语言；学生/教师/管理员看到实际角色及相符入口；无虚构数据和不支持的产品能力。 |
| UI-A03 | Chrome 四类宽度代表性通过，正文及标签对比 ≥4.5:1，必要边界/焦点 ≥3:1，约 44px 主要操作目标，键盘完整、适用缩放及中文长内容可读，无全页意外横向溢出。 |
| UI-A04 | 路由、HTTP 状态/重定向/Allow、Cookie/CSRF、表单载荷、许可/拒绝、同形隐藏规则和缓存行为等价，管理员与师生回链保留。没有后台请求、自动提交、自动重试。 |
| UI-A05 | 172 个原测试均保留且零失败，有单独列明的跳过及等价实证处理；只出现展示层的预期差异。正式库无操作，隔离夹具清理，状态/历史和 FR-018 的断言不削弱。 |
| UI-A06 | 浏览器版号、角色、路由/模板、视口、实际结果、截屏、HTTP/控制台与配置差异有真实可审阅归档。无浏览器截图替代事务或 NFR 证据的说法。 |
| UI-A07 | 负责人确认后，实施会话完成真实开发自测，再交新会话按冻结 SHA/diff 独立代码评审。差异处置及完成由负责人据实决定，在根决策日志按“触发、AI 建议、实际人类决定与理由、落地、事后验证”分阶段登记，不先代记同意。 |

## 课程后续，不随 UI 自动关闭

保留 13 Story/3 Epic 和 Sprint 8/5，不新开 Story 或重写历史验收。这是已有功能之后的展示改进，先设计确认，随后按安装版 BMAD 帮助落实实施，再交另一会话独立评审，最后人工验收。不会把实验 B 的历史变更注入流程伪装成本轮。PPT 第 20–39 页按已有摘录及 [最终验收准备核对](../../../../docs/final-acceptance-prep.md#课程第-2039-页适用性核对) 承接，仓库未找到 PPT 原件，不能声称已逐页直接核对。后续拿到原件须逐项核实，其中 20、22、28、30 原页尤其缺来源。

- UI 后另做全项目最终集成、NFR-001 最终 SHA/环境/依赖/入口差异及原证有效性核验，实质差异再做等口径补测；NFR-002 独立补教师持有效 CSRF 直达拒绝的拒绝、无泄露、无业务/占用/历史变化三重断言，合法对照分列，全项目按矩阵去重，不加总 Story 分母。
- 本地配置、启动和三角色操作统一按 [README](../../../../README.md#windows-本地运行)。只用本机独立凭据与合成数据，不复制正式数据、账号或 venv，不重放已完成的正式授权。
- Sprint 2 整体验收、三位成员实际团队回顾、根目录 [retrospective.md](../../../../retrospective.md) 继续跟踪。基于 [实验 A 封账原件](../../../../docs/team/experiment-a-implementation-evidence.md) 写五指标对照、三问、12 个 Story 外推和局限，不改 **2026-11-29 23:59:59 北京时间**观察截止、数据、首评或封账结果。
- 核实 [FR → ADR → Story/AC → Test](../../../../docs/project-traceability.md)、ADR、project-context、真实 [decision-log](../../../../decision-log.md)、README、实际分工与 AI 使用声明；完成约 10 分钟脱敏录屏，核对 PPT 原件，无新增教师阶段门禁或实验 B。按通知最终 **2026-12-02** 仅交一个 GitHub 链接，具体时刻及入口待老师确认。提交及推送只按之后的明确授权执行。

## 负责人确认

负责人在本会话明确批准三份设计及实施文档。目录本地检索、师生不新增完整审计、批准/拒绝保持 POST-only、共享样式随模板交付及有限错误呈现触点均按批准边界执行。浏览器、隔离运行证据及 PPT 原件核对仍按真实结果登记。
