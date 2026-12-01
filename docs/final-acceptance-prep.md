# Sprint 2 与全项目最终验收准备

2026-11-30，北京时间。本页是验收包和缺口清单，不代替正式运行或负责人最后确认，不写入虚假回顾会议、团队发言或验收结果。两轮 Story 为 **8/5**，不重排。

| Sprint 2 范围 | 当前状态及可交验的证据 |
| --- | --- |
| 2.4 本人取消 | 已验收。本人边界、释放、原因及实际交错/故障见 [2.4 最终验收](../_bmad-output/implementation-artifacts/story-2-4-final-acceptance.md)。 |
| 2.6 / 2.7 管理员审理 | 已验收，D-060；两组实验保留 S0、R1、整改与联合验证；正式仅安全终态详情，正向及故障由隔离承担。 [联合验收](../_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) |
| 2.8 管理员取消 | 已验收，D-064；正式不进行写入，复杂条件由隔离承担。 [2.8 最终验收](../_bmad-output/implementation-artifacts/story-2-8-final-acceptance.md) |
| 3.1 设备状态 | 已最终验收，13 条 Story、3 个 Epic 均为 `done`。D-066 六项延期不销账。 [3.1 最终验收](../_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) |

## 收尾顺序

1. [全系统 UI 优化](ui-optimization-handoff.md)已于 2026-12-01 通过负责人最终人工验收，仅限 UI。独立复核的三项阻塞关闭，两项 P3 非阻塞延期。仍须在最终发布候选提交上单独做项目集成验证，保留真实桌面与移动尺寸和三角色路径证据。Story 3.1 正式冒烟已经完成，原机不重放授权或正式冒烟。 [UI 最终验收与证据](../_bmad-output/implementation-artifacts/ui-independent-review-handoff.md)
2. [FR/ADR/Story/AC/Test](project-traceability.md) 已整理 18 条及两条可抽查链。NFR-001 历史技术证据达标，须对最终版本核对核心实现、依赖、环境和测试口径，发现实质差异再决定必要补测。按 [NFR-002 去重矩阵](nfr-002-permission-matrix.md) 补教师持有效 CSRF 直达拒绝的原证，并在项目级登记主键口径和三重断言，不累加各 Story 分母。仅用隔离库。
3. 第二台 Windows 按 README 与 [环境准备](team/sprint-1-environment-preparation.md) 从将交付的同一 Git 版本准备独立两库/三角色、固定 Python 3.13.17、PostgreSQL 17.12/5433 和 requirements 锁定依赖。创建本机专有演示账号及受保护凭据，不能复制正式账号、密码、原预约库或已激活虚拟环境。先校验实际角色、19 条迁移与已有列权基准，再按各已验收 Story 权限记录补复现机差集，包含 3.1 的两列。原机绝不能据此重放初始授权。保留机器/版本、提交 SHA、各阶段退出、启动、三角色及一条备妥演示样本的安全最小导航证据。不要求在第二台重跑 20×10。
4. 负责人以真实回执决定 Sprint 2 及项目最终验收。基于已封账原件补齐实验 A 报告三问及局限，不重算五项度量。完成根目录 [复盘](../retrospective.md) 的团队实际发言、实绩、行动所有者与结果，不把本文准备视为回顾已发生。更新最终 AI 使用声明。录制约 10 分钟演示，覆盖运行、风险分支、两次迭代、真实人类取舍、实验 A 指标和局限，不录密钥、Cookie 或真实个人数据。保留开放延期。将脱敏摘要和录屏入口纳入同一仓库，经负责人授权提交推送，最终只交唯一 GitHub 项目链接。**截止 2026-12-02**。

## 课程第 20～39 页适用性核对

课程原 PPT 未在仓库发现，以下是 [课程基线](course-requirements.md) 与已有团队审核所能追溯的要求，不声明逐页直接复查。不推断没有原件的页文，不新增评分门禁。

| 区间／重点 | 当前证据与待办 |
| --- | --- |
| 20～24 | 保持四阶段顺序及工作流独立会话。保留已记载的非独立续接与 Y 隔离偏差。PRD 18 FR、2 NFR 可查，追溯链见矩阵。20、22 原页无法直接确认。 |
| 25、26 | 3 Epic、13 Story、103 条编号 AC 是正式规划的可验收拆分；8 条 ADR 含被否决备选及理由，project-context 14 条具体规则。保留实施就绪 CONCERNS 和负责人继续的实际决定，不改写为无顾虑。 |
| 27、28 | 两轮真实 Story 状态、独立评审、自测/独立/正式回执分开。3.1 有实施、送审、独立接受及正式恢复链，不把完成状态当作回顾已经举行。28 原页无法直接确认。 |
| 29、30、34 | [实验 A 五项度量、三问及局限](team/experiment-a-implementation-evidence.md) 已按原 C 封账，保留真实快照和上下文偏差。30 原页无法直接确认。 |
| 31～33 | 三人真实分工、选题、十类产物。软件原机已有业务证据，第二台复现和完整录屏尚待。根目录 README、decision-log 与 retrospective 均在。 |
| 35、38 | 11-05 最新通知取消实验 B 与教师分阶段验收，不取消内部质量门槛。不虚构变更，不给旧实验评分自分配分数。最后期限按团队转述为 2026-12-02，具体时刻与入口按老师指示。 |
| 36、37、39 | [D-001～D-067](../decision-log.md) 保存真实人类判断，D-001/003/005/007/017 可直接展示具有实质修改的记录，不等同条目计数即质量合格。FR-017、FR-018 可抽查到原始 Test，README 公开 AI 使用、真实 Git 历史、未完事项及证据局限。 |

[Sprint 1 已验收及回顾](../_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [Sprint 计划](../_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 实况](../_bmad-output/implementation-artifacts/sprint-status.yaml) · [2.8 Git 基线](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40)
