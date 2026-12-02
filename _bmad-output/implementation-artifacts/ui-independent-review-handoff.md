# 全系统 UI · 原机验真、视觉检查和独立评审交接

**2026-12-01，负责人查看最终候选截图后明确通过本轮 UI 最终人工验收。** 据负责人本次确认，首轮「需整改」中的三项阻塞均已由独立复核关闭，两项 P3 非阻塞延期保留。仅验收 UI，不代表 Sprint 2 或全项目最终验收。 [人工决定 D-069](../../decision-log.md#d-069-2026-12-01-负责人最终验收全系统-ui-优化)

[D-068 与原始决定](../../decision-log.md#d-068-2026-11-30-负责人批准全系统-ui-设计与隔离实施) · [实施差异、首批失败及整改](ui-implementation-handoff.md) · [实际截图索引（12＋5＋16＋39）](ui-screenshot-index.html) · [全量批次散列](./ui-run-20261201-001936-406-bd8b8648edfa4af39c251da65d676733/archive.sha256) · [Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/49f0b94b236a70073e20e5fe10f883ed6e11f62c)

批准范围见 [EXPERIENCE.md](../planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/EXPERIENCE.md)、[DESIGN.md](../planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/DESIGN.md) 与 [IMPLEMENTATION.md](../planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/IMPLEMENTATION.md)。首批失败可查 [脱敏副本校验清单](ui-first-failure-redacted/archive.sha256)，原证和原清单只留本地。

## 独立评审三项整改与定向复验

本次是既有 UI 评审整改，延续 D-068 和批准方案的定向实施／复验路径。仓库基线没有要求为这三个阻塞项重新初始化完整开发工作流。先前尝试加载 bmad-build 失败，负责人在普通 PowerShell 也证实旧 manifest 无读取权，本轮没有再次运行该命令，也不记录 bmad-build 成功。没有操作旧缓存或权限。

| 阻塞项 | 当前状态与补证 |
| --- | --- |
| UI-A03 | 只给两个详情链接加现有 `button secondary` 类。Chrome 159 原生 Page zoom 从 100% 升到 200%，同一外框 1024×768，CSS 视口从 1008×673 变为 504×336，DPR 从 1 变为 2，VisualViewport 比例仍为 1；管理员未用视口仿真。设备详情、管理员预约详情和列表均从页面入口以真实键事件走查。两处详情链接从首个 Tab 的跳转链接起到目标，含 Shift+Tab 回退和 Tab 复达在内分别为 15 和 12 步。轮廓均为 3 CSS px 实线，目标实测 120.40625×44、91.60156×44 CSS px，中心命中，Enter 各打开原 GET 确认页（200），不提交、不改变状态。列表用 12 步走到有焦点轮廓的滚动区，方向键令表内横向偏移由 0 到 8.5 CSS px，页面维持 0，随后 Tab 和 Enter 打开预约详情。三个目标页面文档宽和客户区同为 496 CSS px。打开原图确认焦点与中文标签可辨；取消链接在浏览器自动滚动到的视口下缘，按钮文字及左、上、右侧轮廓仍可见。 [原始键序、命中及滚动回执](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/chrome.jsonl) · [原图](ui-screenshot-index.html#review-fixes) |
| UI-A01/UI-A06 | 教师真实会话从设备详情点击申请，提交原生表单并收到唯一业务 POST 201（`/equipment/2206/reserve/`），再由结果页链接到本人预约 GET 200。预约 **5101**，设备 **UI-a58f963b-camera · 相机与图像采集设备**，**2026-12-02 14:00 至 2026-12-02 15:00（北京时间，UTC+08:00）**，**待审核**。已打开两张结果原图，和 DOM、HTTP 及已持久化记录一致。 [201 结果原图](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/teacher-teacher-created-1280x800.png) · [本人结果](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/teacher-teacher-own-result-1280x800.png) · [Chrome 回执](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/chrome.jsonl) |
| 首批失败归档 | [脱敏副本](ui-first-failure-redacted/README.md)及[独立 SHA-256 清单](ui-first-failure-redacted/archive.sha256)已核对，21 个成员（20 个派生证据和 1 份说明）。仅替换两处隔离测试 CSRF 值并重算副本 stderr 元数据，保留退出 1、两个失败测试 ID、170/172 通过、2 失败方法、0 错误、0 跳过与 3 个失败断言。已扫描副本和三个公开入口，未发现原值或指向原件的链接。原档及原散列保留本地，已按精确目录从 Git 候选排除。副本清单 SHA-256 为 `B6FF7BD0A82D56AB03B5FF806667523F21C44EAFE8A1C390F54E3E1C8BE8BF94`。 |

两项 P3 建议按负责人决定保留为非阻塞延期，本轮不改 `reservations/views.py`。必须另外排除既有已跟踪文件 `_bmad-output/implementation-artifacts/story-1-4-runtime-run-20261126-112028-249/server-stderr.txt` 的工作树差异，不覆盖、不暂存到 UI 提交。该文件是已跟踪项，不能靠 .gitignore 排除现有差异。

**本次实际执行**。14:54 批次外层退出 **0**，终态 `UI_REVIEW_FIXES_BATCH_OK`。预检、恢复基线、Django、Chrome 四个阶段的原生退出均为 0，原始重定向日志长度和 SHA-256 均与回执匹配。Django **3/3**，无失败、错误或跳过。真实 Chrome **17 个用例、21 个用例 HTTP 回执、12 张原图**，无异常浏览器事件或用例错误。依据历史批次复用范围不重跑 172 项。 [终态](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/outcome.txt) · [Django 计数](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/regression-counts.json) · [Chrome 退出回执](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/chrome.receipt.json) · [复用回执](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/review-reuse.json)

**隔离与候选绑定**。真实连接为 `127.0.0.1:5433/test_lab_booking`，角色 `lab_booking_test`。完整前后快照相等，五张业务/会话投影均回到 0 行，12 张表、19 条迁移及权限投影未变，`cleanup=true`，回环服务停止且锁已释放。归档 36 个成员逐项重算并与 Chrome 的截图集合一致，归档清单 SHA-256 `D58779EDB72D66678422EBDC31B28266AC11421B4EE4228E416B6108969DC343`。115 项候选源码当前与前后清单逐项一致，源清单 SHA-256 `0A0C8FE3D3721091F6469E79171CC528C1FA3272B9B03689C1A3C155F5DB65B5`。相对 11:14 候选 111 项不变，其余为两个展示模板和两个定向工具，不含业务源码。 [归档清单](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/archive.sha256) · [源码清单](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/source-after.sha256) · [锁回执](ui-review-fixes-20261201-145421-839-9b0d0db5dd0a41129915833cd57a626f/lock.json)

下方保留实际运行命令供追溯。其复用守卫固定原实施 HEAD 和候选源清单，不在本次 UI 提交后的新 HEAD 绕开；归档已满足本轮验收，不要求重跑。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-ui-isolated.ps1' -ReviewFixes
$LASTEXITCODE
```

## 原机回执

| 证据 | 实际核对结果 |
| --- | --- |
| Django | 原生退出 0，发现并运行 172 个方法。**172 通过、0 失败、0 错误、0 跳过**，用时 29.368 秒。此前申请两角色的测试方法及占用查询测试方法均为 `ok`。原可选 Chrome 多行设备说明检查实际执行且 `ok`。 [计数](./ui-run-20261201-001936-406-bd8b8648edfa4af39c251da65d676733/regression-counts.json) |
| Chrome | 学生、教师、管理员分别在 Chrome 159.0.8154.34 上实际登录及走查。73 个有视口断言的用例，81 个 HTTP 响应回执和 39 张 PNG。另有目录键盘与无请求筛选对照。1440×900 22 项、1280×800 40 项、390×844 8 项、320×720 3 项。没有意外浏览器错误或页面级横向溢出，手机管理员表及个人预约表是局部横滑。按预期注入 500/503 的分支不冒充生产故障证据。 [Chrome 原始回执](./ui-run-20261201-001936-406-bd8b8648edfa4af39c251da65d676733/chrome.jsonl) |
| 覆盖 | Chrome 服务端记录实际命中 **19 条业务路由、25 个基线模板、36 个当前模板**，漏项为空。**48 个渲染分支是此前通过 Django 模板引擎验证的离线证据**，不将其加进 Chrome 用例，也不将模板全覆盖写成所有业务组合已实测。 |
| 运行与归档 | 预检、系统检查、迁移漂移、Django 回归、Chrome 五个原生阶段均退出 0，终态为 `UI_ISOLATED_BATCH_OK`。65 个归档成员已复算，115 个输入项前后散列一致。截图名集合与浏览器清单完全匹配。回环服务启动和退出为同一实际 PID 28100。 |
| 隔离与清理 | 前后快照完全一致，`cleanup=true`。真实连接 `127.0.0.1:5433/test_lab_booking`、`lab_booking_test`、PostgreSQL 17.12、Read Committed，无正式库 CONNECT。12 张表、19 条迁移，五张业务/会话投影清空并恢复至原有散列，schema、关系及列 ACL 投影完全一致。 |

核对 Git 差异及测试证据，模型与迁移、数据库守卫和依赖锁、授权策略和表单类、URLconf、核心预订/设备服务和事务边界均未改变。浏览器实证覆盖登录、CSRF 拦截、越权、冲突、批准/拒绝/取消、未知结果、设备状态及历史。上述证据不替代项目级两项 NFR，尤其教师持有效 CSRF 直达拒绝的补证保持开放。13 条已验收 Story、3 个 Epic、Sprint 8/5 及实验 A 五项封账数据未改动。

## 肉眼检查和小范围修正

- 1440×900 的品牌区与登录框分层清楚，登录控件、标题及表单说明在同一视觉轴。原图的密码标签残留英文，现已在模板统一为“密码”，以原账号与密码字段渲染，不更改认证、字段属性、错误或 next 语义。
- 三角色在两种桌面尺寸下的标题、横栏和身份提示统一。目录的筛选、设备档案、操作区与占用时段易区分。占用原图查询按钮偏低，设备档案的日期框和按钮贴边，现已仅调整控件外层间距和对齐。
- 1280×800 管理表的两组状态及动作可区分，原图日期和窄列标题有生硬换行。保留所有列及原值，对管理表的短标题、日期及时间设为连续排版。390×844 原图没有整页溢出，但右侧列需横滑，现补充“左右滑动查看全部列”并关联到表格滚动区。
- 桌面申请、冲突、成功、教师取消、状态历史、CSRF 错误及提交待核查使用一致的间距、标题和语义提示。窄屏申请与状态变更能正常堆叠，技术标识换行可读。纵向滚动属预期，不等同文字被裁掉。没有发现需要改业务来解决的视觉问题。

原机批次绑定的是微调前的 UI。相对其散列，功能展示输入只变动五个文件：`accounts/templates/accounts/login.html`、`accounts/templates/ui/_styles.html`、`equipment/templates/equipment/detail.html`、`reservations/templates/reservations/admin_list.html` 和 `reservations/templates/reservations/list.html`。另外两个变更为 `run-ui-isolated.ps1` 与 `verify_ui.py`，仅属于隔离预览/验证取证。36 个模板离线编译通过，新旧真实 Django 登录字段属性、CSRF、next 及错误输出保持等价。PowerShell 和 Python 语法核对并非浏览器实测。

## 09:07 微调定向复验

普通 PowerShell 运行下列命令。如果隔离预览仍开着，先返回启动预览的窗口按 **Enter** 正常退出，等待清理。不要并行运行，也不要为解锁而绕过身份或基线保护。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-ui-isolated.ps1' -Polish
```

- 复用原批次 172/172、73 个 Chrome 用例和 81 个 HTTP 响应作为原功能基线。入口核对原 65 个归档文件与 115 个源输入，只接受上述五个模板/样式及两个测试工具的差异。超出该范围时停止复用。原回执原封不动。
- 七个现有 Django 方法实际 **7/7 通过、0 失败、0 错误、0 跳过**，覆盖登录、错误、CSRF、原生日期入口、占用语义与两类预约表。Chrome 共 **25 个用例、31 个 HTTP 响应、16 张真实 PNG**，含三类角色和三个代表视口。四个原生阶段均退出 0，终态 `UI_POLISH_BATCH_OK`，隔离库前后快照相等、`cleanup=true`。[Django 计数](ui-polish-20261201-090753-142-52edbd080808424e8f85d6ccca5f9fef/regression-counts.json) · [Chrome 回执](ui-polish-20261201-090753-142-52edbd080808424e8f85d6ccca5f9fef/chrome.jsonl) · [终态](ui-polish-20261201-090753-142-52edbd080808424e8f85d6ccca5f9fef/outcome.txt)
- 已复算 40 个归档成员。当时 115 个源输入前后匹配，源清单 SHA-256 为 `66D5C494430CF68DEEE4F3FBD80FD7C33BD34C8F1D7BB13CD1F5664717176880`。[源码输入](ui-polish-20261201-090753-142-52edbd080808424e8f85d6ccca5f9fef/source-after.sha256) · [归档散列](ui-polish-20261201-090753-142-52edbd080808424e8f85d6ccca5f9fef/archive.sha256)
- 已打开该批 16 张原图。密码标签及登录错误使用中文，日期控件和查询按钮对齐，桌面时段读序及两类状态清楚。窄屏个人表保留横滑提示。390×844 的手机管理员表虽仅表内横滑，但账号和设备号仍拆成过多短行。这处已获负责人单独批准并在下一批修正，该旧图保留作对照。[09:07 原图索引](ui-screenshot-index.html#polish-history)

## 11:14 手机管理表定向复验（首轮独立评审前）

- 展示层只改 `accounts/templates/ui/_styles.html` 的 640 px 及以下管理表规则，为申请人、设备列增加 `10rem`、`14rem` 最小宽度。仍允许自然换行，只在表格内部滚动。没有改模板字段、页面结构、提交语义或业务源码。另两处差异是既有 `run-ui-isolated.ps1` 和 `verify_ui.py` 的定向复验入口。与 09:07 归档相比 112/115 项输入相同，除此三处无新增差异。[复用边界](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/mobile-table-reuse.json)
- 普通 PowerShell 执行 `-MobileTable` 返回 0，批次终态 `UI_MOBILE_TABLE_BATCH_OK`。预检、恢复基线、Django 回归、Chrome 四个原生阶段退出 0，stdout/stderr 长度及散列与各自回执一致。只跑既有的管理员列表五状态、双状态列和持久化原因测试，**1/1 通过、0 失败、0 错误、0 跳过**。真实 Chrome **8 个用例、10 个 HTTP 响应、5 张原图**，没有意外请求或浏览器问题。最新批只覆盖管理表及必要的认证入口，并非又一次全系统回归。[批次终态](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/outcome.txt) · [Django 计数](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/regression-counts.json) · [Chrome 原始回执](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/chrome.jsonl)
- 390×844 原图中，师生夹具账号在两行内读完整，“左右滑动查看全部列”提示可见。向右横滑后，完整设备编号和中文名称同时清晰可读。表格容器可视宽 309 px、内容宽 1190 px，页面可视宽与文档宽都为 375 px（扣除浏览器纵向滚动条），所以仅表格内部横滑。1280×800、1440×900 的桌面列最小宽度均仍为 `0px`，全表无横向溢出。也打开了 1280×800 的设备筛选结果，过滤提示、日期、时段、两组状态及操作均保留。桌面原因表头正常换行，未见关键数据截断。个人表沿用此前实图；其样式不匹配本次选择器。[五张最终原图](ui-screenshot-index.html#final-table)
- 隔离库为 `127.0.0.1:5433/test_lab_booking`，角色 `lab_booking_test`。恢复基线检查未见其他客户端，浏览器前后快照完整相同，`cleanup=true`，账号、会话、设备、预约、历史五张投影各为 0 行，12 张表、19 条迁移及 ACL 投影无变化。回环服务已正常停止，独占锁回执为 `released`、`abandoned=false`。[恢复基线](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/recovery-baseline.stdout.txt) · [锁回执](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/lock.json)
- **本历史批次绑定**。核对了 30 个归档成员，PNG 文件集合与 Chrome 回执完全对应。当时的工作树 115 个源输入逐项匹配，运行前后源清单逐字节相同，其 SHA-256 为 `49AF4DC7882EDA4D3726932891ECD943B2FD5BE9D26A2A6ACD206E06F0CA7D7B`；归档清单 SHA-256 为 `124009C55A8441855BF976DEA33B8DD0C223643F2E8D907E95681A6E7D9DBD65`。[运行前源码清单](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/source-before.sha256) · [运行后源码清单](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/source-after.sha256) · [证据归档清单](ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41/archive.sha256)

### 2026-12-01 预览占用锁的定向恢复

[08:34 失败回执](ui-polish-20261201-083408-467-a6e0f4c859094005a170edb264177608/failure.txt) 出现在数据库预检前。旧第 149 行只在 `WaitOne(0)` 未取得命名 mutex 时抛出该消息。没有锁文件可删，`Local\LabBookingUiIsolated5433` 是 Windows 会话内的内核 mutex。被遗弃不是该次结果，旧代码已单独处理 `AbandonedMutexException`。

现场只读探测同一 Windows 会话实际返回 held。Windows 进程快照确认进程链 `11116 PowerShell → 41472 PowerShell → 36188 项目 venv 启动器 → 38128 Python 3.13`。原 [00:48 预览日志](ui-preview-20261201-004805-875-727e5eae484341dc8d05ecf9f68fc174/chrome.jsonl) 的监听 PID 与系统中 `127.0.0.1:50194` 的实际监听者同为 38128。该节点未见 Chrome 子进程，现有 Chrome 不应被关闭。Restart Manager 是文件资源诊断，不能直接定位此命名 mutex；尝试查询预览日志时系统返回不能写入指定设备。本次结论由进程链、端口、启动回执和实际 mutex 探测相互印证。

当时 00:48 这批只有启动和清理前快照，未用 00:43 的清理回执替代。两次定向失败没有进入数据库或 Chrome。此后负责人已在原终端正常退出，00:48 原档现已核对到 `UI_PREVIEW_CLEANUP_OK`、对应的 `loopback-stopped` 和 `cleanup=true`，隔离库前后快照一致。09:07 与 11:14 成功批次均独立通过锁和恢复基线检查。[预览终态](ui-preview-20261201-004805-875-727e5eae484341dc8d05ecf9f68fc174/outcome.txt)

若再遇预览持锁，在启动预览的原终端按 Enter，待 `UI_PREVIEW_CLEANUP_OK` 后再启动验证。若原终端已结束却缺清理回执，既有定向入口先真实取得 mutex，再只读核对实际库、客户端、迁移和五张表的空基线。不满足就中止，不清库、不杀进程、不绕锁。批次中的 `lock.json` 记录获取与正常释放。

## 负责人本机互动预览

在普通 Windows PowerShell 运行。复用已验证的预检和同一个隔离库，**不要与其它隔离测试同时执行**。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-ui-isolated.ps1' -Preview
```

1. 预检先绑定实际测试库和无正式库连接权的角色，并要求独占空基线。终端会显示本次的 `127.0.0.1` 随机端口登录 URL、三类临时账号、随机密码和占用查询示例日期。建议用 Chrome 无痕窗口，终端会话凭据不归档，请勿分享。
2. 通过真实登录页切换三个角色，查看设备、日期占用、预约表、历史及确认页。用于浏览和读取表单，预览入口只放行登录、退出及 GET/HEAD，不提交业务变更。它使用独立的预览 Cookie 名称，对正式运行不做配置变更。
3. 返回同一 PowerShell 按 **Enter** 正常退出，再关闭浏览器。正常退出时须看到 `UI_PREVIEW_CLEANUP_OK`。这次持锁的原预览已核对到清理回执。预览不代替定向截图或提交路径的已归档实跑。

## 已完成的独立复核范围

下面保留送交独立复核的检查口径。最终状态以负责人本次回执为依据，不把此指令或 14:54 开发批次冒充另一次独立运行。未另获独立会话原文或链接；不补造。

> 请独立复评首轮「需整改」指出的三个阻塞项。先读 `AGENTS.md`、`docs/course-requirements.md`、D-068、本交接和批准的 IMPLEMENTATION.md。以 11:14 候选与 14:54 的前后源码清单核对整改范围；确认两处 44 CSS px 点击目标、三个管理员页面的 Chrome 原生 Page zoom 200%、从入口开始的 Tab/Shift+Tab/Enter 键序及局部表格滚动，实际打开相应原图。核对教师从设备详情进入申请取得 POST 201 和本人结果 GET 200，核对记录 5101、设备、完整北京时间和待审核状态。重新校验四阶段退出码、三项 Django、归档散列、隔离库快照、锁及夹具清理。核查脱敏副本的失败 ID、退出码、计数和独立清单，确认提交候选及公开索引不包含原 CSRF 值，也不链接或纳入原档；Story 1.4 的历史 stderr 差异单列排除。两个 P3 不扩范围。既有 172/172、73/81、7/7、25/31 和 11:14 批次按各自源码与范围复用，不重跑全量。不改记录或代码，不访问正式库，不提交、不推送，按项给出复评建议，不代替负责人验收。

课程仍以 2026-12-02 截止。PPT 第20～39页原件未获，延续仓库课程基线中可核对条款及原件待办。项目集成与 NFR 技术结论见 [最终验收草稿](../../docs/final-acceptance-draft-69321fd.md)。演示按 [README 的配置、启动与使用路线](../../README.md#windows-本地运行)。团队回顾、实验 A 分析、发布追溯与演示录屏按 [最终验收清单](../../docs/final-acceptance-prep.md) 跟踪。
