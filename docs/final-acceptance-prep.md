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

## 规划基线与交付落实

规划文件保留定稿、规则制定和 Story 设计各阶段的原文。下表用后续提交、决策和验收区分当时状态与最终落实，不把历史措辞读作现行待办。两轮 Sprint 交付同一系统，规划中的「首版」指本次课程交付范围，不代表另有下一版。

| 规划原件 | 最终落实及证据 |
| --- | --- |
| [Project Context 第 1、4、5 节](../_bmad-output/planning-artifacts/project-context.md) | 第 8、15 行的「未提交或推送」指正式批准时点，随后已随 [`c65f93e`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/c65f93ed8ace3eb2f194f5eca787366bc09d58da) 定稿入库。PC-008 的 Admin 入口范围及 R-05 取舍保留原文，最终入口见[实际路由](../lab_booking/urls.py)。有关环境、迁移或验证的未完成表述按当时节点理解，实际范围见[技术验证记录](final-acceptance-draft-69321fd.md#实际验证范围)。 |
| [PRD](../_bmad-output/planning-artifacts/PRD.md) | 18 条 FR 与 2 条 NFR 保留正式编号和范围。「首版」所述不做项仍不属于本次交付，需求到代码与测试见[项目追踪表](project-traceability.md)。 |
| [架构与 ADR](../_bmad-output/planning-artifacts/architecture.md) | 架构定稿时的待确认项保留。后续显式 Read Committed 见 [D-024](../decision-log.md#d-024-2026-11-25-负责人批准显式-read-committed)，R-04 历史关联约束及取证见 [Story 2.1 验收](../_bmad-output/implementation-artifacts/story-2-1-final-acceptance.md)。 |
| [Epic 与 Story 设计](../_bmad-output/planning-artifacts/epics.md) | `draft` 是故事设计阶段口径。最终状态以 [Sprint 实况](../_bmad-output/implementation-artifacts/sprint-status.yaml)及两轮验收为准。保留作为验收基线的原始文字及[历史输入散列](../_bmad-output/implementation-artifacts/story-2-1-independent-verification/reviewed-inputs.sha256)，不单独改写引用或复制的规则、需求和 AC。 |

<a name="课程第-2039-页适用性核对"></a>

## 课程要求适用性核对

依据《BMAD讲义+作业》41 页正文、讲者备注及[教师补充通知与课程基线](course-requirements.md)。

| 课程要求 | 对应证据 |
| --- | --- |
| 第 12 页备注的规划深度与选档理由，第 14、15 页的可检验 AC 与项目规则 | [规划深度选择及依据](../retrospective.md#规划深度选择与依据)说明完整方案设计的取舍。[正式故事拆分](../_bmad-output/planning-artifacts/epics.md)有 103 条编号 AC，[项目规则](../_bmad-output/planning-artifacts/project-context.md)有 14 条，实际拦截例见复盘。 |
| 第 21、25～27、39 页的会话纪律、架构先行、就绪检查和独立评审 | [实施就绪记录](../_bmad-output/planning-artifacts/implementation-readiness.md)保留 `CONCERNS` 和实际处置。[Sprint 状态](../_bmad-output/implementation-artifacts/sprint-status.yaml)可查状态流转，[Story 3.1 验收](../_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md)区分开发、自测、独立评审和正式验证。 |
| 第 29 页的五项度量与三项复盘问题、第 34 页的实验 A | [实验 A 证据](team/experiment-a-implementation-evidence.md)保留对照条件、口径、数据与偏差。[复盘](../retrospective.md#实验-a-封账分析)分析净收益得以判断的边界、结论反转条件、拦截规则、差异来源与 12 个故事的推演。 |
| 第 32、33 页的选题及十类产物、第 36 页的决策记录 | [交付核查](final-delivery-audit-69321fd.md)涵盖数量、位置、启动入口和两项 NFR 实证。[决策日志](../decision-log.md)保留触发、建议、人工判断及依据、结果和后验，D-001／002／004／005／007 可抽核实质修改。 |
| 第 37 页的评分关注及第 39 页的 AI 使用声明 | 判断质量重于条目数量。可从 FR-017 和 FR-018 [追到 ADR、Story 与实际测试](project-traceability.md)。[README AI 声明](../README.md#ai-使用声明)与[脱敏会话证据索引](team/final-delivery-evidence-notes-69321fd.md)区分公开证据和本机原件。第 17、37 页的 bmb 为可选加分，第 40 页的参考阅读为建议。 |
| 第 28、33、35、37、38 页涉及实验 B 与教师阶段验收的原口径 | 按补充通知，实验 B 及 M1～M4 教师阶段验收已取消，不自行重新分配原实验分值。保留两轮 Sprint、实验 A 与内部就绪检查。截止日期为 2026 年 12 月 12 日，只交唯一公开仓库链接。 |

[Sprint 1 已验收及回顾](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 计划](../_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 实况](../_bmad-output/implementation-artifacts/sprint-status.yaml) · [2.8 Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40)
