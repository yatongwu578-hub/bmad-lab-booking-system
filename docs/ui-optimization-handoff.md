# 全系统 UI 优化交接

Story 3.1 验收后开始的独立工作。本次仅盘点当前代码，不修改模板、CSS 或业务规则。目标是让整套系统看起来像同一个现代高校实验室预约平台，覆盖师生与管理员从登录到查询、处理、结果和返回的完整流程。不增加 Story，不重排 Sprint 8/5。[正式需求](../_bmad-output/planning-artifacts/PRD.md) · [项目收尾](final-acceptance-prep.md)

## 实际页面与交互入口

19 条已声明 URL，22 个页面模板，另有 1 个共用基模板与 2 个局部。无首页 `/` 路由、Django Admin、注册、自助改密或额外前端路由。GET/POST 共用路由但结果模板不同的，必须分别设计。模板路径的前缀为各应用的 `templates/<应用>/`。[根路由](../lab_booking/urls.py) · [设备路由](../equipment/urls.py) · [预约路由](../reservations/urls.py)

| 实际路径 | 模板 | 入口与必须覆盖的界面状态 |
| --- | --- | --- |
| `/login/` | `accounts/login.html` | 三种预置角色统一登录，账号和密码、字段及整体错误、同源 `next` 回跳。 |
| `/identity/` | `accounts/identity.html` | 当前身份和角色、设备目录、按角色显示我的预约或管理预约及新增设备、退出。 |
| `POST /logout/` | 无独立模板 | 身份页退出按钮，CSRF，退出回登录。 |
| `/equipment/` | `equipment/catalog.html` | 编号、名称、类别、位置、状态；空目录；进入详情、管理员新增、返回身份。 |
| `/equipment/new/` | `equipment/create_form.html`、`equipment/create_result.html` | 四项基础字段，初始可用且不可设置状态；重复/格式错误、成功、明确失败、结果待核查。 |
| `/equipment/{id}/` | `equipment/detail.html`、`equipment/not_found.html` | 全字段、设备说明的原有换行、可用/维修/停用、缺失。师生按条件提交申请、按日期查占用；管理员可编辑、确认状态、查历史、按设备筛预约。 |
| `/equipment/{id}/edit/` | `equipment/edit_form.html`、`equipment/edit_result.html`、`equipment/not_found.html` | 编号及状态保持只读，编辑基础字段、失败和未知、成功回详情。 |
| `/equipment/{id}/status/` | `equipment/status_form.html`、`equipment/status_result.html`、`equipment/not_found.html` | 当前/目标状态、影响提示、显式确认或放弃；已变更、未变化、回滚、提交未知及返回详情/历史。 |
| `/equipment/{id}/history/` | `equipment/history.html`、`equipment/not_found.html` | 历史空态、已有记录、主体、状态前后和两种北京时间、回详情；读取失败不泄露。 |
| `/equipment/{id}/reserve/` | `reservations/form.html`、`reservations/result.html` | 本人提交、开始结束北京时间、确认结果、非法时间/冲突/设备不可用/失败/未知、返回或查看本人结果。 |
| `/equipment/{id}/occupancy/` | `reservations/occupancy.html` | 日期 GET 查询、占用表与空态、无效日期、设备缺失、读失败、设备详情/目录返回；不展示预约人。 |
| `/reservations/` | `reservations/list.html` | 本人全状态、空列表/读取失败、详情和允许的取消、返回身份。 |
| `/reservations/{id}/result/` | `reservations/result.html` | 本人结果及处理原因、身份隔离、不存在与读失败、可取消分支及回列表；与申请成功页共享模板。 |
| `/reservations/{id}/cancel/` | `reservations/cancel.html` | 本人确认、取消或放弃、成功/业务拒绝/缺失/回滚/提交未知，返回详情或本人列表。 |
| `/reservations/manage/` | `reservations/admin_list.html` | 全量历史与按 `equipment` 筛选、清除筛选、受影响预约、空态、非法筛选等错误、行详情与允许的取消。 |
| `/reservations/manage/{id}/` | `reservations/admin_detail.html`、`reservations/_reject_form.html` | 摘要、两类状态、原因与真实操作历史，批准/拒绝/取消入口按资格显示，保留当前设备筛选的返回地址。 |
| `POST /reservations/manage/{id}/approve/` | `reservations/admin_approval_result.html` | 从详情提交，显示批准结果、业务拒绝、失败/未知、回详情/列表；不增加可改变语义的 GET 操作。 |
| `/reservations/manage/{id}/reject/` | `reservations/admin_reject.html`、`reservations/_reject_form.html` | 详情内联拒绝，失败视图保留原因/字段错误与筛选上下文，成功返回详情，未知不鼓励重提。 |
| `/reservations/manage/{id}/cancel/` | `reservations/admin_cancel.html` | 列表或详情进入，原因及取消确认、放弃、成功、业务拒绝、回滚/未知，回原详情或带筛选列表。 |

