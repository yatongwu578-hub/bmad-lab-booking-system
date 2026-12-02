# 全系统 UI · 实施候选与独立评审交接

**状态：2026-12-01 已通过负责人 UI 最终人工验收。** 首轮独立评审的三个阻塞项经整改和独立复核关闭，两项 P3 保留。下文首批失败和后续全量步骤按历史记录保留，最终候选定向结果单独登记。 [最终验收与源码绑定](ui-independent-review-handoff.md) · [截图索引](ui-screenshot-index.html)

[负责人批准 D-068](../../decision-log.md#d-068-2026-11-30-负责人批准全系统-ui-设计与隔离实施) · [页面覆盖矩阵 U01–U19／T01–T25](../planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/EXPERIENCE.md) · [视觉规范](../planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/DESIGN.md) · [验收方案](../planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/IMPLEMENTATION.md) · [Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/49f0b94b236a70073e20e5fe10f883ed6e11f62c)

## 已实施差异

| 范围 | 文件与落实 |
| --- | --- |
| 账号（T01–T02） | `accounts/templates/accounts/` 的登录与身份均重构。登录是独立品牌和表单区，保留原登录、表单错误及 next。身份页提供不同角色的合法业务入口与原 CSRF 退出。 |
| 设备（T03–T12、T23–T24） | `equipment/templates/equipment/` 的 12 个基线模板全部更新。目录页内搜索/状态筛选、设备档案和占用入口、状态确认/未知/历史、设备新建/编辑/缺失等均使用公共布局。CSS 保留说明原换行，原链接资格不变。 |
| 预约（T13–T22、T25） | `reservations/templates/reservations/` 的 11 个基线模板全部更新。占用仍由服务端三类区间驱动，师生和管理员列表分别展示预约状态和设备当前状态。两类取消、批准与拒绝使用原 URL，人工处置和原设备筛选回链保持。 |
| 视觉和错误共用模板 | `accounts/templates/ui/` 新增样式、外壳、目录局部筛选、状态标签及共用反馈，`accounts/templates/` 新增 400/403/CSRF 403/404/500。数据与状态提示不依赖色彩单独表达，不联网加载资源。 |
| 展示边缘源码 | `lab_booking/settings.py` 增加 request 模板上下文及 405 展示适配，`lab_booking/error_pages.py` 重用原错误响应保留服务端状态和头部。两份 `equipment/views.py`、`reservations/views.py` 只调整明确错误出口及模板显示所需的原对象参数/未知标识。 |
| 测试与证据 | `equipment/tests.py`、`reservations/test_own_reservations.py` 仅调整表格/详情中状态标签容器的精确结构断言。原角色、权限、字段、SQL、边界及事务断言不变。新 [Chrome 走查](../../reservations/management/commands/verify_ui.py) 复用 `_chrome_probe.py`，后者仅添加可选事件观察回调。[批次入口](run-ui-isolated.ps1) 复用已验收前置探针、日志分流及回执逻辑。 |

独立登录由本地简洁线描图标、深蓝标识区和清晰的键盘可用表单组成，不使用虚构学校或统计。登录后使用同一横栏、品牌、中性工作区、标题层级、适度圆角和行距。桌面采用对象信息与操作区域并排，窄屏顺序堆叠，高密表格在具名容器中独立滚动。审批和拒绝保持 POST-only，确认与放弃手动进行，结果待核查不自动重发。

## 真实验证状态

| 检查 | 本次实际证据 |
| --- | --- |
| 离线核对 | 实际调用原 venv 目录中的 Django 5.2.19 模板引擎模块，在可用的本地独立 Python 下编译 **36/36 个模板**，根据纯内存占位上下文渲染 **48 个模板分支**，核对 **19 个路由声明**。核对 172 个测试的文件/类/方法身份与基线精确相同。另完成变更 Python AST、目录 JavaScript 语法和 PowerShell AST 检查。此处没有业务 HTTP、数据库或截图。 |
| 业务范围保护 | 静态 Git 差异核对：URLconf、业务表单、角色策略、设备/预约核心服务、事务边界、数据库设置和守卫、模型迁移、锁定依赖、Sprint 账本未改动。保留 13 Story / 3 Epic 与 Sprint 8/5。 |
| 实际 Django 和 Chrome | 首批真实失败见下节，该批旧可选 Chrome 通过，但三角色阶段未启动。00:19 整改后历史全量为 172/172；14:54 最终候选定向为 3/3，并补得管理员原生 200% 键盘走查及教师 HTTP 201。设计轮原 venv 沙箱退出 103、安装版 `bmad-build` 加载失败均按历史保留，不冒充执行成功。 [实际回执](ui-independent-review-handoff.md) |

## 首批失败与整改（2026-12-01）

[首次验证脱敏副本及校验说明](ui-first-failure-redacted/README.md) 保留实际退出码、方法 ID 和计数。原件只留本地，其 20 个成员原散列已核对，未被脱敏写入覆盖。预检、系统检查、迁移漂移三个阶段原生退出 0，Django 回归退出 1。172 个方法已执行，**170 通过、2 个失败方法、0 错误、0 跳过**。Django 的 `FAILED (failures=3)` 包含两个角色子测试。旧汇总只数行尾单独出现的 `FAIL`，漏掉子测试对应的方法和两个失败断言。退出 1 来自真实断言失败，不是脚本误判。

| 真实失败 | 分类与处置 |
| --- | --- |
| `reservations.tests.ReservationTests.test_ac1_both_roles_follow_detail_submit_with_csrf_and_read_own_result`，学生和教师各一处 `AssertionError: 3 != 2` | 第三处匹配来自内联 CSS，而 HTML 只有 `start_at` 和 `end_at`。改为解析真正的输入元素并验证两个字段名，不更改表单。保留两角色入口、CSRF、201、数据库字段状态、详情及 409 断言。首批子测试在 POST 前停止，不能把未执行部分算通过。 |
| `reservations.test_occupancy.EquipmentOccupancyTests.test_ac7_empty_and_past_do_not_imply_reservable_and_submit_rechecks`，`AssertionError` 未找到连续的“设备当前状态：可用” | 文字在 HTML 中被徽标包裹。另发现服务投影只包含 `status_label`，未提供 `status`，真实徽标因此只用了中性色。模板基于三个现有标签选择配色，断言核对对应标签和状态类。保留空占用、边界提示、201/409 及数据断言，不改查询或占用规则。 |

原机旧可选 Chrome 测试 `equipment.tests.EquipmentCatalogTests.test_ac2_description_keeps_multiline_literal_text_in_chrome` 真实回执为 `ok`。三角色阶段未启动，无该阶段截图、夹具或完整前后业务快照。隔离套件实际连接 `127.0.0.1:5433/test_lab_booking`，前后均为 12 张表、19 条迁移、0 账号、0 会话。不能把套件的基线证明当作未执行的 Chrome 夹具清理证明。

相对首批源散列，只更改五个文件：占用模板、两个既有测试模块、批次脚本和 Chrome 走查。解析器用原始日志离线回放，精确还原 2 方法 / 3 断言，并通过独立干净输出对照。用原始失败响应复核两个表单的实际输入，重新编译 36 个模板，复核 19 路由、25 个基线模板、48 个离线分支及三种占用徽标，172 个测试 ID 与 Git 基线完全相同。以上均不代替新运行。

Chrome 继续复用原取证驱动。移植 Story 3.1 已实跑的异步导航及限时多线程回环 WSGI。以精确的同源、路径、查询、状态和提交方法匹配回执，不自动重试或重提。服务与验证命令同进程，记录 PID 和回环端口，不把 venv 启动器当服务进程。走查门槛核对当前全部 36 个模板和实际视口，页面断言失败也尽可能留下真实截图与诊断。依旧使用 W01 标准输出/错误分流、原生退出码和独立新目录，夹具按专用前缀清理并核对完整快照。本轮有实际模板和断言变化，因此不拼接旧的 170 项通过记录，复验重跑全部 172 项。

原机在普通 Windows PowerShell 运行以下命令。先按 [README](../../README.md) 准备本机保护的现有 pgpass 且不与其他测试并跑。

```powershell
Set-Location -LiteralPath 'F:\softwork\SE-Management\bmad-lab-booking-system'
& "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-ui-isolated.ps1'
```

批次先用现有 preflight 核实实际数据库为 `127.0.0.1:5433/test_lab_booking`、角色 `lab_booking_test`、正式库 CONNECT 为 false，再运行 check、无写入迁移漂移检查和原 172 项回归并启用既有可选 Chrome。全量通过才继续三角色原生表单及真实渲染取证。Chrome 矩阵含 1440×900、1280×800、390×844 及补充 320×720，走查 HTTP 状态、全页溢出、可键盘筛选、实际样式、局部横滚、控制台和错误语义。其中未知/500 注入明确为隔离展示夹具，不作为数据库故障的生产实证。图像与 `chrome.jsonl`、原生日志、结构化回执、源文件与归档散列自动写入 `_bmad-output/implementation-artifacts/ui-run-<时间>-<id>/`；失败同样留档。不得以静态渲染或上一 Story 截图代替本轮结果。

## 首轮独立评审交接的原检查口径

1. 先读取课程约束，绑定本方案和基线 SHA，核对候选 diff 及原机批次 `source-before.sha256`、`archive.sha256`；无真实原机证据时，独立静态审查可以开始，但不得关闭视觉或运行验收。
2. 逐行对照 U/T 矩阵查看 Chrome 角色、状态、模板命中、控制台和原生表单日志。实际打开新截图核对中文排版、留白、对齐、状态标签和窄屏布局，不以自动化通过代替视觉验收。对未自动覆盖的细分状态、200% 缩放、键盘互动及长文案独立检查或补证。异常先修正，原失败批留存。核查 `Allow`、原重定向、缓存、跨归属同形、CSRF/no-form、未知不重试，以及核心业务源码未变。
3. 独立评审事实、整改、复验及负责人验收分开记录，以 [D-069](../../decision-log.md#d-069-2026-12-01-负责人最终验收全系统-ui-优化) 收尾。正式库和推送不在本轮授权内。项目级 [最终验收](../../docs/final-acceptance-prep.md)及教师持有效 CSRF 直达拒绝的后续证据见 [最终验收草稿](../../docs/final-acceptance-draft-69321fd.md)。环境配置、启动与使用以 [README](../../README.md#windows-本地运行) 为准。PPT 原件逐页核对、三人回顾及冻结的实验 A 五项度量按原依据处理，截止 2026-12-02。
