---
title: 'Story 3.1 安全变更设备状态并保留预约'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
baseline_commit: '850d5fee8cbbfbdd72b11af84da187622b219c40'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/story-3-1-checkpoint-1.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

仅实现 Story 3.1。启用的业务管理员可从设备详情确认变更、核查历史，并主动进入现有预约筛选人工处置。以正式 AC-1～8 和验收矩阵为准。

## Boundaries & Constraints

**必须** — 只更新设备状态。共享设备锁，锁后复核账号、重读设备、独立取一次 `t_decision`，实际变更和历史同事务。

**禁止** — 自动处理预约、复活终态、设备/历史读触发 FR-018、自动重试、改需求或迁移。本轮开发只用隔离库，正式权限另行授权。

## I/O & Edge-Case Matrix

| 场景 | 输入 | 结果 |
| --- | --- | --- |
| AC-1/3 | 三状态互转／同状态 | 成功更新一列并记一次历史／明确无变化且不写 |
| AC-1/2 | 非法表单／无权或 CSRF 失败 | 拒绝、无受限信息与业务副作用 |
| AC-8 | 确认回滚／提交未知 | 均无成功；前者无部分写，后者提示待核查，不重试 |

</frozen-after-approval>

## Code Map

- `equipment/services.py` — 复用 `lock_equipment`、`is_equipment_admin`、基础编辑的锁后账号复核及持久事务模式。沿用 `lab_booking/transactions.py:transaction_rejected`。
- `audit/services.py` — 沿用同事务追加、`Now()`、显式列投影；按 `equipment_id` 读。现有两份 `0001_initial.py` 已覆盖结构。
- `reservations/services.py` — 申请、审核、两类取消、固定候选、FR-018 与时钟调用原样保留。复用 `admin-reservation-list` 的 `equipment` 筛选。

## Tasks & Acceptance

**执行**

- [x] `audit/services.py` — 追加及读取单设备历史。
- [x] `equipment/services.py` — 唯一状态写服务；锁后用相同数据库判时 SQL，不反向依赖预约服务。
- [x] `equipment/{forms,urls,views}.py` 与 `equipment/templates/equipment/` — 设备详情入口、原生 CSRF 确认、受保护只读历史、结果及返回。
- [x] `equipment/test_equipment_status.py` — 覆盖输入矩阵、授权、页面与边界。
- [x] `equipment/management/commands/verify_equipment_status.py` 与实施目录 `run-story-3-1-isolated.ps1` — 复用探针和归档工具，实测锁序、故障和全量回归。

**验收**

