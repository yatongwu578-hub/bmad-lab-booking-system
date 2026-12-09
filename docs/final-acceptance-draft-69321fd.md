# 实验室设备预约管理系统技术验证记录

本文汇总已经执行的功能、集成测试和非功能需求验证。技术结果、两轮 Sprint 验收与 D-069 的 UI 专项确认各按实际范围记录，不等同于全项目人工验收。 [两轮 Sprint 验收与课程核对](final-acceptance-prep.md)

## 实际验证范围

技术验证对应源码提交 [`69321fdefe7a109dd15e15f2e7ec9bbdab0bba66`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66)。已执行的验证在开发机 Windows 11 上进行，使用 Python 3.13.17、Django 5.2.19、PostgreSQL 17.12 和本机隔离测试库，不包含正式业务库操作。下表区分集成实测、按源码对账复用的历史并发证据，以及权限收尾实测。 [运行环境与原始回执](final-integration-and-nfr-evidence-69321fd.md#待验源码与本轮范围)

[README](../README.md#windows-本地运行)提供 Windows 配置、数据库初始化、服务启动及三类角色登录步骤。`24093f9` 的证据覆盖长路径修正后的克隆，[原机 Connect 回执](team/final-delivery-evidence-notes-69321fd.md#已有-connect-回执)覆盖登录页 HTTP 200。现行首次配置脚本未纳入原测试批次，现有结果不覆盖从全新环境首次配置到三角色登录的完整流程。

| 验收项 | 本机技术结论 | 可复核证据 |
| --- | --- | --- |
| 项目集成 | **通过。** 13 条 Story、18 条正式 FR 均有路径映射。该源码提交的 Django 定向测试 **12/12**，三角色桌面／窄屏 Chrome **73 项带文档响应的走查、81 条 HTTP 回执**，另有一项独立键盘筛选记录。覆盖登录、设备、申请和冲突、占用、本人与管理查询、批准／拒绝／取消、设备状态与历史。历史 **172/172** 属于另一历史回归批次，未合并计数。 | [集成与具体映射](final-integration-and-nfr-evidence-69321fd.md) · [Chrome 脱敏回执](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/chrome.jsonl) · [批次归档](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/archive.sha256) |
| NFR-001 并发一致性 | **满足正式技术阈值，以可绑定历史实测复用。** 20 个独立请求 × 10 轮，每轮恰好 1 个成功、19 个明确冲突、1 条有效待审占用，零无应答、无重叠有效占用。后续状态竞争和 FR-018 边界证据分列；相关锁、事务、约束及依赖经对账未受 UI 修改影响，未重跑。不是性能或延迟结论。 | [原有标准竞争证据](../_bmad-output/implementation-artifacts/story-2-1-recheck-2ee949f8d8014388a2d9792c86a4978c/story-2-1-run-20261126-173610-155-37026c15/nfr001-standard.jsonl) · [逐轮数据与版本绑定](../_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json) |
| NFR-002 权限隔离 | **175/175（100%），失败 0、适用项缺证 0。** 163 例复用、12 例 NFR-002 收尾实测。按角色／会话、路由、方法、对象和授权阶段去重，均满足拒绝、无泄露、业务与有效占用未改变。合法对照、CSRF、格式与方法检查分列。教师有效 CSRF 的拒绝为业务 403，停用管理员两个有效 CSRF POST 为身份守卫 302，均不是 CSRF 403。 | [收尾报告及三批脱敏回执](final-nfr-002-closeout-69321fd.md) · [19 路由逐例台账](final-nfr-002-case-ledger-69321fd.md) · [统计／散列回执](../_bmad-output/implementation-artifacts/nfr002-closeout-reconciliation.receipt.json) · [教师拒绝脱敏回执](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/permissions.jsonl) |

[FR → ADR → Story／AC → Test](project-traceability.md) · [课程交付文件及其用途](final-delivery-manifest-69321fd.md)
