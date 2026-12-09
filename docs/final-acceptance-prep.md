# 项目验收与课程要求核对

两轮 Sprint 是同一实验室设备预约管理系统的两轮迭代，范围为 **8／5 条 Story**，均按原口径验收。下列入口区分 Story 验收、技术实测、历史意见与课程交付。

| Sprint 2 范围 | 当前状态及可交验的证据 |
| --- | --- |
| 2.4 本人取消 | 已验收。本人边界、释放、原因及实际交错/故障见 [2.4 最终验收](../_bmad-output/implementation-artifacts/story-2-4-final-acceptance.md)。 |
| 2.6 / 2.7 管理员审理 | 已验收，D-060；两组实验保留独立代码评审前保存的初次实现结果（S0）、独立首评（R1）、整改、复核与联合验证证据；正式仅安全终态详情，正向及故障由隔离承担。 [联合验收](../_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) |
| 2.8 管理员取消 | 已验收，D-064；正式不进行写入，复杂条件由隔离承担。 [2.8 最终验收](../_bmad-output/implementation-artifacts/story-2-8-final-acceptance.md) |
| 3.1 设备状态 | 已最终验收，13 条 Story、3 个 Epic 均为 `done`。D-066 六项延期不销账。 [3.1 最终验收](../_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) |

## 项目验收证据

- [Sprint 1 整体验收](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md)记录 8 条 Story 的验收及实际收尾日期。[Sprint 2 整体验收](../_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md)记录负责人于 2026-12-01 确认 5 条 Story 所属 Sprint 整体通过的决定（[D-070](../decision-log.md#d-070-2026-12-01-负责人确认-sprint-2-整体验收通过)）。
- [UI 专项验收](ui-optimization-handoff.md)保留 D-069 的实际范围。三项独立复核阻塞关闭，两项 P3 非阻塞延期维持原记录。[集成测试与两项 NFR](final-acceptance-draft-69321fd.md#实际验证范围)按各自的证据范围引用，不等同于全项目人工验收。
- 三名组员于 2026-12-01 [共同确认复盘定稿](../retrospective.md#三名成员统一确认与历史反馈)。实验 A 已按原口径封账，交付材料及运行入口见[正式清单](final-delivery-manifest-69321fd.md)和 [README](../README.md#windows-本地运行)。
- [周何馨署名的 2026-12-02 质量复核](team/sprint-planning-quality-review2.md)针对当时的 `e282656` 快照。其关于第二台 Windows 复现及签收的意见保留为历史内部建议，并非新增课程要求。现行依据见[课程基线](course-requirements.md)与[技术验证范围](final-acceptance-draft-69321fd.md#实际验证范围)，不把建议记为已执行，也不改写原 `CONCERNS` 结论。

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
| 31～33 | 三人真实分工、选题及十类产物见[交付核查](final-delivery-audit-69321fd.md)。正式录屏随仓库交付，根目录 README、decision-log 与 retrospective 均在。 |
| 35、38 | 11-05 最新通知取消实验 B 与教师分阶段验收，不取消内部质量门槛。不虚构变更，不给旧实验评分自分配分数。老师确认最终截止日期为 2026 年 12 月 12 日，具体时刻与入口按老师指示。 |
| 36、37、39 | [D-001～D-070](../decision-log.md) 保存真实人类判断，D-001/002/004/005/007 可供抽核实质修改及后验证据，条目计数不代替质量核对。FR-017、FR-018 可抽查到原始 Test，README 公开 AI 使用、真实 Git 历史、未完事项及证据局限。 |

[Sprint 1 已验收及回顾](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 计划](../_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 实况](../_bmad-output/implementation-artifacts/sprint-status.yaml) · [2.8 Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40)
