# Codex 仓库工作约定

## 作业优先级

1. 本仓库是软件工程管理课程的 BMAD 敏捷开发大作业。
2. **每次开始新的 BMAD 工作流、设计、开发、评审、测试或复盘前，先阅读 `docs/course-requirements.md`**。
3. **2026-11-05 老师最新通知是最高优先级课程约束**，覆盖原 PPT 冲突条款：取消 M1～M4 阶段性验收和实验 B；最终在老师规定的截止日前仅提交唯一 GitHub 项目仓库链接。其余课程要求继续保留；遇到新的冲突先指出并请团队决定。
4. **课程重点是 BMAD、敏捷过程、人机决策与证据，不是盲目追求功能数量**。

## 真实性和人工审批

- 不得虚构用户调研、老师下发的变更、AI 会话、决策日志、测试结果、实验对照数据或 Git 提交。
- 人类的接受/拒绝/修改必须由小组成员实际做出；AI 只能给出建议、理由和可检验的候选方案。
- 任何改变 FR/NFR、ADR、Sprint 范围或实验条件的操作，先说明影响并由团队确认。
- `decision-log.md` 和 `retrospective.md` 必须放在仓库根目录，并保存真实证据。
- 阶段性工作完成后核对 `docs/course-requirements.md` 并给出对应的文件及 Git 证据链接。

## 当前状态

- 小组规模：3 人；主要 AI 工具：Codex（可使用 ChatGPT Plus）。
- 确定项目：实验室设备预约管理系统。
- 公开仓库 `main` 保存本课程最终交付成果。[Sprint 1](_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) 的 8 条 Story 与 [Sprint 2](_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) 的 5 条 Story 均已验收，属于同一系统的两轮迭代。[实验 A 封账](docs/team/experiment-a-implementation-evidence.md)和[项目复盘](retrospective.md)保留原数据、局限及开放事项。
- 交付内容见[最终交付核查](docs/final-delivery-audit-69321fd.md)，包括根目录 [Word 项目说明](readMe.docx)和[正式演示录屏](docs/demo/实验室设备预约管理系统-演示视.mp4)。配置和运行以 [README](README.md#windows-本地运行) 为准，实际测试范围见[技术验证记录](docs/final-acceptance-draft-69321fd.md#实际验证范围)。
- 按 BMAD 正确顺序执行：分析 → 规划 → 架构及 ADR → Epic/Story 与 project-context → 内部就绪检查与 Sprint 计划 → 迭代开发、测试和复盘；不得跳过架构直接开发。
- M1、M2、M3、M4 仅作为团队内部项目管理阶段，不再作为老师强制验收门禁。完成内部文档审查和负责人确认后，可以进入下一工作流，不需要额外等待老师；仍须完成 BMAD 内部一致性与就绪检查。
- 不执行已取消的实验 B，不等待老师下发临时需求变更，不虚构临时变更及影响分析；实验 A（规划深度对照）仍为必做项目，保留真实条件、数据与证据。
- 所有真实产物统一保存到当前 GitHub 仓库，持续形成真实提交历史；不以取消阶段提交代替持续版本管理。Git 提交按用户授权执行。
- BMAD 具体命令以安装版本提供的 `bmad-help` 为准；不同工作流使用独立会话。
