# 全项目 FR → ADR → Story／AC → Test

以[正式 PRD](../_bmad-output/planning-artifacts/PRD.md)、[Architecture §6](../_bmad-output/planning-artifacts/architecture.md#6-frnfr一致性核对及验证计划)及[正式 Story](../_bmad-output/planning-artifacts/epics.md)为准。下表的 AC 范围指可直接进入的正式 Story 与验收记录，相关功能由多 Story 实现时分列，不改需求。[Story 3.1 已最终验收](../_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md)，13 条 Story 与 3 个 Epic 均完成，项目级验收仍单独跟踪。

| FR | ADR | Story／AC 证据入口 | 具体 Test／运行断言 |
| --- | --- | --- | --- |
| FR-001 预置账号登录 | 001、002 | 1.1 [AC 与负责人验收](team/story-1-1-review-disposition.md) | [accounts/tests.py](../accounts/tests.py) 三角色有效、错误凭据、无效会话、拒绝注册路径与账号完整性。 |
| FR-002 服务端权限 | 002、005 | 各 Story 相关权限 AC，[权限逐例台账](final-nfr-002-case-ledger-69321fd.md) | 既有发起者、对象归属、授权前无读写、锁后撤权与合法对照；项目级核验为 175/175，历史复用与收尾实测分列。 |
| FR-003 设备列表详情 | 001、002 | 1.3 [AC-1～6](../_bmad-output/implementation-artifacts/story-1-3-final-acceptance.md)，3.1 AC-7 | [equipment/tests.py](../equipment/tests.py) 三状态及字段、角色与可选 Chrome，3.1 保持普通设备视图。 |
| FR-004 日期占用 | 003、005、007 | 2.2 [AC-1～8](../_bmad-output/implementation-artifacts/story-2-2-final-acceptance.md)，3.1 AC-7/8 | [test_occupancy.py](../reservations/test_occupancy.py) 当日、相邻、无申请者信息、已结束待审收尾及锁序；3.1 两序和固定候选。 |
| FR-005 提交申请 | 002、003、004 | 2.1 [正式验收](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md)，3.1 AC-5/7 | [reservations/tests.py](../reservations/tests.py) 201 关联本人及占用、非法拒绝，3.1 不可用先后与恢复。 |
| FR-006 时间校验 | 004、007 | 2.1 [时间 AC/探针](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md) | [reservations/tests.py](../reservations/tests.py) 北京时间、过去或相等、整点、跨日、23:00 与提交跨界。 |
| FR-007 重叠冲突 | 003、005、007 | 2.1 [冲突 AC/NFR-001](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md)，3.1 AC-7 | 标准组 20×10；相交、相邻、不同设备与待审失效后释放分别验证。 |
| FR-008 并发及状态兼容 | 003、004、005 | 2.1 [标准组](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md)，2.4/2.8 竞争 AC，3.1 AC-5/8 | [2.8 双序](../_bmad-output/implementation-artifacts/story-2-8-independent-run-result.md) 与 [3.1 双序](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md)，数据库实际阻塞、后手重读与提交结果。 |
| FR-009 本人列表详情 | 002、005、006 | 2.3 [AC-1～8](../_bmad-output/implementation-artifacts/story-2-3-final-acceptance.md)，3.1 AC-6/7 | [test_own_reservations.py](../reservations/test_own_reservations.py) 本人范围、准确原因、历史及设备／预约状态分栏。 |
| FR-010 本人取消 | 002、003、004、006 | 2.4 [AC-1～8](../_bmad-output/implementation-artifacts/story-2-4-m01-independent-run-result.md) | [test_own_cancellation.py](../reservations/test_own_cancellation.py) 开始前取消、释放占用、到点失效、异主与故障无写。 |
| FR-011 管理员读和筛选 | 002、005 | 2.5 [AC 与验收](../_bmad-output/implementation-artifacts/story-2-5-final-acceptance.md)，3.1 AC-6 | [test_admin_reservations.py](../reservations/test_admin_reservations.py) 全量/设备、候选、先失效再筛与历史投影。 |
| FR-012 批准 | 003、004、006 | 2.6 [规格 AC 与 R1](../_bmad-output/implementation-artifacts/spec-2-6-approve-pending-reservation.md)，3.1 AC-5/7/8 | [test_admin_approval.py](../reservations/test_admin_approval.py) 批准不重复创建、保留占用、不可用拒绝、恢复及到点。 |
| FR-013 拒绝 | 主映射 003、004、006 | 2.7 [规格 AC 与 R1](../_bmad-output/implementation-artifacts/spec-2-7-reject-pending-reservation.md)，3.1 AC-6。待审目标在锁后已到开始时间时，转按 FR-018 处理，该分支另参照 ADR-005。 | [test_admin_rejection.py](../reservations/test_admin_rejection.py) 原因、释放、仅本人见、锁后合法失效及真实历史回滚。 |
| FR-014 管理员取消 | 002、003、004、006 | 2.8 [AC-1～8](../_bmad-output/implementation-artifacts/story-2-8-independent-run-result.md)，3.1 AC-6/8 | [test_admin_cancellation.py](../reservations/test_admin_cancellation.py) 待审开始前／已批结束前、理由、审核和本人取消双序。 |
| FR-015 真实历史 | 002、006 | 2.3、2.5、2.6/2.7、2.8 的历史 AC，3.1 AC-4/8 | [audit/migrations](../audit/migrations) 恰一对象约束；[2.6/2.7 验收](../_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md)、[3.1 原证](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md) 的主体、两种时间、回滚和未知结果。 |
| FR-016 设备新增维护 | 002、003、006 | 1.2 [AC-1～7](../_bmad-output/implementation-artifacts/story-1-2-final-acceptance.md)，1.4 [验收](../_bmad-output/implementation-artifacts/story-1-4-final-acceptance.md)，3.1 AC-1/3 | [equipment/tests.py](../equipment/tests.py)、[test_edit.py](../equipment/test_edit.py)、[test_equipment_status.py](../equipment/test_equipment_status.py) 唯一编号、编辑不改身份、分列写入。 |
| FR-017 维修停用恢复 | 003、006 | 3.1 [AC-1～8／T-01～04](../_bmad-output/implementation-artifacts/story-3-1-independent-run-result.md) · [最终验收](../_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) | 45 个真实隔离探针及 Django 用例证明状态/历史原子、禁后续申请或批准、保留原预约、人工处置、恢复不复活。正式范围仅为权限及受守卫的页面取证，不执行业务变更。 |
| FR-018 按需失效 | 003～008 | 2.1～2.8 的各入口相应 AC，3.1 AC-4/6～8 | [2.1](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md)、[2.2](../_bmad-output/implementation-artifacts/story-2-2-final-acceptance.md)、[2.3](../_bmad-output/implementation-artifacts/story-2-3-final-acceptance.md)、[2.5](../_bmad-output/implementation-artifacts/story-2-5-final-acceptance.md) 及后续竞争，受控等点、真实跨界、未授权不失效、历史不重复。 |

**可抽查的两条完整链。**

- [PRD FR-017](../_bmad-output/planning-artifacts/PRD.md) → [ADR-003/006](../_bmad-output/planning-artifacts/architecture.md) → [3.1 AC-5/6/7](../_bmad-output/implementation-artifacts/story-3-1-checkpoint-1.md) → [设备状态自动化测试](../equipment/test_equipment_status.py)及[独立批原始 JSONL](../_bmad-output/implementation-artifacts/story-3-1-run-20261130-170421-398-139772ea01dd433dbd36c6d2a958d00e/probe.jsonl)的 `submit-maintenance-status-first`、`approve-disabled-status-first`、反向与恢复用例。
- [PRD FR-018](../_bmad-output/planning-artifacts/PRD.md) → [ADR-004/005/006](../_bmad-output/planning-artifacts/architecture.md) → [2.2 AC-2/7](../_bmad-output/implementation-artifacts/story-2-2-final-acceptance.md)、[2.8 AC-4/8](../_bmad-output/implementation-artifacts/story-2-8-final-acceptance.md)、[3.1 AC-6/7/8](../_bmad-output/implementation-artifacts/story-3-1-checkpoint-1.md) → [占用自动化测试](../reservations/test_occupancy.py)、[2.8 独立原件](../_bmad-output/implementation-artifacts/story-2-8-run-20261128-220430-872/probe.jsonl)及[3.1 独立原件](../_bmad-output/implementation-artifacts/story-3-1-run-20261130-170421-398-139772ea01dd433dbd36c6d2a958d00e/probe.jsonl)的 `*-frozen-candidates`、`real-start-*`、回滚与历史案例。

**NFR-001 达到正式技术阈值。** [标准原档](../_bmad-output/implementation-artifacts/story-2-1-recheck-2ee949f8d8014388a2d9792c86a4978c/story-2-1-run-20261126-173610-155-37026c15/nfr001-standard.jsonl) 各轮实际 20 个独立连接，10/10 每轮 1 成功、19 明确冲突、1 条有效待审，零无应答，夹具清理。现版未修改申请竞争核心。T-01/T-02 补充由 2.4、2.6/2.7、2.8、3.1 的隔离原件支持，真锁等待、等待后跨开始/结束、先判定后跨界提交分别验证，精确等点来自受控时间，不计入标准组。不证明响应时间；不因 NFR-001 达标就提前关 Story 或整体验收。

**候选技术结论。** NFR-001 历史 20×10 已 [绑定最终 UI 候选](../_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json)，未重跑；NFR-002 完成逐例去重，为 **175/175（163 例复用、12 例收尾实测）**。Story 3.1 自身的 50/50 不当作项目总分母。见 [NFR-002 收尾](final-nfr-002-closeout-69321fd.md) 和 [最终验收草稿](final-acceptance-draft-69321fd.md)，技术结论不代替负责人签收。配置、启动与使用参见 [README](../README.md#windows-本地运行)。

## 历史证据的公开查阅入口

归档的规格副本、评审交接和延期记录保留形成时的目录、行号和状态。有些相对链接从原工作目录移到公开归档后不再可达。以下是同一阶段的现行证据入口，不用其他版本的材料替代归档原件，也不为修复链接补传仅在本机保存的原始日志。变更后的启动说明统一从 [README](../README.md#windows-本地运行)查阅。

| 历史材料 | 公开查阅入口 |
| --- | --- |
| 1.1、1.2 的旧验收锚点与 README 行号 | [1.1 规格及 D-023](../_bmad-output/implementation-artifacts/spec-1-1-preset-account-login.md#负责人最终验收与完成状态2026-11-24d-023) · [1.1 整改处置](team/story-1-1-review-disposition.md#负责人最终验收与状态推进2026-11-24d-023) · [1.2 最终验收](../_bmad-output/implementation-artifacts/story-1-2-final-acceptance.md) |
| 1.4 验收评审交接 | [1.4 检查点](../_bmad-output/implementation-artifacts/story-1-4-checkpoint-1.md) · [最终验收](../_bmad-output/implementation-artifacts/story-1-4-final-acceptance.md) |
| 2.1 延期稿和定向独立复审 | [实施就绪记录](../_bmad-output/planning-artifacts/implementation-readiness.md) · [定向独立复审](../_bmad-output/implementation-artifacts/story-2-1-targeted-independent-recheck/d040-independent-final-review.md) · [中央延期台账](../_bmad-output/implementation-artifacts/deferred-work.md) |
| 2.3、2.4 的独立验证快照和规格副本 | [2.3 最终验收](../_bmad-output/implementation-artifacts/story-2-3-final-acceptance.md) · [2.4 最终验收](../_bmad-output/implementation-artifacts/story-2-4-final-acceptance.md) |
| 2.5 的规格副本及 W01 恢复批次 | [2.5 最终验收和公开实证](../_bmad-output/implementation-artifacts/story-2-5-final-acceptance.md)。原 `outputs` 工具批次仅在本机留存，不是 GitHub 下载入口。 |
