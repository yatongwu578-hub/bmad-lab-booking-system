# 最终交付核查 · 69321fd

按[课程要求基线对 PPT 第 29、32、33、34、36、37、38、39 页的记录](course-requirements.md)核对。当前仓库未见原 PPT，不声称复查原页。11-05 通知取消实验 B 和教师阶段验收，同一系统的两个 Sprint 与实验 A 仍保留。老师确认最终截止日期为 **2026 年 12 月 12 日**。本页不是项目最终验收决定。

## 第 33 页十类产物

| # | 产物和文件 | 核查结果 |
| --- | --- | --- |
| 1 | [产品简报](../_bmad-output/planning-artifacts/product-brief.md) | 有问题、用户、可测目标和不做范围。目标不冒充实测。 |
| 2 | [PRD](../_bmad-output/planning-artifacts/PRD.md) | 18 条编号 FR、2 条可测量 NFR，范围和预约边界明确。 |
| 3 | [架构及 ADR](../_bmad-output/planning-artifacts/architecture.md#4-adr记录架构已正式审核并定稿延期实现细节见第7节) | ADR-001～008 各有被否决的备选及理由，原实施就绪 CONCERNS 和处置保留。 |
| 4 | [Epic、Story 和编号 AC](../_bmad-output/planning-artifacts/epics.md) | 3 个 Epic、13 条 Story，有正常、拒绝、状态、时间和并发等可检验 AC。 |
| 5 | [project-context.md](../_bmad-output/planning-artifacts/project-context.md) | 有技术栈及版本、PC-001～014 共 14 条开发规则。 |
| 6 | [sprint-status.yaml](../_bmad-output/implementation-artifacts/sprint-status.yaml) | 13 条 Story 和 3 个 Epic 均为 done。历史保留初始与中间流转，Retro 行动仍开放。 |
| 7 | [源码与测试入口](project-traceability.md) · [集成与 NFR 证据](final-integration-and-nfr-evidence-69321fd.md) | 候选原机已有集成和两项 NFR 证据。当前交付版按 README 首次安装启动的回执仍缺失。 |
| 8 | [根目录决策日志](../decision-log.md) | D-001～D-070 供核对。D-001／002／004／005／007 已足以定位五项对 AI 输出的实质修订，不把 D-006 的定稿确认计入这五项。 |
| 9 | [根目录复盘](../retrospective.md) · [实验 A 封账](team/experiment-a-implementation-evidence.md) | 两轮 Sprint 回顾、五项度量、比较结论和局限均有记录。三人原确认和行动状态不变，实验 A 的后续证据整理留在本地，尚未入库。 |
| 10 | [README](../README.md) 与演示录屏 | README 已按脚本和配置核对环境、安装、账号、启动、排错、分工和 AI 声明。本机已有约十分钟录屏候选，正式版本和可播放入口尚未核定及发布。另按教师新增要求准备的[根目录 Word 说明](../readMe.docx)已在本地完成本轮整理，尚未提交或推送。 |

## 评阅者可抽查的证据

- **Sprint 与 Git。** Sprint 1 为八条，2026-11-27 完成验收（D-053）；Sprint 2 为五条，最后一条 3.1 于 11-30 验收，12-01 整体通过（D-070）。原独立评审、逐 Story 处置和验收沿各轮索引查阅。Git 可从初始状态 `779d9a5`、Story 1.1 中间提交 `dd2ec5c`／`40808cf` 到 `2333c05`，以及两轮后续增量抽查状态演进。 [Sprint 1](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 2](../_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) · [Git 状态历史](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commits/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66/_bmad-output/implementation-artifacts/sprint-status.yaml)
- **人机决策。** 数量门槛可核对 D-001～D-015 的触发、建议、判断、结果和后验，并从后续评审及验收记录核对闭环。五个实质修改示例依次为纠正痛点分类、恢复未来日期预约、补规模并改度量、重构简报正文、把单纯人工收尾改为按需失效。没有记录的理由或原始会话 URL 不补造。 [决策日志](../decision-log.md) · [脱敏会话索引](team/final-delivery-evidence-notes-69321fd.md)
- **两条追溯链。** FR-017（设备状态）→ ADR-003/006 → Story 3.1 AC-5/6/7 → 两种设备不可用状态与提交／批准的双序实测。FR-018（按需失效）→ ADR-004/005/006 → 2.2 AC-2/7、2.8 AC-4/8、3.1 AC-6/7/8 → 授权候选固定、真实跨越开始边界、回滚及历史。 [可点击的 AC、测试及原始回执](project-traceability.md)
- **两项 NFR。** NFR-001 复用原 20×10 竞争实测，每轮 1 成功、19 冲突、1 条有效待审，无无应答、无重叠占用，经源码对账绑定候选，不是性能指标。NFR-002 现有 175/175，163 项复用、12 项收尾实测，适用项缺证 0，合法对照与 CSRF 等分列。 [NFR-001 原件与版本对账](final-integration-and-nfr-evidence-69321fd.md#nfr-001--技术阈值满足历史实测可绑定) · [NFR-002 逐例台账](final-nfr-002-case-ledger-69321fd.md)
- **实验 A。** X/Y 依次为会话数 3/3、首评 0%/0%（各 1 条 Story）、规则偏离 0/2、ADR 偏离 0/2、done 后返工 0/0。差异集中在锁后判时和业务拒绝边界。线性放大到 12 条为 0／0／24／24／0，命中可能重叠，不能据此估工时或宣称全套规划净收益。只有两个非随机故事。S0 是各组在独立代码评审前保存的初次实现结果。Y 原开发会话在保存 S0 后、Y 独立首评启动前接触 X 材料，并继续用于整改；未见 X 结论直接进入 Y 独立首评。保留首轮原判和隔离局限。 [封账、三问与原件索引](team/experiment-a-implementation-evidence.md)

## 尚缺的实证

除确认正式录屏并发布真实入口、取得全项目负责人验收和将本地材料纳入最终 GitHub 交付外，仍须补齐**交付版的 README 启动实证**。目前只找到原机 Connect 回执（登录页 HTTP 200）和原业务候选的技术批次，不能证明交付快照从干净克隆可完成 Prepare、Serve 及三角色登录。待有实际运行后再登记交付提交、对应脚本、阶段结果和脱敏回执。没有新增测试、迁移、预置账号、设备或预约操作。老师的具体截止时刻及提交入口以真实通知为准。 [Connect 证据边界](team/final-delivery-evidence-notes-69321fd.md#已有-connect-回执) · [全项目验收草稿](final-acceptance-draft-69321fd.md)