补齐没有单独项目模板的错误表面，包括现有纯文本 400/403/503、Django 默认 CSRF 403、无路由 404、方法 405、默认 500，以及登录过期跳转。统一视觉与文案时保留原 HTTP 状态、原有非泄露边界和外观与结果语义的区分。不要把拒绝页伪装成 200 成功或泄露对象存在性。

## 模板、资源与设计方向

- `equipment/catalog_base.html` 提供设备目录系的标题、`main` 和返回身份。`equipment/_create_link.html` 由目录与身份页复用。`reservations/_reject_form.html` 由管理员详情和拒绝结果复用。其余应用大多各自输出 HTML 壳。下一步先统一基布局、角色导航、页头层级与组件，再覆盖表格、表单、结果及错误状态，不只改登录或设备目录。
- 现有项目没有应用自有 CSS、JS、字体、图标或图片，也未启用 `django.contrib.staticfiles`、`STATIC_URL` 或 `STATIC_ROOT`。仅设备详情 `#equipment-description` 有 `white-space: pre-wrap`，管理员列表 `.reservation-actions` 有 `white-space: nowrap`。原始 Chrome `.mjs` 是测试工具，不是前端资源。下一会话选定本地静态策略，验证 `DEBUG=False` 下的启动与静态文件返回，以 [README](../README.md#windows-本地运行) 为统一配置和启动入口。不要依赖公网 CDN 才能演示。
- 建议用浅色中性色、深蓝或蓝绿色主色和节制的状态色，使用可商用且本地可用的字型和图标。建立语义色、字号、间距、边框、焦点及组件样式。设备状态与预约状态分别命名，不只靠颜色。桌面优先清晰表格和扫读，移动优先可操作的筛选、表格横向可访问及长字段断行。登录、空态、错误和结果页也使用同一语言。先定设计，再实施。
- 核心交互契约不变。原生表单与 `csrfmiddlewaretoken`、现有字段名和 `GET/POST`、安全 `next`、`equipment` 筛选、`date`、`status`、`start_at` / `end_at`、`reason`、回链及权限门槛都须保留。放弃不发写请求，提交未知不可自动重试。不要用预取、后台自动请求或 UI 轮询打开可能触发 FR-018 的预约入口。

## 现有测试依赖与交付核对

| 现有依赖 | 改版时核对 |
| --- | --- |
| `accounts/tests.py`、`lab_booking/tests.py` | 登录错误、三角色、`next`、退出 POST 及 CSRF、业务身份文案和链接无回归。 |
| `equipment/tests.py`、`test_create_navigation.py`、`test_edit.py`、`test_equipment_status.py` | 目录及详情字段/角色链接、旧编辑限制、状态确认和无副作用返回、未知结果无可重提表单、只读历史。既有可选 Chrome 核对 `#equipment-description` 真实 `pre-wrap` 和换行，移出内联 CSS 也须有相同计算样式。 |
| `reservations/tests.py`、`test_occupancy.py`、`test_own_reservations.py`、`test_own_cancellation.py` | 申请、占用及时间规则、自己的状态/原因、只读/写入口、相应空错状态、302/4xx/503 与模板渲染仍符合实际业务。 |
| `reservations/test_admin_reservations.py`、`test_admin_approval.py`、`test_admin_rejection.py`、`test_admin_cancellation.py` | 管理列表、筛选与回链、真实历史、两类状态、操作资格、POST 和原因、已提交/不可用/回滚/未知、权限负例。 |
| [Story 2.5 W01 的浏览器适配层](../_bmad-output/implementation-artifacts/story-2-5-review-support/capture-story-2-5-browser.mjs)及[Story 3.1 驱动](../_bmad-output/implementation-artifacts/story-3-1-formal-browser-drive.mjs) | 现有选择器依赖 `main`、`dt/dd`、`tbody tr`、设备编号/业务角色标签、无表单的只读页、有关动作的准确 `href` 等。若视觉重构必须改变结构，显式同步活跃断言，不改历史原件，不削弱任一语义断言。旧正式脚本只作契约参考，项目验证用隔离环境。 |

下一会话交付标准是先覆盖上表全量，浏览器核对桌面和窄屏、键盘焦点、错误与未知结果、表格长内容、三角色完整路径，再跑最终集成。现有 171/0/1、45/45、50/50 是本 Story 封存基线，不是 UI 后新结果。本轮不实施这些变更、不跑新测试。仍保留 NFR-002 教师持有效 CSRF 直达拒绝补证及 NFR-001 最终版本核验。环境配置、启动与使用以 [README](../README.md#windows-本地运行) 为准。实验 A 交付分析、真实 Sprint 2 回顾、根 `retrospective.md`、最终 AI 使用声明与约 10 分钟录屏按[交付清单](final-acceptance-prep.md)续办。截止 2026-12-02。
