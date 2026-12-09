# Sprint 2 与全项目最终验收准备

本页始于 2026-11-30（北京时间），在 2026-12-08 的核查基础上同步正式录屏交付状态。本页是验收包和缺口清单，不代替正式运行或负责人最后确认。两轮 Story 为 **8/5**，不重排。

| Sprint 2 范围 | 当前状态及可交验的证据 |
| --- | --- |
| 2.4 本人取消 | 已验收。本人边界、释放、原因及实际交错/故障见 [2.4 最终验收](../_bmad-output/implementation-artifacts/story-2-4-final-acceptance.md)。 |
| 2.6 / 2.7 管理员审理 | 已验收，D-060；两组实验保留独立代码评审前保存的初次实现结果（S0）、独立首评（R1）、整改、复核与联合验证证据；正式仅安全终态详情，正向及故障由隔离承担。 [联合验收](../_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) |
| 2.8 管理员取消 | 已验收，D-064；正式不进行写入，复杂条件由隔离承担。 [2.8 最终验收](../_bmad-output/implementation-artifacts/story-2-8-final-acceptance.md) |
| 3.1 设备状态 | 已最终验收，13 条 Story、3 个 Epic 均为 `done`。D-066 六项延期不销账。 [3.1 最终验收](../_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) |

## 收尾顺序

1. [全系统 UI 优化](ui-optimization-handoff.md) 已于 2026-12-01 通过负责人最终人工验收，仅限 UI。三项独立复核阻塞关闭，两项 P3 非阻塞延期。发布候选已完成本机桌面和移动尺寸三角色集成验证。原机不重放历史正式授权或正式冒烟。 [UI 验收证据](../_bmad-output/implementation-artifacts/ui-independent-review-handoff.md) · [本机集成报告](final-integration-and-nfr-evidence-69321fd.md)
2. [FR/ADR/Story/AC/Test](project-traceability.md) 可追溯 18 条 FR。NFR-001 历史 20×10 与相关核心源码已绑定；NFR-002 逐例去重后 175/175，163 例复用，12 例收尾实测。三项技术结论不替代负责人决定。 [最终验收草稿](final-acceptance-draft-69321fd.md) · [权限逐例台账](final-nfr-002-case-ledger-69321fd.md)
3. [README](../README.md#windows-本地运行) 提供新环境从克隆到三角色操作及已有环境启动的路径。演示使用本机合成数据，覆盖运行、风险分支、两次迭代、真实人类取舍，以及实验 A 指标和局限，不录密钥、Cookie 或个人信息。不把操作说明当成实测记录。
4. 公开 GitHub `main` 已包含负责人确认的 [Word 项目说明](../readMe.docx)、实验 A 补充证据及交付文档（`3f43f5f`），README 长路径修正后已用 `24093f9` 验证干净克隆。启动脚本已入库，但不属于实测业务候选 `69321fd`。仍需在独立 Windows 环境按 README 走完首次配置、启动、Connect 和三角色登录并留脱敏回执，不用原机结果或克隆成功代替。 [交付版本与文件清单](final-delivery-manifest-69321fd.md#已发布的交付文档与剩余事项)
5. 负责人已按 [D-070](../decision-log.md#d-070-2026-12-01-负责人确认-sprint-2-整体验收通过) 确认 Sprint 2 整体验收通过。全项目验收仍待负责人另作决定。根目录 [复盘](../retrospective.md#三名成员统一确认与历史反馈) 已于 2026-12-01 获三名组员统一确认并定稿。实验 A 封账、开放延期和行动状态不变。负责人确认的[正式演示录屏](demo/实验室设备预约管理系统-演示视.mp4)随仓库交付，下载入口见 [README](../README.md#项目交付材料)。最终只交唯一 GitHub 项目链接，**截止 2026 年 12 月 12 日**，具体时刻及提交入口待负责人核实。

<a name="课程第-2039-页适用性核对"></a>

## 课程要求适用性核对

本轮未取得课件原件，以下依据 [课程基线](course-requirements.md)、已有团队审核及负责人转述的第 12 页讲者备注，不声明逐页核验正文或讲者备注，不推断未取得的条款。

| 区间／重点 | 当前证据与待办 |
| --- | --- |
| 12、14、15 | 第 12 页讲者备注要求说明规划深度与理由，见[规划深度选择](../retrospective.md#规划深度选择与依据)。可检验的验收标准、架构先行与实施证据见[课程基线](course-requirements.md)和[需求追踪](project-traceability.md)，本轮未核验第 15 页原文。 |
| 20～24 | 核对四阶段顺序和工作流会话，保留实际续接记录。PRD 18 FR、2 NFR 可查，追溯链见矩阵。20、22 原页无法直接确认。 |
| 25、26 | 3 Epic、13 Story、103 条编号 AC 是正式规划的可验收拆分；8 条 ADR 含被否决备选及理由，project-context 14 条具体规则。保留实施就绪 CONCERNS 和负责人继续的实际决定，不改写为无顾虑。 |
| 27、28 | 两轮真实 Story 状态、独立评审、自测/独立/正式回执分开。3.1 有实施、送审、独立接受及正式恢复链，不把完成状态当作回顾已经举行。28 原页无法直接确认。 |
| 29、30、34 | 实验 A 已按原 C 封账。方法、五项度量及整改阶段的对照边界见[正式证据索引](team/experiment-a-implementation-evidence.md)，结题问题见[复盘](../retrospective.md#实验-a-封账分析)。30 原页无法直接确认。 |
| 31～33 | 三人真实分工、选题及十类产物见[交付核查](final-delivery-audit-69321fd.md)。正式录屏随仓库交付，不代替独立环境启动实证。根目录 README、decision-log 与 retrospective 均在。 |
| 35、38 | 11-05 最新通知取消实验 B 与教师分阶段验收，不取消内部质量门槛。不虚构变更，不给旧实验评分自分配分数。老师确认最终截止日期为 2026 年 12 月 12 日，具体时刻与入口按老师指示。 |
| 36、37、39 | [D-001～D-070](../decision-log.md) 保存真实人类判断，D-001/002/004/005/007 可供抽核实质修改及后验证据，条目计数不代替质量核对。FR-017、FR-018 可抽查到原始 Test，README 公开 AI 使用、真实 Git 历史、未完事项及证据局限。 |

[Sprint 1 已验收及回顾](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 计划](../_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 实况](../_bmad-output/implementation-artifacts/sprint-status.yaml) · [2.8 Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40)
