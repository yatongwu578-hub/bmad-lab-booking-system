# 候选 69321fd · NFR-002 权限证据去重矩阵

**后续状态。** 候选收尾已完成，最新技术结论见 [NFR-002 收尾](final-nfr-002-closeout-69321fd.md) 及 [逐例对账台账](final-nfr-002-case-ledger-69321fd.md)。下文保留上一轮范围与当时的未关闭事项。

本表接续 [原去重矩阵](nfr-002-permission-matrix.md)，不回填其历史状态。按正式 PRD §3、§6 的三重条件计数：拒绝、无泄露、预约／设备／历史／有效占用不变。实际打开 URL 的证据优先，不把无按钮、服务直调、格式先拒绝或 CSRF 先拒绝当作业务角色拒绝。

唯一键是 **会话／实际业务角色 × 路由名 × HTTP 方法 × 对象归属／存在性／到期风险 × 授权阶段**。甲乙仅在用于验证「同角色异主」时保留归属差异；同角色、同目标性质的替换样本不增计。在已有 Story 3.1 的同权限名单中，两位普通学生访问管理员专用路由是同一角色格，带框架管理旗标的学生独立。停用会话与匿名、等锁撤权与初始未授权分别保留；有效 CSRF 后的拒绝和无效 CSRF 不混算。下表每个路由和可用方法只登记一组业务主键，聚合展示不等于已计算逐格通过率。

| 路由与实际方法 | 业务角色、对象及条件 | 拒绝主证、合法对照与去重 |
| --- | --- | --- |
| `/login/` GET、POST | GET 是公共表单；POST 只有有效预置凭据可取得对应账号身份。未知／错密、缺项、CSRF 独立 | [1.1 PC-011／T-03](../_bmad-output/implementation-artifacts/story-1-1-dev-evidence.md)；候选三角色登录与错密重复，不增计；伪造角色但仍为本人是受限成功而非拒绝。 |
| `/identity/` GET、HEAD | 匿名、无效会话、停用主体；对照为当前身份 | GET 用 [1.1](../_bmad-output/implementation-artifacts/story-1-1-dev-evidence.md)，HEAD 用本轮匿名／停用拒绝、三角色合法。退出后 GET 与无效会话按失效原因归档，不因同一请求兼具标签双计。 |
| `/logout/` POST | 合法会话与有效 CSRF 才是退出对照；缺／错 CSRF 不能销毁会话；GET 方法限制 | [1.1](../_bmad-output/implementation-artifacts/story-1-1-dev-evidence.md)；候选重复三次成功对照，不与角色负例相加。 |
| `/equipment/` GET、HEAD | 目录，匿名／未知会话；合法三角色 | [1.3](../_bmad-output/implementation-artifacts/story-1-3-independent-recheck.md)，不与详情同格。 |
| `/equipment/{id}/` GET、HEAD | 现存设备，匿名／未知会话；合法三角色；合法缺失为 404 | [1.3](../_bmad-output/implementation-artifacts/story-1-3-independent-recheck.md)，3.1 无管理链接和候选详情为 UI 资格对照。 |
| `/equipment/new/` GET、POST | 无对象主键，匿名、学生、教师；合法业务管理员 | [1.2](../_bmad-output/implementation-artifacts/story-1-2-independent-recheck.md)，候选教师 GET 与合法新增复跑不增计；CSRF、坏格式及重复号另列。 |
| `/equipment/{id}/edit/` GET、POST | 现存目标，匿名、学生、教师；管理员合法；等锁撤权独立 | [1.4](../_bmad-output/implementation-artifacts/story-1-4-targeted-independent-recheck.md)；候选 Django 六格为同键复验。 |
| `/equipment/{id}/status/` GET、POST | 现存／缺失，匿名、停用、普通学生、教师、带旗标学生；管理员正确确认，等锁撤权独立 | [3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md) 的 `history-and-access` 仅取本路由及两项等锁撤权；候选 UI 的确认／提交、Django 同格不增计。 |
| `/equipment/{id}/history/` GET、HEAD | 现存或缺失，匿名、停用、普通学生、教师、带旗标学生；管理员现存合法、缺失无对象 | GET 用 [3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md)，带伪造角色 query 仍然拒绝是同一权限格的补充。HEAD 另取本轮真实回执，含非空历史夹具。 |
| `/equipment/{id}/reserve/` GET、POST | 现存设备，匿名、管理员、停用或伪造申请人相关路径；师生本人合法 | [2.1](../_bmad-output/implementation-artifacts/story-2-1-targeted-independent-recheck/d040-independent-final-review.md)。身份参数未改变认证主体的受限成功不能列为拒绝；候选 201／409 区分权限、合法占用与业务冲突。 |
| `/equipment/{id}/occupancy/` GET | 目标设备和日期，匿名、停用、等锁撤权；合法三角色只见时间投影 | [2.2](../_bmad-output/implementation-artifacts/story-2-2-independent-recheck.md)，3.1 状态竞争和候选 UI 不计为新权限例。 |
| `/reservations/` GET | 本人范围；匿名／非申请角色；合法师生 | [2.3](../_bmad-output/implementation-artifacts/story-2-3-independent-recheck.md)；带伪造筛选或归属而返回受限 200 独立，不算拒绝。 |
| `/reservations/{id}/result/` GET | 本人、同角色异主及跨角色异主、缺失、匿名、非申请角色、锁后撤权；已到点目标可检测未授权失效 | [2.3](../_bmad-output/implementation-artifacts/story-2-3-independent-recheck.md) 为完整主证。本轮真实教师异主和缺失同形 404 替代对应 UI 展示格，不增加分母；2.1 与 2.7 重复的异主结果只补充 SQL／原因投影。 |
| `/reservations/{id}/cancel/` GET、POST | 匿名、管理员，学生甲／乙与教师异主／缺失，锁后撤销角色／启用；本人开始前合法 | [2.4](../_bmad-output/implementation-artifacts/story-2-4-m01-independent-run-result.md)。M01 格式及 CSRF 分列，候选教师正向不计负例。 |
| `/reservations/manage/` GET | 无参、现存／缺失设备筛选；匿名、学生、教师、带旗标学生、停用管理员；管理员授权读 | [2.5](../_bmad-output/implementation-artifacts/story-2-5-m01-independent-run-result.md) 为主；[3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md) 五格现存筛选与 2.5 重叠，缺失设备筛选独立。候选 Chrome 同路由不增计。 |
| `/reservations/manage/{id}/` GET | 到期待审、终态及缺失；非管理员／停用会话、锁后撤权；合法管理员能看精确历史 | [2.5](../_bmad-output/implementation-artifacts/story-2-5-m01-independent-run-result.md)。2.6／2.7 正式终态读属于此路由，不算 POST 批复。 |
| `/reservations/manage/{id}/approve/` POST | 到期待审，匿名、学生、教师、带旗标学生；等锁撤权；管理员对合格目标合法批准，保留占用 | [2.6 原证索引](team/experiment-a-implementation-evidence.md) 和 [具体断言](../reservations/test_admin_approval.py)。CSRF 阶段与业务阶段分开，其他方法 405 不计。 |
| `/reservations/manage/{id}/reject/` POST | 到期待审，匿名、学生、教师、带旗标学生；锁后撤权；管理员对未来合格目标合法拒绝 | 教师与匿名以本轮真实 HTTP 为主，匿名与过去 Django 格不重复；学生、旗标、等锁用 [2.7 原证索引](team/experiment-a-implementation-evidence.md)／[断言](../reservations/test_admin_rejection.py)。其他人不能看原因归本人结果路由，不计重复。 |
| `/reservations/manage/{id}/cancel/` GET、POST | 现存／缺失，匿名、学生、教师、带旗标学生、停用管理员，锁后角色／启用撤销；管理员合法 | [2.8](../_bmad-output/implementation-artifacts/story-2-8-independent-run-result.md) 的 20 直接＋2 锁后是本路由原件口径。CSRF、格式及重复的正式路径不计。 |

