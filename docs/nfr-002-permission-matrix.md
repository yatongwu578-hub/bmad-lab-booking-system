# NFR-002 权限复验去重映射

> 本页是收尾前的矩阵与缺口记录。最新结论见 [NFR-002 收尾](final-nfr-002-closeout-69321fd.md) 和 [逐例台账](final-nfr-002-case-ledger-69321fd.md)。

适用 [PRD NFR-002](../_bmad-output/planning-artifacts/PRD.md#nfr-002-权限隔离)。计入主矩阵须同时有拒绝、无受限信息泄露、业务与有效占用无变化。同一角色/会话型 × 路由 × HTTP 方法 × 对象/归属/状态风险 × 拒绝阶段，只保留一条主证。URI 主键和设备编号归类为现存、缺失、本人、异主，不能用替换测试 ID 扩大分母。会话停用、锁后撤权和请求起点未登录不是同一条件。下表按等价单元折叠，范围以链接中的原记录为限，不将 Django 测试客户端、真实 HTTP、Chrome 或服务级数据直接相加。

| 路由／方法 | 角色、对象和真实证据覆盖 | 主证选择与重复处理 |
| --- | --- | --- |
| `POST /login/`、`GET /identity/`、登出后身份访问 | 无有效凭据、未知／失效会话、伪造业务角色与主体，账号范围；三角色合法登录/身份/退出另列 | [1.1](../_bmad-output/implementation-artifacts/story-1-1-dev-evidence.md)；直接视图用例与浏览器重走不重复。 |
| `GET/POST /equipment/new/` | 匿名、学生、教师的新增表单/提交，给定合法表单对照 | [1.2](../_bmad-output/implementation-artifacts/story-1-2-independent-recheck.md)；格式、CSRF、重复编号都是独立机制。 |
| `GET/HEAD /equipment/` 与详情 `/equipment/{id}/` | 匿名／未知会话 × 两路由 × 两方法；三角色授权目录／详情 | [1.3](../_bmad-output/implementation-artifacts/story-1-3-independent-recheck.md)；3.1 普通用户详情作为新增管理链接不可见对照，不再当目录的拒绝。 |
| `GET/POST /equipment/{id}/edit/` | 匿名及普通用户不得编辑现有设备，直接请求和合法管理员对照；等锁撤权另列 | [1.4](../_bmad-output/implementation-artifacts/story-1-4-targeted-independent-recheck.md)；浏览器拒绝与原入口相同不新增分母。 |
| `GET/POST /equipment/{id}/reserve/` | 匿名／越权角色、管理员提交、停用或伪造申请人，覆盖实际设备；学生/教师本人合法 | [2.1](../_bmad-output/implementation-artifacts/story-2-1-targeted-independent-recheck/d040-independent-final-review.md)；维持原分组，CSRF 及非法输入不混计。 |
| `GET /equipment/{id}/occupancy/` | 匿名、停用、等锁撤权；合法三角色只见设备占用区间，不显示异主预约详情 | [2.2](../_bmad-output/implementation-artifacts/story-2-2-independent-recheck.md)；3.1 交错及隐私投影补证，不重计同一权限格。 |
| `GET /reservations/`、`GET /reservations/{id}/result/` | 本人列表/详情，对匿名/角色拒绝，异主或缺失详情同形拒绝，等锁撤权；参数伪造后的受限 200 单列 | [2.3](../_bmad-output/implementation-artifacts/story-2-3-independent-recheck.md)；2.7 的另一个所有者不能读原因是投影补证，不增加同一详情拒绝格。 |
| `GET/POST /reservations/{id}/cancel/` | 匿名及管理员拒绝，学生甲/乙、教师异主与不存在同形，角色/启用事后撤销；本人合法取消另列 | [2.4](../_bmad-output/implementation-artifacts/story-2-4-m01-independent-run-result.md)；M01 的 20 格式 +4 CSRF 单列。 |
| `GET /reservations/manage/` 无参、目标设备筛选，以及 `GET /reservations/manage/{id}/` | 匿名、学生、教师、带框架标志的普通用户、停用管理员对全量/筛选/到期目标/带伪造角色的终态详情；2.5 等锁撤权。3.1 再覆盖存在与不存在的筛选设备 | 以 [2.5](../_bmad-output/implementation-artifacts/story-2-5-m01-independent-run-result.md) 为主。3.1 同条件现有设备筛选的匿名、学生、教师、标志学生、停用会话五格去重。3.1 另一普通学生的身份独立保留；缺失设备筛选各格未从 2.5 重计。 |
| `POST /reservations/manage/{id}/approve/` | 2.6 Django 实际走 HTTP 客户端，目标为到期待审，匿名、学生、教师、标志普通用户拒绝、原记录不动；另有真实等锁撤权与正向批准 | [批准断言](../reservations/test_admin_approval.py) · [试验组原证索引](team/experiment-a-implementation-evidence.md)。2.6 的正式终态详情不是审批 POST，不计。 |
| `POST /reservations/manage/{id}/reject/` | 2.7 Django 实际走 HTTP 客户端，到期待审匿名、学生、标志身份负例及 CSRF；另有真实等锁撤权与正向拒绝。直接服务停用检查不记 HTTP | [拒绝断言](../reservations/test_admin_rejection.py) · [对照组原证索引](team/experiment-a-implementation-evidence.md)。尚未找到独立的**教师持有效 CSRF 直达拒绝**、三重断言的主证。 |
| `GET/POST /reservations/manage/{id}/cancel/` | 匿名、学生、教师、标志普通用户、停用管理员 × 现存／缺失 × GET／POST；角色和启用等锁撤回另列 | [2.8](../_bmad-output/implementation-artifacts/story-2-8-independent-run-result.md) 保留 20 直接与 2 等锁原证。14 CSRF/格式和 P01 的 28 个负例另计，正式重复拒绝不计。 |
| `GET/POST /equipment/{id}/status/`、`GET /equipment/{id}/history/` | 3.1 真实 HTTP 匿名、两位学生、教师、带标志学生、停用管理员 × 现存/缺失，状态等锁后降权/停用各一次。合法历史、设备详情、状态写另列 | [3.1](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md)。50 条原始拒绝包含筛选，不将它们全归到新状态入口；CSRF、格式与合法对照仍单列。 |

### 统计和最小补证

- Sprint 1 的 86/86、2.4 的 16/16、2.8 的 22/22、3.1 新独立批的 50/50 均为各自实际原始口径，不相加。开发批与独立批相同条件以独立批为主。实际标记/停用角色按夹具意图和服务端实际主体分别记，对外不暴露个人信息。
- 合法对照应保留师生登录、查询、本人申请/详情/取消及管理员设备新增/编辑/状态/历史、预约查询、批准/拒绝/取消。各故事的 CSRF、坏格式、无效业务状态、HTTP 方法守卫分开。批准/拒绝仅允许 POST，所以 GET 方法拒绝不是角色分母。
- **本轮不通过项目级 NFR-002 整体验收。** 已定位的必要补证只做教师有效 CSRF 的直接拒绝，目标使用隔离夹具到期待审，同时断言 403、无受限正文、无读取或失效及业务快照相等。不重复整套历史权限测试；其他同源重复回执整理为单一主键表，不把汇总通过数当逐项原件。没有实际新增运行回执前不报全项目百分比。
