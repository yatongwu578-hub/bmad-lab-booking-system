# 最终交付 Git 文件清单 · 69321fd

`69321fdefe7a109dd15e15f2e7ec9bbdab0bba66` 是本机技术证据绑定的业务候选，不是当前交付文档版本。前两节保留 2026-12-02 打包清单的分类，所列纳入项已随 [`e282656`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/e2826565a52cec03ab47fcbb3013081f8dd11b27) 打包入库。本页不代替发布授权或全项目验收。 [十类产物核查](final-delivery-audit-69321fd.md) · [Sprint 2 验收](../_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md) · [全项目验收草稿](final-acceptance-draft-69321fd.md)

## 已跟踪，随交付版本保留

- **代码和正式基线**：保留候选的 `accounts/`、`equipment/`、`reservations/`、`audit/`、`lab_booking/`、`manage.py`、`requirements.txt`、迁移及测试。保留课程基线、Product Brief、正式 PRD、Architecture/ADR、project-context、Epics、Story 规格和验收、Sprint 1 验收、实验 A 脱敏封账索引及相关已入库证据。它们已在 Git 内，无须作为新文件添加。 [课程基线](course-requirements.md) · [项目追溯](project-traceability.md) · [实验 A 封账](team/experiment-a-implementation-evidence.md)
- **已有文档修改**：`README.md`、`decision-log.md`、`retrospective.md`、`docs/final-acceptance-prep.md`、`docs/nfr-002-permission-matrix.md`、`docs/project-traceability.md`，以及 `_bmad-output/implementation-artifacts/sprint-status.yaml`。一并纳入已完成的交付口径、复盘和验收更新，不改动原证据或行动状态。另纳入 `_bmad-output/implementation-artifacts/.gitattributes` 的窄范围规则，防止选定回执与取证工具的原始字节受 Git 换行转换。
- **交接与指引**：当时打包的已跟踪文件如下。此次核对不改变其中的历史验收或状态。

```text
_bmad-output/implementation-artifacts/deferred-work.md
_bmad-output/implementation-artifacts/epic-1-retro-2026-11-26.md
_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md
_bmad-output/implementation-artifacts/ui-implementation-handoff.md
_bmad-output/implementation-artifacts/ui-independent-review-handoff.md
_bmad-output/implementation-artifacts/ui-screenshot-index.html
_bmad-output/planning-artifacts/architecture.md
_bmad-output/planning-artifacts/epics.md
_bmad-output/planning-artifacts/implementation-readiness.md
_bmad-output/planning-artifacts/project-context.md
_bmad-output/planning-artifacts/sprint-2-startup-and-experiment-a.md
_bmad-output/planning-artifacts/sprint-plan.md
_bmad-output/planning-artifacts/ux-designs/ux-bmad-lab-booking-system-2026-11-30/IMPLEMENTATION.md
docs/team/sprint-1-environment-preparation.md
docs/ui-optimization-handoff.md
```

## 原打包核查时未跟踪，现已入库

原打包核查确认 21 个直引文件均存在且当时未跟踪。下列第一组 7 项与第二组「现有链接所需文件」14 项已入库。辅助回执、工具和当时新增的索引另列，不计入 21 项。

### 交付入口与验收材料

```text
docs/setup-windows.ps1
_bmad-output/implementation-artifacts/sprint-2-final-acceptance-2026-12-01.md
docs/final-acceptance-draft-69321fd.md
docs/final-integration-and-nfr-evidence-69321fd.md
docs/final-nfr-002-matrix-69321fd.md
docs/final-nfr-002-case-ledger-69321fd.md
docs/final-nfr-002-closeout-69321fd.md
```

本清单，以及新增的[课程逐项核查](final-delivery-audit-69321fd.md)与[脱敏会话和 Connect 摘要](team/final-delivery-evidence-notes-69321fd.md)，一并纳入。全项目验收草稿在负责人另行确认前仍是草稿。

### 技术回执

下表路径以 `_bmad-output/implementation-artifacts/` 为前缀。中列 **14 个**直引文件和右列 **12 个**脱敏辅助回执均逐文件纳入，不整目录暂存。

| 目录 | 现有链接所需文件，纳入 | 脱敏辅助回执，纳入 |
| --- | --- | --- |
| 该前缀根目录 | `final-acceptance-reuse.receipt.json`、`nfr002-closeout-reconciliation.receipt.json` | — |
| `final-acceptance-run-20261201-160127-239-b1936def95fb466dbe0ca47c02bbfcbd/` | `outcome.txt`、`archive.sha256`、`chrome.jsonl`、`permissions.jsonl` | `source-before.sha256`、`source-after.sha256`、`preflight.receipt.json`、`permissions.receipt.json`、`check.receipt.json`、`migration-drift.receipt.json`、`targeted-django.receipt.json`、`chrome.receipt.json` |
| `final-acceptance-head-20261201-160935-994-f92a5afebd0041e8be0cf06307c59a57/` | `head.jsonl`、`head.receipt.json` | `archive.sha256` |
| `nfr002-closeout-run-20261201-162136-582-2e5f49567b6c4477ad5e2635b027b6bc/` | `cases.jsonl`、`archive.sha256` | `probe.receipt.json` |
| `nfr002-closeout-run-20261201-162757-583-ed02a3326e0a4d59b317e3683e1ea074/` | `cases.jsonl`、`archive.sha256` | `probe.receipt.json` |
| `nfr002-closeout-run-20261201-163546-478-8f1ae858feda470baa264b125f616a5c/` | `cases.jsonl`、`archive.sha256` | `probe.receipt.json` |

