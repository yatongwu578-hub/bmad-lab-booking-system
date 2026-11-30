# Story 3.1 · 最小正式运行恢复

后续正式批次已完成两列授权及管理员定向恢复。下文为首次失败的历史记录和当时的命令，不再重放。见[最终验收](story-3-1-final-acceptance.md)。

**正式迁移账本误报，原批未授权，Story 仍为 `review`。** 原机批次 `F:/softwork/outputs/story-3-1-formal-20261130-184701-695-32bf9f6b/` 保持原样。14 项原始文件均与 `SHA256SUMS` 匹配。原机外层退出 `1` 由负责人报告，原文件 `failure.txt` 为 `Formal migration ledger differs.`。`before-acl-readonly` 原生退出 `0`，stderr 为空，完成只读查询和业务指纹；`driver-syntax`、`python-version` 的原始原生回执也保留。脚本在账本比较处停止，没有到达账号资格检查、GRANT、服务器、Chrome 或后置读回。 [D-066](../../decision-log.md#d-066-2026-11-30-负责人接受-story-31-独立评审并限定正式验证) · [独立隔离证据](story-3-1-independent-run-result.md)

## 19 条账本逐条对照

以下每行是实际正式 `migration_ledger` 与独立复验预期 `baseline-before.json` 的相同值及相同顺序。比较投影仅含 `app` 和 `name`；迁移 `id` 和 `applied` 时间不参与原比较，快照的 `observed_at` 亦非迁移字段。不据此声称两库实际应用时间相同。

| 序号 | app | name |
| --- | --- | --- |
| 1 | accounts | `0001_initial` |
| 2 | audit | `0001_initial` |
| 3 | auth | `0001_initial` |
| 4 | auth | `0002_alter_permission_name_max_length` |
| 5 | auth | `0003_alter_user_email_max_length` |
| 6 | auth | `0004_alter_user_username_opts` |
| 7 | auth | `0005_alter_user_last_login_null` |
| 8 | auth | `0006_require_contenttypes_0002` |
| 9 | auth | `0007_alter_validators_add_error_messages` |
| 10 | auth | `0008_alter_user_username_max_length` |
| 11 | auth | `0009_alter_user_last_name_max_length` |
| 12 | auth | `0010_alter_group_name_max_length` |
| 13 | auth | `0011_update_proxy_permissions` |
| 14 | auth | `0012_alter_user_first_name_max_length` |
| 15 | contenttypes | `0001_initial` |
| 16 | contenttypes | `0002_remove_content_type_name` |
| 17 | equipment | `0001_initial` |
| 18 | reservations | `0001_initial` |
| 19 | sessions | `0001_initial` |

在 Windows PowerShell 5.1 按**原读取路径**离线复现：正式顶层数组保留了 PowerShell 的序列化封装，`Compact` 得到 `{"value":[…],"Count":19}`（769 字符）；嵌在独立快照、经 `schema[1]` 取得的数组输出 `[…]`（748 字符）。记录值相同，外层 JSON 形状不同使旧 `-ceq` 失败。不是实际迁移漂移、排序错误、编码或时间差，也不是 Python tuple/list 直接比较。与 Story 2.3 同属表示层误报。只将账本校验改为两个有序集合的严格二元字符串字段比较，保留前置和后置挡板。离线回放接受实际 19 条，将 app、name、顺序、条数和额外字段分别造出差异，五种均被拒绝。 [Story 2.3 已验证恢复](story-2-3-formal-recovery.md) · [本次入口](run-story-3-1-minimal-formal.ps1)

## 正式只读事实和安全续跑

- 原 PostgreSQL 日志确认 `127.0.0.1:5433/lab_booking`、`lab_booking_app`、17.12、只读 Repeatable Read。两张表所有者为 `lab_booking_migrator`，运行角色无两表的表级业务权限。设备 7 列、历史 12 列及已有运行权利读回成功。`equipment_equipment.status` 的 UPDATE 为 `false`，`audit_operationhistory.equipment_id` 的 SELECT 为 `false`（INSERT 已有）；原批无 GRANT/COMMIT 证迹，且执行路径在授权之前停止。此结论只对应当时的实际读回，不推断后来没有经过其他窗口改变权限。
- 已归档公式比较所需的业务快照计数依次为预约 2、设备 2、历史投影 1、账号安全投影 3，均有原始 SHA-256；未有该批后置快照，不能宣称首批正式烟测通过。原档没有列类型或约束定义。恢复只读阶段补采 12 张 public 表及设备、设备操作历史、迁移表的列和约束目录，校验 `status`、历史关联列、两项 CHECK 与实际外键，并比较本次恢复前后的目录及业务指纹。该查询不是迁移。
- 已在无数据库 `-PrepareOnly` 检查 PowerShell、生成适配和 Node 语法。当前沙箱无法打开保护的 pgpass，未连接现场库、未申请扩大访问、未进行授权。本机正常 PowerShell 会先做**新鲜只读核对**，保留前后样本和指纹。若两列已存在，不启动授权阶段；若一列或两列仍缺，只按 D-066 补真实差集；所有者、账本、目录、ACL 或实测差集不符时停止，不运行 `migrate`。授权 SQL 本身再次检查实时差集，只允许指定两列，无表级或转授。
- 延用既有 Windows UTF-8/原生诊断日志、分离 stdout/stderr 和原生退出码，活动就绪日志以共享读取，退出后再散列；每次使用新时间戳和 GUID 目录。Chrome 使用已核验的 venv 父子进程、就绪 PID/监听/指纹和独立 profile，精确守卫获准的设备详情、确认及历史。只允许登录/退出技术 POST，不发设备状态或预约 POST，不打开预约筛选。越界的设备/预约路由也会留拒绝证据，不能静默通过最终对账。无可用现存样本时不造数据。只有普通 PowerShell 实跑后才可下现场结论。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-story-3-1-minimal-formal.ps1'
```

核对新目录的 `formal-receipt.json`、阶段退出码、ACL 差集、前后快照、守卫/Chrome 文档事件及 `STORY31_FORMAL_SMOKE_OK`，不覆盖旧档。D-066、Sprint 8/5、实验 A 已封账值与观察截止不变。未修改业务源码、未复跑 172 项 Django／45 组探针／历史 NFR-001、未标 `done`、未暂存或提交推送。按课程基线落实 PPT 第 20～39 页适用要求。最新截止日期为 **2026-12-02**，其余验收仍保留。完整、专业的全系统 UI 优化留在 Story 3.1 当前阻塞解除后的既定交付阶段，本轮不提前实施。 [课程基线](../../docs/course-requirements.md) · [Sprint 状态](sprint-status.yaml)
