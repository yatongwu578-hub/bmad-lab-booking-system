# 全项目最终验收记录草稿 · 69321fd

**Sprint 2 整体验收已通过，全项目最终验收仍待负责人确认。** 2026-12-01（北京时间），组长吴亚彤核对 Sprint 2 的 5 条 Story 验收记录、三名组员统一确认的复盘定稿及候选的三项技术证据后，确认 Sprint 2 整体验收通过，同意进入最终交付收尾。本次不代表全项目最终验收通过。以下技术结论的实测范围仍限原机，D-069 仍只适用于 UI 专项。 [Sprint 2 验收记录](../_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) · [D-070](../decision-log.md#d-070-2026-12-01-负责人确认-sprint-2-整体验收通过)

候选提交为 `69321fdefe7a109dd15e15f2e7ec9bbdab0bba66`。已执行批次绑定该候选的活跃源码和本机隔离库 `127.0.0.1:5433/test_lab_booking`，不包含正式业务库上的操作。本次仅汇总，不重跑测试、不修改业务源码或历史记录。 [候选 Git 提交](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66)

| 验收项 | 本机技术结论 | 可复核证据 |
| --- | --- | --- |
| 最终集成 | **通过。** 13 条 Story、18 条正式 FR 均有路径映射。候选实跑 Django **12/12**，三角色桌面／窄屏 Chrome **73 项带文档响应的走查、81 条 HTTP 回执**，另有一项独立键盘筛选记录。覆盖登录、设备、申请和冲突、占用、本人与管理查询、批准／拒绝／取消、设备状态与历史。历史 **172/172** 不算本轮结果。 | [集成与具体映射](final-integration-and-nfr-evidence-69321fd.md) · [Chrome 脱敏回执](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/chrome.jsonl) · [批次归档](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/archive.sha256) |
| NFR-001 并发一致性 | **满足正式技术阈值，以可绑定历史实测复用。** 20 个独立请求 × 10 轮，每轮恰好 1 个成功、19 个明确冲突、1 条有效待审占用，零无应答、无重叠有效占用。后续状态竞争和 FR-018 边界证据分列；相关锁、事务、约束及依赖经对账未受候选 UI 修改影响，未重跑。不是性能或延迟结论。 | [原有标准竞争证据](../_bmad-output/implementation-artifacts/story-2-1-recheck-2ee949f8d8014388a2d9792c86a4978c/story-2-1-run-20261126-173610-155-37026c15/nfr001-standard.jsonl) · [逐轮数据与版本绑定](../_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json) |
| NFR-002 权限隔离 | **175/175（100%），失败 0、适用项缺证 0。** 163 例复用、12 例 NFR-002 收尾实测。按角色／会话、路由、方法、对象和授权阶段去重，均满足拒绝、无泄露、业务与有效占用未改变。合法对照、CSRF、格式与方法检查分列。教师有效 CSRF 的拒绝为业务 403，停用管理员两个有效 CSRF POST 为身份守卫 302，均不是 CSRF 403。 | [收尾报告及三批脱敏回执](final-nfr-002-closeout-69321fd.md) · [19 路由逐例台账](final-nfr-002-case-ledger-69321fd.md) · [统计／散列回执](../_bmad-output/implementation-artifacts/nfr002-closeout-reconciliation.receipt.json) · [教师拒绝脱敏回执](../_bmad-output/implementation-artifacts/final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/permissions.jsonl) |

## 尚待填入的实证

| 项目 | 当前状态 | 下一步 |
| --- | --- | --- |
| 交付版按 README 启动 | **Windows 长路径克隆修正已推送，独立首次部署仍未实测。** `24093f9` 已通过独立克隆核对，[启动脚本](setup-windows.ps1)已在 GitHub `main`，但不在已测业务候选 `69321fd` 的 Git 树中。[已有 Connect 回执](team/final-delivery-evidence-notes-69321fd.md#已有-connect-回执)仅证明原机 `GET /login/` 为 HTTP 200。 | 用独立 Windows 环境从干净克隆完成 Prepare、Serve、Connect 和三角色登录，保存交付提交及脱敏回执。 |
| 三人回顾与开放事项 | **复盘已定稿。** 2026-12-01 三名组员统一确认 Sprint 2 复盘结论。未新增认领行动。 [统一确认记录](../retrospective.md#三名成员统一确认与历史反馈) | 开放事项与已登记行动维持原编号、处置及状态，后续变化以实际决定为准。 |
| 演示与提交包 | [Word 项目说明](../readMe.docx)、实验 A 证据及交付文档已入库。负责人确认的[正式演示录屏](demo/实验室设备预约管理系统-演示视.mp4)随仓库交付，下载入口见 [README](../README.md#项目交付材料)。 [逐项交付清单](final-delivery-manifest-69321fd.md#已发布的交付文档与剩余事项) | 最终截止日期为 2026 年 12 月 12 日，具体时刻与提交入口仍待确认，只交唯一 GitHub 项目链接。 |
| 全项目最终验收决定 | **待负责人另行确认。** Sprint 2 的通过和 D-069 的 UI 专项签收均不代替全项目签收。 | 负责人依据本机实证、交付版实际启动回执、开放事项及 [课程基线](course-requirements.md) 记录实际决定。 |

从干净克隆启动的操作说明见 [README](../README.md#windows-本地运行)。操作说明不计作实际执行证据。

已有的课程追溯继续使用 [FR → ADR → Story／AC → Test](project-traceability.md)。本草稿不改变需求、Sprint 状态、实验度量或延期台账。