`archive.sha256` 是原批次清单，可能同时列出只在本机留存的成员。公开子集可核对纳入文件的散列，不宣称能从克隆中逐项还原整批原件。排除原件不删清单条目，不重写历史记录。 [集成回执入口](final-integration-and-nfr-evidence-69321fd.md#本轮实际回执) · [权限逐例台账](final-nfr-002-case-ledger-69321fd.md)

### 文档中保留的取证入口与复核工具

现有取证报告仍列出以下四个文件，均与报告配套纳入。它们是隔离验证工具，不是面向用户的启动入口。

```text
_bmad-output/implementation-artifacts/run-final-acceptance-isolated.ps1
_bmad-output/implementation-artifacts/final-acceptance-probe.py
_bmad-output/implementation-artifacts/run-nfr002-closeout.ps1
_bmad-output/implementation-artifacts/verify-nfr002-closeout.py
```

以下五个取证与对账工具也一并纳入。它们不属于 README 启动所需文件。

```text
_bmad-output/implementation-artifacts/check-final-acceptance-reuse.py
_bmad-output/implementation-artifacts/final-acceptance-head.py
_bmad-output/implementation-artifacts/reconcile-nfr002-closeout.py
_bmad-output/implementation-artifacts/verify-nfr002-closeout-initial-frozen.py
_bmad-output/implementation-artifacts/verify-nfr002-closeout-supplement-frozen.py
```

## 已发布的交付文档与剩余事项

2026-12-08（北京时间）的核查快照以公开 GitHub `main` [`24093f9`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/24093f981d84e864302f124568937e72b0088c35) 为准。更早的 `aefd196` 是下列 9 项变更提交前的对照，下列文件随后随 [`3f43f5f`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/3f43f5ff72e2bef3fecaef3ba8bc5236146abd08) 入库。`24093f9` 修正 README 的 Windows 克隆命令，独立克隆已验证。[`90410e2`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/90410e26a1fc0e63e3c30ed51a7d6da67544cca8) 同步了交付状态，[`e5db931`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/e5db9314ebcb074afc5a362595383e9ffc49e468) 记录当时确认的 Word 正文和实验 A 文字整理。现行 Word 第三章见[根目录项目说明](../readMe.docx)，规划深度与结项决策追溯分别见[复盘](../retrospective.md#规划深度选择与依据)和[决策日志](../decision-log.md#结项追溯补注2026-12-09)。

- `readMe.docx`
- `README.md`
- `docs/course-requirements.md`
- `docs/team/experiment-a-implementation-evidence.md`
- `retrospective.md`
- `docs/final-acceptance-prep.md`
- `docs/final-acceptance-draft-69321fd.md`
- `docs/final-delivery-audit-69321fd.md`
- `docs/final-delivery-manifest-69321fd.md`

**正式演示录屏**：[实验室设备预约管理系统-演示视.mp4](demo/实验室设备预约管理系统-演示视.mp4)随 [`5fc3420`](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/5fc34206118c9a30afe040976474705d2fe3532d)发布，10:00，1920 × 1080，30 FPS，中文字幕、无音轨，33,312,313 字节。SHA-256 为 `6d2f8fcec812d5d29c6ad46239124c97901724764acca9e9175dd04456c1267e`。从 [README 交付入口](../README.md#项目交付材料)可直接获取 MP4。

**剩余事项**：独立环境首次部署和三角色登录尚无实证，全项目最终验收仍由负责人决定。最终仅提交唯一 GitHub 项目链接，截止日期为 **2026 年 12 月 12 日**，具体时刻和入口以老师通知为准。 [课程基线](course-requirements.md) · [最终验收草稿](final-acceptance-draft-69321fd.md)

## 不随本次交付纳入

- 不纳入 Story 1.4 已跟踪日志 `story-1-4-runtime-run-20261126-112028-249/server-stderr.txt` 的当前本机差异。历史提交和本机原件均保留。
- 不整批添加未跟踪的历史 `story-2-*` 运行文件、首次失败批次、本机 UI 预览与草稿日志、锁文件、环境目录、数据库数据、会话原件或凭据。若确需引用其中的证据，逐文件选择脱敏副本。旧专用启动手册和脚本不纳入，通用入口以 [README](../README.md#windows-本地运行) 为准。
- 试录、字幕源文件、剪辑工程及其他制作素材不纳入交付。
