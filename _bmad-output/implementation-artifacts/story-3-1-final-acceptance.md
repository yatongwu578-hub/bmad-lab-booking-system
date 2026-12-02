# Story 3.1 最终验收 · 2026-11-30

**`done`。** 负责人报告已在原机执行定向恢复，并明确授权在证据满足 D-066 与冻结验收条件后关闭、提交和推送。本轮复算证据后执行 [D-067](../../decision-log.md#d-067-2026-11-30-负责人授权按证据关闭-story-31)。不代签其他组员，也不等同于 Sprint 2 回顾或全项目验收。[实施规格](spec-3-1-equipment-status.md) · [Sprint 实况](sprint-status.yaml) · [FR 追溯](../../docs/project-traceability.md)

## 正式运行与闭环

原件只在原机 `F:/softwork/outputs/` 下保留。仓库保存不含正式业务数据或凭据的回执摘要及指纹。不同批次的失败和成功不能互换。

| 批次 | 清单复算 | 实际结果 |
| --- | --- | --- |
| `story-3-1-formal-20261130-184701-695-32bf9f6b` | 14 项，`952A72AA00EB779818C5BE92751C1358375588AF2D54A8F7CD56372259859C34` | 首批外层退出 `1`，PowerShell 数组 JSON 外层表示差异误报迁移漂移，未授权。 [逐条迁移核对](story-3-1-formal-recovery.md) |
| `story-3-1-formal-20261130-190001-778-25093cdc` | 60 项，`4C2B4DECA8104A36AEEA3514EDB98376A5F0F7983B3C3E986ED0EF3A34733CCC` | 迁移校验通过。授权原生退出 `0`，唯一标记 `STORY31_FORMAL_GRANT_COMMITTED`。匿名、学生、教师 Chrome 原生退出均为 `0`。管理员已通过登录及身份断言，设备详情首次导航未发出对应 HTTP 请求，`Page.navigate` 回执超时，原生退出 `1`，外层失败。 [原始失败定位](story-3-1-formal-cdp-recovery.md) |
| `story-3-1-formal-20261130-223035-375-8d32a30e` | 37 项，`0CBE5DEA8F8E8B6DF277F0AD3AD55DDF0029CE73F08E249224CF06EB70A5F80C` | `batch-marker.txt` 唯一成功标记 `STORY31_FORMAL_SMOKE_OK`。`formal-receipt.json` 确认 `status=pass`，完成于北京时间 22:30:54，原件 SHA-256 `345A2C98D3B768A7F6A7E2F8DF043E0B364AD9656AFD9E62B484D19ED92517C5`。7 个原生阶段均退出 `0`，各自 stdout/stderr 的长度与 SHA-256 逐项一致。外层独立 `$LASTEXITCODE` 未在原档另存，不将阶段原生回执冒称为外层回执。 |

- **迁移、结构和最小权限。** 19 条既有迁移一一对应，无新增迁移。正式前后 ACL 以 `lab_booking_app` 在只读 Repeatable Read 独立回查，与上一批授权后结果一致。仅上一批实际补了 `public.equipment_equipment.UPDATE(status)` 与 `public.audit_operationhistory.SELECT(equipment_id)`，无表级新增权限或转授权。恢复批 `columns_added=0`，无 `grant.native.json`，正式授权没有重放。
- **覆盖和保护。** 匿名 4、学生 8、教师 8 条完整证据来自上一批。恢复新增管理员 10 条真实文档请求，CDP 和守卫的 method/path/query SHA-256/status 逐条配对，保留覆盖共 30 条。原超时批管理员的 3 条不重复计入。5 项管理员 DOM 断言覆盖身份、设备详情及受影响预约筛选链接（只查看链接，不打开）、状态确认、放弃返回和空历史。非空历史没有正式样本，按 D-066 不造样，隔离独立复验承担该分支。未发送设备状态或预约业务 POST，登录和退出的技术会话 POST 不计为业务写。预约、设备、历史、账号安全投影及历史设备关联散列前后一致，仅快照采集时间不同。恢复服务守卫有 `ready`/`stop`，进程归属的 8 项检查均通过，服务原生退出 `0`。

## 独立验收、完成范围和下一步

- [独立评审](story-3-1-independent-code-review.md)无阻塞。D-066 批准的六项[延期](deferred-work.md)仍开放。[原机独立复验](story-3-1-independent-run-result.md)及其 44 项归档复核支持 AC-1～8、T-01～04，Django 172 项中 **171 通过、0 失败、1 项既有可选 Chrome 检查跳过**，13 项新增全过。PostgreSQL/HTTP 45/45，真实 HTTP 权限拒绝 50/50。原两次隔离失败、六项定向恢复与完整独立复验共四批，清单 36／42／32／44 项已逐项复算。独立批 24 个源输入前后清单相同，收尾文档更新前再次比对工作区全部匹配。没有重跑测试。
- [Sprint 计划](../planning-artifacts/sprint-plan.md)仍为 8/5。对照 [13 条正式 Story](../planning-artifacts/epics.md)和 [Sprint 实况](sprint-status.yaml)，Epic 1 的 1.1～1.4、Epic 2 的 2.1～2.8、Epic 3 的 3.1 全部 `done`，三 Epic 均满足全部所属 Story 完成标准。未改写既有 Story 判定或把可选 Epic 回顾标记为完成。未改 2.6／2.7 实现，实验 A 已封账五项指标不重算。
- 后续按[全系统 UI 交接](../../docs/ui-optimization-handoff.md)及[项目收尾清单](../../docs/final-acceptance-prep.md)执行。项目级本机集成、NFR-001 版本绑定及 NFR-002 补证见 [验收记录草稿](../../docs/final-acceptance-draft-69321fd.md)，操作入口见 [README](../../README.md#windows-本地运行)。实验 A 交付分析、Sprint 2 团队回顾、`retrospective.md`、最终 AI 使用声明和约 10 分钟录屏均保留。课程截止 **2026-12-02**。
