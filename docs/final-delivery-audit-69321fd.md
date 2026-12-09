# 最终课程交付核查说明

本说明依据《BMAD讲义+作业》正文、讲者备注及[教师补充通知与课程基线](course-requirements.md)。11-05 通知取消实验 B 和 M1～M4 教师阶段验收，同一系统的两个 Sprint 与实验 A 仍保留。老师确认最终截止日期为 **2026 年 12 月 12 日**。[课程要求与对应证据](final-acceptance-prep.md#课程要求适用性核对)

系统源码、测试、课程产物、Word 项目说明和正式录屏均已发布至公开 GitHub `main`。两轮 Sprint 的 8 条与 5 条 Story 均已验收。`69321fd` 是技术验证对应的源码提交，不是另一个系统。各提交用途见[项目交付文件清单](final-delivery-manifest-69321fd.md#版本与证据追溯)。

## 第 33 页十类产物

| # | 产物和文件 | 核查结果 |
| --- | --- | --- |
| 1 | [产品简报](../_bmad-output/planning-artifacts/product-brief.md) | 有问题、用户、可测目标和不做范围。目标不冒充实测。 |
| 2 | [PRD](../_bmad-output/planning-artifacts/PRD.md) | 18 条编号 FR、2 条可测量 NFR，范围和预约边界明确。 |
| 3 | [架构及 ADR](../_bmad-output/planning-artifacts/architecture.md#4-adr记录架构已正式审核并定稿延期实现细节见第7节) | ADR-001～008 各有被否决的备选及理由，原实施就绪 CONCERNS 和处置保留。 |
| 4 | [Epic、Story 和编号 AC](../_bmad-output/planning-artifacts/epics.md) | 3 个 Epic、13 条 Story，有正常、拒绝、状态、时间和并发等可检验 AC。 |
| 5 | [project-context.md](../_bmad-output/planning-artifacts/project-context.md) | 定稿已入库，含技术栈及 PC-001～014 共 14 条开发规则。定稿时的提交状态和后续落实见[规划基线与交付落实](final-acceptance-prep.md#规划基线与交付落实)。 |
| 6 | [sprint-status.yaml](../_bmad-output/implementation-artifacts/sprint-status.yaml) | 13 条 Story 和 3 个 Epic 均为 done。历史保留初始与中间流转，Retro 行动仍开放。 |
| 7 | [源码与测试入口](project-traceability.md) · [技术验证记录](final-acceptance-draft-69321fd.md#实际验证范围) | 源码、测试和两项 NFR 证据已入库，评审运行步骤见 [README](../README.md#windows-本地运行)。 |
| 8 | [根目录决策日志](../decision-log.md) | D-001～D-070 供核对。[结项追溯补注](../decision-log.md#结项追溯补注2026-12-09)区分五项实质修改、后续技术取舍和单纯流程批准，不把 D-006 的定稿确认计作实质修改。 |
| 9 | [根目录复盘](../retrospective.md) · [实验 A 封账](team/experiment-a-implementation-evidence.md) | 两轮 Sprint 回顾、五项度量、比较结论和局限均有记录。复盘和实验 A 的补充证据已随 `3f43f5f` 推送。三人原确认、封账值和行动状态不变。 |
| 10 | [README](../README.md#项目交付材料) 与[正式演示录屏](demo/实验室设备预约管理系统-演示视.mp4) | README 提供启动、分工、AI 使用和视频下载入口。正式录屏为 10 分钟、中文字幕、无音轨。另按教师新增要求，根目录提供[Word 说明](../readMe.docx)，正文以负责人确认的 `e5db931` 为基础，第三章同步最终项目结构。 |

## 评阅者可抽查的证据

- **Sprint 与 Git。** Sprint 1 为八条，2026-11-27 完成验收（D-053）；Sprint 2 为五条，最后一条 3.1 于 11-30 验收，12-01 整体通过（D-070）。原独立评审、逐 Story 处置和验收沿各轮索引查阅。Git 可从初始状态 `779d9a5`、Story 1.1 中间提交 `dd2ec5c`／`40808cf` 到 `2333c05`，以及两轮后续增量抽查状态演进。 [Sprint 1](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 2](../_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) · [Git 状态历史](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commits/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66/_bmad-output/implementation-artifacts/sprint-status.yaml)
- **人机决策。** 数量门槛可核对 D-001～D-015 的触发、建议、判断、结果和后验，并从后续评审及验收记录核对闭环。五个实质修改示例依次为纠正痛点分类、恢复未来日期预约、补规模并改度量、重构简报正文、把单纯人工收尾改为按需失效。没有记录的理由或原始会话 URL 不补造。 [决策日志](../decision-log.md) · [脱敏会话索引](team/final-delivery-evidence-notes-69321fd.md)
- **两条追溯链。** FR-017（设备状态）→ ADR-003/006 → Story 3.1 AC-5/6/7 → 两种设备不可用状态与提交／批准的双序实测。FR-018（按需失效）→ ADR-004/005/006 → 2.2 AC-2/7、2.8 AC-4/8、3.1 AC-6/7/8 → 授权候选固定、真实跨越开始边界、回滚及历史。 [可点击的 AC、测试及原始回执](project-traceability.md)
- **两项 NFR。** NFR-001 复用原 20×10 竞争实测，每轮 1 成功、19 冲突、1 条有效待审，无无应答、无重叠占用，经源码对账绑定 `69321fd`，不是性能指标。NFR-002 为 175/175，163 项复用、12 项收尾实测，适用项缺证 0，合法对照与 CSRF 等分列。 [NFR-001 原件与版本对账](final-integration-and-nfr-evidence-69321fd.md#nfr-001--技术阈值满足历史实测可绑定) · [NFR-002 逐例台账](final-nfr-002-case-ledger-69321fd.md)
- **实验 A。** X 用完整 BMAD 规划实现管理员批准预约，Y 在独立开发会话中仅依据一句需求实现拒绝预约。两组由同一人同日使用同一宿主和模型操作，分别保存独立代码评审前的初次实现结果（S0），并在独立会话中按统一标准首评，补证步骤不完全相同。每组 1 条 Story，X/Y 的独立会话数 3/3、首评通过率 0%/0%、项目规则违反 0/2、ADR 偏离 0/2、done 后返工 0/0。差异集中在锁后判时和业务拒绝边界。Y 原开发会话在保存 S0 后、独立首评启动前接触 X 材料，未发现 X 的评审结论直接进入 Y 独立首评。整改继续沿用该开发会话，加上样本小且非随机，结果的归因有限。12 条 Story 情景值为 0／0／24／24／0，两类问题可能重叠，不等于实测收益或节省工时。 [封账、三问与原件索引](team/experiment-a-implementation-evidence.md)

## 课程提交方式

课程截止日期为 **2026 年 12 月 12 日**，只提交[唯一公开 GitHub 仓库链接](https://github.com/yatongwu578-hub/bmad-lab-booking-system)，具体时刻和入口以老师通知为准。[团队成员与分工](../README.md#课程交付与团队) · [AI 使用声明](../README.md#ai-使用声明) · [课程基线](course-requirements.md)
