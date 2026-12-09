# 项目交付文件清单

本次课程交付为同一个实验室设备预约管理系统。两轮 Sprint 的 8 条和 5 条 Story 均已验收。最终提交以[唯一公开 GitHub 仓库](https://github.com/yatongwu578-hub/bmad-lab-booking-system)的 `main` 分支为准，截止日期为 **2026 年 12 月 12 日**。

<a name="已发布的交付文档与剩余事项"></a>

## 正式交付材料

| 内容 | 仓库位置与用途 |
| --- | --- |
| 项目使用、团队分工及 AI 声明 | [根目录 README](../README.md)提供安装、数据库配置、启动、登录、使用和故障排查。 |
| 项目说明与演示 | [根目录 readMe.docx](../readMe.docx)记录小组成员、BMAD 交互过程和项目结构。[正式演示录屏](demo/实验室设备预约管理系统-演示视.mp4)为 10 分钟、1920 × 1080、30 FPS、中文字幕、无音轨，下载入口见 [README](../README.md#项目交付材料)。 |
| 产品与架构 | [产品简报](../_bmad-output/planning-artifacts/product-brief.md) · [PRD](../_bmad-output/planning-artifacts/PRD.md) · [架构与 ADR](../_bmad-output/planning-artifacts/architecture.md) · [项目规则](../_bmad-output/planning-artifacts/project-context.md) |
| 迭代与验收 | [Epic、Story 与 AC](../_bmad-output/planning-artifacts/epics.md) · [Sprint 状态](../_bmad-output/implementation-artifacts/sprint-status.yaml) · [两轮 Sprint 验收入口](final-acceptance-prep.md) |
| 实现及技术证据 | 源码、迁移和测试位于仓库根目录及 `accounts/`、`equipment/`、`reservations/`、`audit/`、`lab_booking/`。[需求至测试追踪](project-traceability.md) · [技术验证与两项 NFR](final-acceptance-draft-69321fd.md#实际验证范围) |
| 人机决策、复盘与实验 A | [根目录决策日志](../decision-log.md) · [根目录复盘](../retrospective.md) · [实验 A 封账与公开脱敏证据](team/experiment-a-implementation-evidence.md) |

[课程基线](course-requirements.md) · [十类产物逐项核查](final-delivery-audit-69321fd.md)

## 版本与证据追溯

下列 Git 提交是同一项目的源码、证据和文档演进。技术验证绑定源码提交，不把后续说明或录屏发布算作重新测试。

| 提交 | 用途 |
| --- | --- |
| [69321fd](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66) | 已有集成测试与技术验证对应的业务源码提交。 |
| [e282656](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/e2826565a52cec03ab47fcbb3013081f8dd11b27) | 课程交付材料及验收证据打包。 |
| [3f43f5f](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/3f43f5ff72e2bef3fecaef3ba8bc5236146abd08) | 根目录 Word 首次入库，随附相关交付文档。 |
| [24093f9](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/24093f981d84e864302f124568937e72b0088c35) | Windows 启动与长路径克隆说明修订。 |
| [e5db931](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/e5db9314ebcb074afc5a362595383e9ffc49e468) | Word 与实验 A 说明修订。 |
| [5fc3420](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/5fc34206118c9a30afe040976474705d2fe3532d) | 正式演示视频及访问入口发布。 |
| [bccdff6](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/bccdff64203bc904f1d99a87e12234cb487c7dbb) | 课程交付说明、规划深度分析及决策追溯完善。 |
| [31a501c](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/31a501cd1a1e97dd1aa0886d992ce7d893863e1a) | 课程交付说明及技术验证范围规范化。 |

录屏为 33,312,313 字节，SHA-256 为 `6d2f8fcec812d5d29c6ad46239124c97901724764acca9e9175dd04456c1267e`。历史打包范围、公开回执和工具逐项记录保存在 [2026-12-02 打包快照](https://github.com/yatongwu578-hub/bmad-lab-booking-system/blob/e2826565a52cec03ab47fcbb3013081f8dd11b27/docs/final-delivery-manifest-69321fd.md)。公开归档是原批次的脱敏子集，原散列清单可能同时列出仅在本机留存的成员，不代表这些成员属于课程交付。
