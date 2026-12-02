# 最终交付 · 脱敏证据摘要

本页摘录已有本机证据。未重新执行会话、脚本、测试或实验。原件不复制到仓库。

## AI 会话及版本

按[实验 A 封账的会话对照表](experiment-a-implementation-evidence.md#按-ppt-29--34-的五项记录)，在本机 Codex 归档中逐一匹配 2026-11-28 的六个 X/Y 会话。仅摘录相应 `session_meta` 的客户端字段和初始 `turn_context` 的模型字段。

| 组 | 已匹配的原会话 | 客户端和模型元数据 |
| --- | --- | --- |
| X · Story 2.6 | 原开发、独立 R1、针对性独立复核 | 三个会话均为 `codex-tui` 0.172.0、`gpt-6.2-sol` |
| Y · Story 2.7 | 原开发、独立 R1、针对性独立复核 | 三个会话均为 `codex-tui` 0.172.0、`gpt-6.2-sol` |

这些版本只适用于已核对的六个会话。项目的 [BMAD 安装清单](../../_bmad/_config/manifest.yaml) 记录 6.12.4。更多阶段的对话与人工取舍可按以下公开摘要查阅，未取得可分享的完整会话链接。实验原生会话、访问令牌、Cookie 和凭据不入库。

- 分析与规划：[简报定稿核对](../../_bmad-output/planning-artifacts/briefs/brief-bmad-lab-booking-system-2026-10-29/finalization.md) · [PRD 意见处理](round2-review-disposition.md) · [决策日志 D-001 至 D-011](../../decision-log.md)。
- 方案：[架构审核逐项处置](m2-architecture-review-disposition.md) · [Epic/Story 审核逐项处置](m2-epics-review-disposition.md)。
- 实施与独立评审：[Story 1.1 评审处置和复核](story-1-1-review-disposition.md) · [实验 A 封账、复核和原件散列](experiment-a-implementation-evidence.md) · [UI 专项复核记录](../../_bmad-output/implementation-artifacts/ui-independent-review-handoff.md)。
- Sprint 2 收尾：[D-070 与确认范围](../../decision-log.md#d-070-2026-12-01-负责人确认-sprint-2-整体验收通过) · [Sprint 2 整体验收](../../_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md)。

## 已有 Connect 回执

2026-12-01 23:53:48～49（北京时间），已有 `20261201-235348-679-Connect.txt` 记录 HEAD 为 `69321fdefe7a109dd15e15f2e7ec9bbdab0bba66`。Git 版本识别、业务路径状态命令和回环就绪请求的退出码均为 0，`GET /login/` 返回 HTTP 200。仅摘录核对所需字段，不收录本机路径。

该步骤只请求已在运行的登录页，不启动 Django 或 PostgreSQL，不提交登录凭据。它没有给出 Prepare、Serve 或交付版本干净克隆的成功证据，也不证明三角色已登录。 [现行启动入口](../../README.md#windows-本地运行)
