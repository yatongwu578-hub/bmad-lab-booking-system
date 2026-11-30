# Story 3.1 完整独立复验与最小正式运行准备

2026-11-30 北京时间。负责人在普通 Windows PowerShell 实际执行独立评审指定的一次完整复验，档案为 [170421-398](story-3-1-run-20261130-170421-398-139772ea01dd433dbd36c6d2a958d00e/archive.sha256)。本次任务复算原件，无新增测试运行。**隔离复验通过，负责人条件接受生效。正式窗口未执行，Story 保持 `review`。** [独立评审](story-3-1-independent-code-review.md) · [冻结 AC/T 矩阵](story-3-1-checkpoint-1.md) · [负责人决定 D-066](../../decision-log.md)

## 原始回执

- 9 个原生退出阶段均为 **0**，包括外层 batch、原解释器、隔离身份、前后快照、Django check、迁移漂移、全量回归及真实探针。stdout 与 outcome 均为 `STORY31_ISOLATED_BATCH_OK`。归档 44 个成员逐项复算，清单 SHA-256 为 `8E013FE0634E84786B92285A7A47A07909277F662CE0C9D3487D88C875F611BA`。9 份回执分别匹配 stdout/stderr 字节数及散列。
- Django 172 项，171 通过、0 失败、1 跳过（既有设备描述可选 Chrome），新增 13/13，2.8 的 159 个回归标识全部保留。探针逐名匹配完整 45 项，非旧 39+6 合并。48 条直接权限拒绝（302×16、403×32）加两次真实等锁撤权 403，50/50。合法对照独立，CSRF／格式另计。
- Python 3.13.17／Django 5.2.19，真实 PostgreSQL 17.12，`127.0.0.1:5433/test_lab_booking`、`lab_booking_test`、Read Committed。24 项输入前后完全一致且逐项匹配工作树，清单 SHA-256 `66852E3BB0DCFC9C51498E18A0CA8CB438B2DD67FA14AE0346EBF141BBC1B730`。外层快照 SHA-256 同为 `6EDF380E544390AC1B975BE960C34049EBB73494111DDA3DED12086C259AC7F8`，内层 `cleanup=true`、前后同值、完成列表与 45 案同序。数据库前后业务数据不变。

## 实际 AC 和 T 结果

| 依据 | 独立复验可采信结果 |
| --- | --- |
| AC-1／AC-3 | 确认、非法、同状态、三态转换，`status-same`／`status-different`、基础资料和状态编辑双序。仅目标状态列可变，历史不重复。 |
| AC-2／T-03 | 50 项角色拒绝同时满足拒绝、不泄露、无业务变化；合法历史、普通用户详情及管理员对照分列。Django 的非法编码、错误 Origin、缺/错令牌测试通过。 |
| AC-4 | 锁后账号复核与状态重读、唯一数据库判时、设备同事务历史；授权读只读目标、空结果及真实北京时间、无失效。 |
| AC-5／T-01 | 维修/停用与申请、批准分别真实双序，后手以锁后状态决定。已有申请/批准状态和占用保留。 |
| AC-6／T-01 | 设备变更不动预约；拒绝、本人取消和管理员取消双序。两种不可用状态的待审管理员取消及原因收尾有证据。旧 2.8-D03 范围可引用本批，不无授权销账。 |
| AC-7／T-02 | 恢复不动旧终态；旧服务复核时间、可用性及冲突。真实查询证实候选冻结、下次可见、无待审不加锁。受控相等和真实开始/结束跨界分别取证。 |
| AC-8／T-01／T-02 | 并发实际阻塞、提交前无半结果。设备与历史写入的 `23514`、COMMIT `23505` 整体回滚；实际断开后端和实际提交后注入确认丢失各只尝试一次，并分别读回未落库/已落库。仅客户端断开仍可真实提交。六案预约不变。 |
| T-04 | 3.1 边界与状态交错 45 案使用本批，不混入 2.1 标准 20×10。核心机制及标准组定义不变，复用 [2.1 标准组](story-2-1-final-acceptance.md)。 |

## 正式命令与恢复边界

后续正式批次已经完成两列授权及管理员定向恢复。下方命令仅作历史参考，不重放。见[最终验收](story-3-1-final-acceptance.md)。

普通 Windows PowerShell 只运行下列一条。它先以运行角色执行只读 ACL、19 条迁移和业务快照检查，再由对象所有者在同一事务复核缺列集合，确缺才授。事务内核对显式 ACL 差集，再用运行角色独立读回。仅允许 `equipment_equipment.UPDATE(status)` 与 `audit_operationhistory.SELECT(equipment_id)`，零迁移、零表级授权、零转授、零业务写。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-story-3-1-minimal-formal.ps1'
```

复用 Story 2.5 W01 的日志、快照、有限进程退出码、防写守卫和 Chrome recorder，以及已验明的 Python 启动器/实际服务进程关系。适配层只允许已有设备详情、确认、放弃返回、历史和角色拒绝。受影响筛选链接只在 DOM 验目标，不访问。无状态、预约业务 POST；仅既有账号登录/退出允许会话技术写入。若无已有非空历史，不造样，回执将标非空历史现场未覆盖，以独立隔离证据承接。正式证据原档保存在 `F:\softwork\outputs\story-3-1-formal-*`，保留分阶段 stdout/stderr、真实退出、HTTP/Chrome 路径对账、ACL、业务前后投影散列及正式回执；不把正式数据或凭据编入 Git。

如授权命令返回不明，先自动取一次独立只读回执并停止，不自动重发。同一命令下次重新检查真实权限，已到位的列不重授。正式验收读取 `STORY31_FORMAL_SMOKE_OK`、`formal-receipt.json`、`SHA256SUMS` 和实际覆盖标记。已做不连库 `-PrepareOnly` 语法与生成入口检查，**无正式成功回执**，不可提前验收。