- AC-2/4：给定目标设备，授权读取时只展示持久历史、两种北京时间或空结果；无写、无写锁。
- AC-5/6：给定不可用设备，申请/批准在锁后拒绝；此前预约不被状态变更改动。
- AC-7：给定恢复设备，后续申请、批准及 FR-018 依原条件判定；设备与预约状态分开，终态不动。
- AC-8：给定独立连接及故障，交错遵守真实锁序，确认回滚与提交未知可区分。逐案见[验收矩阵](story-3-1-checkpoint-1.md#验收矩阵)。

### Review Findings

2026-11-30，BMAD 6.12.4 `full`，四层独立评审已完成。本节记录评审建议，不代签团队处置或验收。无必须整改的正式 AC、安全性或持久数据一致性问题。独立复验及正式发布门槛尚未完成，状态不变。详见[独立评审与证据复算](story-3-1-independent-code-review.md)。

- [x] [Review][Defer] 历史页两次只读查询存在单页展示时点差（Medium） [equipment/services.py:219–229] — 非冻结 AC 的附加状态摘要，必需历史字段及持久原子性不受影响。
- [x] [Review][Defer] 历史列、候选投影、边界夹具和审计增量断言可更精确（Low） [equipment/test_equipment_status.py:250–286; equipment/management/commands/verify_equipment_status.py:205–307] — 已从当前原始 HTML、SQL 和落库记录交叉复核；后续维护探针再加固。
- [x] [Review][Defer] 本状态入口的两种明确 COMMIT 取消分类无直接回归（Low） [equipment/services.py:55–56,211–215] — 保留真实 23505、实际断线及提交后确认丢失的现有证据；维护事务测试时补两种调用者断言。
- [x] [Review][Defer] 定向复用的输入、归档成员和用例名校验可更严格（Medium） [run-story-3-1-isolated.ps1:43–118,180–201] — 本次已独立复算原档并核对实际差异；本轮独立复验用完整模式，不再定向复用。
- [x] [Review][Defer] 权限原始回执的部分夹具类别未显式标注（Low） [equipment/management/commands/verify_equipment_status.py:344–367] — 当前按固定顺序、会话、状态和业务记录复核；并入全项目权限矩阵时明确测试角色口径。
- [x] [Review][Defer] 未知字符集名称无单独回归用例（Low） [equipment/views.py:142–151; equipment/test_equipment_status.py:132–182] — 实现按字符串拒绝非 UTF-8，已核对有效令牌及实际 CSRF 检查路径，后续维护时补名称负例。

**Rejected**

- 手工确认重发旧 POST 不是服务自动重试；冻结 AC 只保证锁后目标同状态不写，不要求跨后续合法转换的幂等令牌。
- 确认页只读失败走通用 500，没有成功、泄露或业务写入；不为低频提示差异增加本轮改动。
- 非法状态的旧设备历史行没有经当前业务或基线写入路径产生的证据；不引入假定的导入或损坏数据支持。
- 既有管理员筛选列表不额外直链设备是导航增强，不是冻结规格漏项。设备确认、结果、历史均具备约定的详情返回。

## Implementation Notes

- 2026-11-29，负责人在正式 Checkpoint 1 后回复「批准并继续」。已重读规格，冻结区无外部改动，只批准 Story 3.1 开发及隔离自测，不含正式数据库、验收或版本发布。
- 实现及测试源码已落盘。审计与状态同事务，复核等待期间撤权和确认拒绝的分类。`reservations`、账号、迁移和数据库配置未改，NFR-001 历史标准组继续引用；新的跨入口交错仍须实测。
- 原项目 `.venv` 版本探针在沙箱退出 103，凭据文件访问受阻。按 Checkpoint 1 不重试、不换解释器。Django 与 PostgreSQL 验收尚无新回执，涉及运行的任务保持未勾选，规格及 Sprint 仍 `in-progress`。见[原机验证交接](story-3-1-verification-handoff.md)。
- 2026-11-29 原机首批发现 172 项，170 通过、1 既有可选项跳过、1 新测试方法有 4 个子例错误，批次及回归原生退出 1，45 组探针未启动。保留原档。定位并仅修设备状态路由的 CSRF 前非 UTF-8 表单排除，能执行业务的请求仍由 Django `csrf_protect` 校验。已补不受信任 Origin 拒绝断言，不放宽原 400/405/403 断言。等待一次原机复跑，未进入 `review`。 [开发证据与复跑](story-3-1-dev-evidence.md)
- 2026-11-29 原机第二批 172 项 Django 回归退出 0（171 通过、原可选跳过 1）；39 个真实探针成功后，首个设备写失败注入的参数断言误判，探针及批次退出 1，清理通过。只修探针和现有包装，不改业务；复用有效原档，只补跑 AC-8 的六项，保留 `in-progress`。 [第二批证据与整改](story-3-1-dev-evidence.md#整改后原机第二批)
- 2026-11-30 原机定向恢复的六个场景均通过，探针与批次退出 0。两批共 45 个唯一通过场景，回归 171 通过／0 失败／1 个既有可选跳过，新增 13/13，真实 HTTP 权限拒绝 50/50。前后快照、清理、输入及归档散列一致。按负责人本次条件授权，自测门禁通过后规格转 `in-review`、Sprint 3.1 转 `review`。未发起或代签独立评审，未更改业务源码。 [合并开发证据](story-3-1-dev-evidence.md#定向恢复与合并证据) · [独立评审交接](story-3-1-code-review-handoff.md)

## Spec Change Log

## Review Triage Log

## Verification

执行 `run-story-3-1-isolated.ps1`，预期 Django 全量保留原 159 项、新增必需项不跳过，真实探针与清理均通过。NFR-001 标准组复用以实施差异复核为条件。

2026-11-30，已完成独立评审、隔离独立复验与最小正式验收。仅按 D-066 授权范围补两列并只读回查，管理员 Chrome 定向恢复退出 `0`，正式成功标记和 19 条迁移、ACL、前后快照与 30 条浏览器文档回执已核验。按负责人条件授权关闭，六项延期不销账。 [最终验收及原件索引](story-3-1-final-acceptance.md)
