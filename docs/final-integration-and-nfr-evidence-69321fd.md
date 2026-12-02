# 候选 69321fd · 最终集成与 NFR 技术核验

> 本文保留该批结束时的状态。后续权限已完成逐例对账，当前结论以 [最终验收记录草稿](final-acceptance-draft-69321fd.md) 为准。

2026-12-01，北京时间。**候选集成技术验证通过。NFR-001 符合正式 PRD，复用可绑定到候选的原始运行证据，未重跑。NFR-002 教师拒绝缺口已实测关闭，项目级统计及整体结论仍开放。** 本文不是负责人、Sprint 2 或课程整体验收。

## 待验源码与本轮范围

- 本地 `HEAD` 和本地 `refs/remotes/origin/main` 均为 `69321fdefe7a109dd15e15f2e7ec9bbdab0bba66`，本轮未 fetch 或重新读取服务端分支。[GitHub 候选](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66)
- 测试前后七处活跃输入路径 `accounts`、`equipment`、`reservations`、`audit`、`lab_booking`、`manage.py`、`requirements.txt` 无工作树差异。开工时 163 条状态均在历史取证目录，其中唯一已跟踪差异为 Story 1.4 的 `server-stderr.txt`，未清理、覆盖或暂存。新文件与原件分开。
- 按 [课程基线](course-requirements.md)、[正式 PRD](../_bmad-output/planning-artifacts/PRD.md)、[Architecture／ADR](../_bmad-output/planning-artifacts/architecture.md)、[project-context](../_bmad-output/planning-artifacts/project-context.md)、[Epics／AC](../_bmad-output/planning-artifacts/epics.md)、[Sprint 实况](../_bmad-output/implementation-artifacts/sprint-status.yaml)、[D-069](../decision-log.md#d-069-2026-12-01-负责人最终验收全系统-ui-优化) 和 [UI 最终交接](../_bmad-output/implementation-artifacts/ui-independent-review-handoff.md) 核验。13 Story、3 Epic 的已有完成状态与项目验收分开，不改变任何 FR、NFR、ADR、Sprint 或实验条件。
- 实际只使用 `127.0.0.1:5433/test_lab_booking`。本机 Windows 11、Python 3.13.17、Django 5.2.19、psycopg 3.3.9、PostgreSQL 17.12、Read Committed，角色 `lab_booking_test` 无额外高权限且不能连接业务库。未迁移、授权、重建或访问正式业务库。清理对账包含五张业务／会话投影、12 张公共表、19 条迁移、权限快照。清理不宣称回退数据库序列计数。

## 最终集成 · 13 Story／18 FR

正式 FR → ADR → Story／AC → Test 的逐 FR 映射以 [原追溯表](project-traceability.md) 为准。本表反向核对 13 Story 在整条运行链上的实际证据。1.1～3.1 均另含 FR-002 的对应授权切片，不从功能通过推导全项目权限通过。

| Story | 正式 FR | 候选新增覆盖和可复用原证 |
| --- | --- | --- |
| 1.1 预置登录 | 001、002 | Chrome 三角色统一登录、身份、退出，错误凭据、CSRF 错误。Django 三角色刷新。账号约束、预置与无效身份沿用 [1.1](../_bmad-output/implementation-artifacts/story-1-1-dev-evidence.md)。 |
| 1.2 管理员新增 | 002、016 | Chrome 新增 201、教师直达 403。编号唯一、状态初始可用、防越权及失败原子性沿用 [1.2](../_bmad-output/implementation-artifacts/story-1-2-final-acceptance.md)。 |
| 1.3 设备目录与详情 | 002、003 | Chrome 目录、缺失 404、安全渲染多行说明、键盘筛选及窄屏详情，Django 既有 Chrome 说明测试通过；保留 [1.3](../_bmad-output/implementation-artifacts/story-1-3-independent-recheck.md) 的 GET／HEAD 和字段证据。 |
| 1.4 管理员编辑 | 002、016 | Chrome 正常保存 302 后回读、注入未知 503；Django 六种 GET／POST 角色拒绝。身份和状态不变、四列更新与锁沿用 [1.4](../_bmad-output/implementation-artifacts/story-1-4-final-acceptance.md)。 |
| 2.1 提交与冲突 | 002、005～008、018 | Chrome 409 冲突、201 待审、本人详情；Django 学生和教师原生表单有效 CSRF 后双角色路径；14:54 同源候选另有教师原生 Chrome 201→200。时间规则、标准 20×10、提交和按需失效交错复用 [2.1](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md)。 |
| 2.2 日期占用 | 002、004、008、018 | Chrome 现存／历史／错误日期及窄屏；Django 空时段、过去日期和提交重检。三角色投影、授权前无业务影响、候选冻结及开始边界沿用 [2.2](../_bmad-output/implementation-artifacts/story-2-2-independent-recheck.md)。 |
| 2.3 本人列表与详情 | 002、009、015、018 | Chrome 学生和教师本人视图；Django 五态及双状态展示；真实 HTTP 异主与缺失同形 404、本人可读已拒原因。锁、固定归属与系统失效沿用 [2.3](../_bmad-output/implementation-artifacts/story-2-3-independent-recheck.md)。 |
| 2.4 本人取消 | 002、008、010、015、018 | Chrome 教师确认、放弃仍待审、合法取消 200。释放占用、开始边界、异主与并发通过 [2.4](../_bmad-output/implementation-artifacts/story-2-4-m01-independent-run-result.md) 支持。 |
| 2.5 管理员读与筛选 | 002、009、011、015、018 | Chrome 全量、设备筛选、空态、教师直达 403。Django 详情历史顺序、主体及限定回链。在 [2.5](../_bmad-output/implementation-artifacts/story-2-5-final-acceptance.md) 保留先收尾再筛选及历史数据证据。 |
| 2.6 批准 | 002、008、012、015、017、018 | Chrome 合法批准 200，GET 方法拒绝 405 且 Allow 为 POST；Django 权限定向。保留原占用、冲突及双序以 [2.6／2.7](../_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) 与 [3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md) 支持。 |
| 2.7 拒绝 | 002、008、013、015、018 | Chrome 拒绝正向和原因错误；独立真实 HTTP 教师拒绝、管理员合法提交、占用释放、历史单次提交、本人看原因；Django 原生表单断言通过。复杂边界沿用 [2.7](../_bmad-output/implementation-artifacts/spec-2-7-reject-pending-reservation.md)。 |
| 2.8 管理员取消 | 002、008、014、015、018 | Chrome 确认、注入未知不重提、合法取消 200；Django 定向前置权限及 CSRF。待审和已批时限、实际锁顺和占用释放沿用 [2.8](../_bmad-output/implementation-artifacts/story-2-8-independent-run-result.md)。 |
| 3.1 设备状态与历史 | 002～005、007～009、011、012、015～018 | Chrome 维修写入 200、状态历史、窄屏；Django 状态权限和恢复边界。维修／停用与申请、批准、取消、查询双序、已完成预约不复活和历史同事务沿用 [3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md)。 |

### 本轮实际回执

- 候选批次总退出 **0**，preflight、权限、check、迁移漂移检查、定向 Django、Chrome 六阶段原生退出均为 0。定向 Django **12/12，无失败、错误、跳过**。候选上的 Chrome 为 **73 项带文档响应的走查、81 条 HTTP 回执**，另有一项独立键盘筛选记录，19 条路由、36 个模板、39 张图，实际 Chrome CSS 视口覆盖 1440×900、1280×800、390×844 和 320×720。500、提交未知等专门注入分支仅代表展示层验真。 [批次终态](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/outcome.txt) · [归档清单与原生回执所在目录](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/archive.sha256) · [Chrome JSONL](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/chrome.jsonl)
- 前后源码清单同值；Chrome 和权限各自原始投影前后相等，`cleanup=true`，回环服务停止；Django 测试回滚。归档清单 SHA-256 为 `77556F261FA95442EB17924203E4C099FC97AF28C95E1CC7AB2C6C67D3663863`。失败批次独立保留：15:58 启动参数引用不被原生日志包装器接受；16:00 权限样例先验证教师 403 成功，随后取证脚本误把 CSRF 阶段的认证主体预期写成空，实测仍为 CSRF 403、无业务查询及快照不变。随后只修取证参数及断言，不改业务代码。
- **172/172 是 00:19 历史批次。** 与候选源清单相比有 8 项不同，其中 6 个展示模板、2 个测试工具。14:54 UI 定向 3/3、17 个用例及教师 Chrome 201 已核对，115 项输入与当前工作树完全匹配。此两批不与本轮数字混算。 [历史及最终 UI 输入对账](../_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json)

## NFR-001 · 技术阈值满足，历史实测可绑定

正式阈值为设备可用、每轮无有效冲突、20 个已登录有权请求按统一起点提交同一设备同一合法未来窗口、干净数据连续 10 轮。每轮须恰 1 个成功形成有效待审，19 个明确冲突，无无应答、无双占用。补充条件覆盖 FR-018 在开始前、相等及之后与查询、管理员审核和新申请交错，不以大量失败或响应速度替代。

- [Story 2.1 标准组原件](../_bmad-output/implementation-artifacts/story-2-1-recheck-2ee949f8d8014388a2d9792c86a4978c/story-2-1-run-20261126-173610-155-37026c15/nfr001-standard.jsonl) 的原生阶段退出 0。逐轮复算 20 个独立后端、10/10 合格、200 次答复为 10×201＋190×409，409 正文均明确冲突。每轮不同设备、空有效占用起始、仅一条有效待审，观察到真实锁重叠，单轮请求启动极差 3.5081～4.7892 ms。清理前后相等。统一起点及启动分布不是延迟指标。
- 原批标准服务、锁、审计、配置、依赖等八项归档字节与 [Story 2.1 提交](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/930d3cb1c6ce02a934a93295b850c9109165dcf1) 相符。与候选逐个比较申请和过期相关函数、锁、授权、时间、事务结构，申请竞争调用链无实质变化。模型、迁移、数据库连接守卫、Read Committed 及锁依赖不变，UI 提交只改变视图展示、错误页面及渲染边缘，不改变 201/409 调用的写入口和决策。
- [Story 2.8](../_bmad-output/implementation-artifacts/story-2-8-independent-run-result.md) 36 案与 [Story 3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md) 45 案的独立原档和源码清单与 850d5fe、49f0b94 的核心输入绑定，两个探针原生退出 0、已清理。2.1/2.2/2.3/2.6/2.7 保留先后序、授权候选固定和到点判断。真实跨界等待、判时先于边界而提交后于边界、可控时间的精确相等分别取证。状态竞争结果不叠加到 20×10 计数。 [机器、逐轮数据、输入比对和原件散列](../_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json)

## NFR-002 · 教师拒绝取证已关闭，项目级结论开放

教师通过真实登录得到自己的会话和表单 CSRF，对学生异主且已到开始、仍为待审的预约提交正常格式拒绝 POST。**HTTP 403「无权拒绝预约。」不是 CSRF 403。** 实际主体为启用教师。无详情／处理原因、无 Location、零设备／预约／历史业务 SQL、不判时、不触发到期失效。该设备的预约（含到期待审及独立未来待审）、有效占用和历史在独立观察前后相等。另一管理员同样真实登录，以有效 CSRF 和正常非空理由拒绝教师的未来待审，POST 302→详情，独立回读状态已拒绝、原占用释放且只新增一条正确历史，到期对照仍不变，教师 GET 本人结果 200 且只能看合法原因。UI 教师 201 不用于该负例结论。 [脱敏实跑回执](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/permissions.jsonl)

本轮的角色、匿名、异主、合法、CSRF、非法格式按 [候选权限矩阵](final-nfr-002-matrix-69321fd.md) 分列。不得加总 Story 的历史分母、重跑对照和复用证据，也不得以 403 数量代替三重断言。

## 交付边界

[课程基线](course-requirements.md) §4/4.1 的源码测试、18 FR→ADR→Story/AC→Test 和两项 NFR 均已有可审计入口。本轮未改决定日志、Sprint 状态、复盘、实验 A 或延期台账。其后的 NFR-002 逐例结论及负责人签收边界见 [验收记录草稿](final-acceptance-draft-69321fd.md)。配置、启动与使用按 [README](../README.md#windows-本地运行)，复盘和录屏以实际归档为准。没有提交或推送。

普通 Windows PowerShell 可复现本轮主要批次（已实跑，不需为本报告再次执行）：

```powershell
Set-Location -LiteralPath 'F:\softwork\SE-Management\bmad-lab-booking-system'
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-final-acceptance-isolated.ps1'
```