## 候选新增证据分类

| 类别 | 实际记录及用途 |
| --- | --- |
| 角色拒绝 | 拒绝 POST 有 **1** 个启用教师 403／三重断言通过。HEAD 设备历史另有 **6** 条业务角色拒绝（学生、教师、带旗标学生 × 现存／缺失），不与 GET 混算。 |
| 匿名 | 拒绝 POST 有 **1** 条 302，与历史同键替换；HEAD 有 **3** 条 302（身份、两种历史目标）。 |
| 停用会话 | HEAD **3** 条 302（原管理员停用后，身份及两种历史目标）；不与匿名混计。 |
| 他人对象 | 教师 GET 学生到期待审结果 **1** 条 404，无受限内容、状态／占用／历史不变。独立缺失 GET **1** 条为同形对照；两者各作归属约束证据，不作为两条新角色拒绝。 |
| 合法对照 | 拒绝链管理员未来预约 POST 302、申请教师本人结果 GET 200，各 **1**；另验一次独立提交、状态、释放与历史。HEAD **5** 条对照（身份三角色 200、管理员现存历史 200、管理员缺失历史 404）。 |
| CSRF | 管理员对拒绝入口漏令牌，**1** 条独立安全页 403，业务 SQL 为零，快照不变；不用来证明教师拒绝。 |
| 非法格式／方法 | 有效管理员拒绝提交携带非法字段 **1** 条 400，无业务 SQL 及变化。Chrome 批准 GET 405、`Allow: POST` 另立方法检验。 |

[拒绝、异主、合法与守卫脱敏 JSONL](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/permissions.jsonl) · [HEAD 原始 JSONL](../_bmad-output/implementation-artifacts/final-acceptance-head-20261201-160935-994-f92a5afebd0041e8be0cf06307c59a57/head.jsonl) · [HEAD 原生退出回执](../_bmad-output/implementation-artifacts/final-acceptance-head-20261201-160935-994-f92a5afebd0041e8be0cf06307c59a57/head.receipt.json)

## 未关闭事项

- 不把 Sprint 1 的 86、2.4 的 16、2.8 的 22、3.1 的 50 或批准旧探针的权限汇总作为全项目分母。旧汇总中包含已拆到不同机制、方法检查、重叠筛选和替换身份的子项。上表完成 19 个路由的证据选择与去重归属，未完成所有历史原始子例的一对一登记及项目级三重断言总数。需将各原件落到唯一逐例主键后再锁定分母，未知子项标缺证并按 PRD 定向补齐。
- 可明确追踪的未绑定格包括 `HEAD /identity/` 的未知／失效会话（本轮 HEAD 已核实匿名和停用，GET 有历史原证）以及审批／拒绝 POST 的初始**停用管理员旧会话**直接用例（已绑定匿名、普通角色及业务中途撤权；服务直调或邻路由不能补这个独立条件）。这些额外条件不能借同代码守卫、同设备或相同状态码推为已经实测。
- 两个候选批次按各自环境／源码／退出／清理回执核验，不以权限缺口关闭作为 NFR-002 的全项目通过结论，不报告全项目百分比。待完整逐例对账、必要补证和负责人确认。
