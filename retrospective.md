# 项目回顾

## Epic 1 已完成的回顾

2026-11-26。登录、设备创建、目录详情和基础维护形成已取证的 Epic 1 增量，四条 Story 均最终验收。 [正式 Epic 1 回顾与证据](_bmad-output/implementation-artifacts/epic-1-retro-2026-11-26.md) · [负责人决定 D-036](decision-log.md#d-036-2026-11-26-story-14-最终验收与-epic-1-收尾)

本轮确认的经验是把 Windows 沙箱可做的静态检查与本机运行分开、单独渲染 BMAD 快照、用业务角色验证最小权限、按阶段留存原始输出和独立读回，以及将独立评审集中在风险和差异。问题处置及拟议行动项见 Epic 1 回顾，不代填个人意见。配置、启动与使用统一参见 [README](README.md#windows-本地运行)。

## Sprint 1 基于证据的回顾 · 2026-11-27

以安装版 BMAD 6.12.4 的证据盘点、发现、处置建议和验收判断结构复阅本 Sprint，不以 Epic 2 替代 Sprint 1、也不关闭未交付的 Epic。负责人已确认八条逐项验收。原计划结束 11 月 26 日，最后 Story 的正式验证和验收实际在 11 月 27 日。本文日期是回顾材料整理日期，不是已举行的会议。以下为证据归纳及建议，不代填成员意见或获批行动项。 [整体验收与追溯](_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md)

| 发现及影响 | Sprint 2 改进建议 |
| --- | --- |
| Windows 沙箱阻断原项目解释器（退出 103）、安装版 BMAD 托管解释器目录及受保护凭据。3.14 仅供 BMAD 工具，不能拿来替代正式 3.13.17。 [2.5 Checkpoint](_bmad-output/implementation-artifacts/story-2-5-checkpoint-1.md) | 开工先用既有只读预检确认解释器、工具、角色和端口。BMAD 用批准的独立临时渲染方式，运行证据从普通 PowerShell 获取。预检明确受限时走已有替代路线，不重装或反复跑失败命令。 |
| 正式授权曾因 SQL 字段或 ACL 处理误报、CP936 被当 UTF-8、Windows 活子进程重定向共享失败而中断。2.5 授权实际成功后仍先失败一次，恢复仅做只读与浏览器，无重授。 [1.4 正式证据](_bmad-output/implementation-artifacts/story-1-4-runtime-evidence.md) · [2.5 正式与失败链](_bmad-output/implementation-artifacts/story-2-5-w01-recovery-evidence.md) | 共用精确列差集、独立读回、受控 UTF-8／原始诊断字节和活进程 HTTP 就绪做法；工具确有变化才定向复验。提交与验后分段，结果不明先只读，禁止盲目回放。 |
| 2.5 略过逐阶段恢复会把已通过检查连同故障阶段重复执行。22:02、22:31 的实际中断及 22:40 恢复说明包装失败可独立于业务。可核实的是多轮等待和恢复，不是团队工时或真实时间预算。 [正式验收](_bmad-output/implementation-artifacts/story-2-5-final-acceptance.md) | 统一复用成熟入口，只对变动风险做必要现场验证；用一次自动归档记录退出码、输入散列、请求与前后快照。既有授权范围内不重复审批，不让组员复抄机器结果，保留新权限的必要决定。 |
| 复用设备锁、锁后授权与重读、固定候选、统一判定时刻、FR-018 与历史同事务，2.1 标准竞争 20×10 据原证明；独立评审实际发现 2.5 M01 短路问题并确认整改，验收不依赖沙箱假通过。 [D-040](_bmad-output/implementation-artifacts/story-2-1-targeted-independent-recheck/d040-independent-final-review.md) · [2.5 M01](_bmad-output/implementation-artifacts/story-2-5-m01-independent-run-result.md) | 保留共享机制和独立 Review，新增权限、时序、历史和失败路径优先实测；不以已通过的旧风险重复验证替代新行为测试。 |

**前轮跟踪。** epic-1-retro-item-1-windows-preflight 已在 W01 有同形预检证据；环境预检与启动指引见 [README](README.md#windows-本地运行)。epic-1-retro-item-2-verification-evidence 已有阶段和独立只读恢复实例。epic-1-retro-item-3-login-return-path 维持原任务，2.5 的拒绝和合法导航不替代编辑路由回归。三项仍按原状态跟踪，未经人工确认不代改。这些都是改进提案，不增加 Story 或自动实施。 [状态与行动项](_bmad-output/implementation-artifacts/sprint-status.yaml)

Sprint 2 启动材料见[启动与实验准备](_bmad-output/planning-artifacts/sprint-2-startup-and-experiment-a.md#三人一次集中确认)。本次三人对复盘定稿的确认另见[统一确认记录](#三名成员统一确认与历史反馈)，不用于推定启动会议或录屏已经完成。 [课程基线](docs/course-requirements.md)

## 实验 A 业务实施截面（D1，非 C 封账）

以下为当时的 D1 截面，期末结论以[实验 A 封账分析](#实验-a-封账分析)为准。S0 是各组在独立代码评审前保存的初次实现结果。

两组在 2026-11-28T21:10:43.0878369+08:00 正式 done。X、Y 各 3 个计入的实际独立 Story 会话，首轮均 0/1（0%）。Y 的 R1 命中 PC-004/005，X 无已确认命中。R1 截面有两个可区分的 Y ADR 实现偏离，期末累计和 done 后返工仍待共同观察截止 C，不能先填 0。

目前 Y−X 的故事会话差为 0、首过率差为 0 个百分点、R1 规则命中差为 +2。命中主要集中在锁后唯一取时和业务拒绝不能撤销合法 FR-018 的边界。12 个故事的机械情景是 0 个额外首过、0 个额外会话，规则命中差情景为 24；这些计数不能直接抵扣规划工时。共同计时与 C 期末证据未齐，净收益不预判。样本仅两条，处理方式与不同故事绑定，另有 Y 的 S0 后、整改前跨组评审材料暴露，必须限制因果解释。详见 [实际度量及分析材料](docs/team/experiment-a-implementation-evidence.md)。

正式验证不造样，只对已核验的终态详情进行 Chrome 验证，批准与拒绝正向、并发和故障仍绑定隔离证据。正式工具第一次启动器/子进程 PID 判断失败及后续真实恢复均保留，没有覆盖首评或印证业务回归。下一步仅 [Story 2.8 开发准备](_bmad-output/implementation-artifacts/story-2-8-build-handoff.md)，Sprint 8/5 不变。

## Sprint 2 回顾准备与实验 A 期末

2026-11-30 整理证据，**不是团队回顾会议或项目最终验收**。原 Sprint 2 五条为 2.4、2.6、2.7、2.8、3.1，均已完成 Story 验收。3.1 四层独立评审、隔离复验及正式定向恢复均有实证。计划结束日为 11-29，如实保留 11-30 的实际复验和验收日期，不重写 Sprint 开始与结束。 [3.1 最终验收](_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) · [项目验收包](docs/final-acceptance-prep.md)

| 实际发现 | 建议下次继续或改善 |
| --- | --- |
| 3.1 开发首批非 UTF-8 在 Django CSRF 前解析失败，后续最小修复的原生中间件校验与独立复验已通过。 | 保留明示的请求字符集否决、实际 Origin/CSRF 路径，以及真失败的原件。 |
| 第二开发批在首个故障注入的验证绑定处失败。以原始 39 案据 6 案补跑恢复，正式独立批单次完整通过。 | 注入前和送入数据库的绑定分别记录，继续把工具故障、业务故障和补跑分开。独立验收入档精确用例清单。 |
| 原 20×10 标准组没有受 3.1 改动影响，仍满足 NFR-001。3.1 相邻边界、状态交错、回滚和两种未知结果用隔离新证。 | 保持标准与故障组分开。NFR-002 用角色、路由、方法和对象的单一主证索引，只补缺口。 |
| 先前正式批次曾在 ACL 和 Windows Python 启动器与子进程边界需要恢复。 | 复用 W01 只读先行、只补缺列、原生退出、实际监听 PID、独立读回及脱敏归档。授权结果不明不盲目重跑。 |

**实验 A C 期末**为北京时间 2026-11-29 23:59:59，不延长。X/Y 到 done 会话数 3/3，R1 通过率 0%/0%，PC 规则命中 0/2，累计 ADR 偏离 0/2，done 后返工 0/0。两个 Y 偏离已整改但仍计累计。12 个故事情景按原差值只能说明潜在规则和架构问题的量级，不能折换净工时。实验设计与结果的适用范围见[实验 A 封账分析](#实验-a-封账分析)。 [期末度量、证据与三问](docs/team/experiment-a-implementation-evidence.md)

**交付跟踪。** UI 专项已按 D-069 验收。最终集成、NFR-001 证据复用与 NFR-002 逐例核验见 [最终验收草稿](docs/final-acceptance-draft-69321fd.md)，不代替全项目签收。三人统一确认记录见下文，负责人验收决定和演示录屏仍以各自的实际记录为准。

## Sprint 2 收尾与项目复盘 · 2026-12-01

**复盘已定稿。** 依据 2026-12-01（北京时间）本会话收到的三名成员统一确认，定稿此前已审阅的 Sprint 2 复盘结论。按 BMAD 6.12.4 的 Retrospective，以 Sprint 2 五条 Story 为主，结合 Epic 2、3 的整体证据和项目候选，沿用 Epic 1／Sprint 1 的既有回顾。复盘定稿、逐条 Story 验收与负责人整体签收分别记录。

课程页码按仓库[课程基线](docs/course-requirements.md)的摘录核对。第 38 页对应两轮内部推进、Sprint 2 收尾、实验 A 和最终交付，不恢复老师已取消的阶段性验收或实验 B。对外配置、启动和使用统一以 [README](README.md#windows-本地运行) 为准。

### 范围、状态与已有行为证据

| 核对项 | 实际记录 |
| --- | --- |
| Sprint 1 | 1.1、1.2、1.3、1.4、2.1、2.2、2.3、2.5，共 8/8 条 Story 逐项验收。计划 11-26 结束，最后验收 11-27，负责人在 D-053 确认。Sprint 1 承担登录、设备基础管理、申请、占用和查询，以及 NFR-001 首次正式取证。 [Sprint 1 验收](_bmad-output/implementation-artifacts/sprint-1-final-acceptance-2026-11-27.md) · [收尾提交 33ff1eb](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/33ff1eb86a1101db5033a4232a121a08d66a4c03) |
| Sprint 2 | 原范围 2.4、2.6、2.7、2.8、3.1，5/5 已按各 Story 依据验收。计划结束日 11-29，3.1 正式恢复及验收发生于 11-30。不把最早 Story 的实施记录当成三人集中启动确认。 [计划](_bmad-output/planning-artifacts/sprint-plan.md) · [Sprint 2 逐项验收索引](docs/final-acceptance-prep.md) · [3.1 收尾提交 49f0b94](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/49f0b94b236a70073e20e5fe10f883ed6e11f62c) |
| 原生追踪 | 3 个 Epic／13 条 Story 均为 `done`。BMAD `detect-epic --epic` 核对 Epic 2 为 8 条、Epic 3 为 1 条，二者 `pending_stories` 均为空。Epic 1 原复盘维持 `done`，本次综合复盘覆盖 Epic 2、3，两项复盘键同步为 `done`，只表示回顾完成。Story、Epic、延期及既有行动状态不变。 [状态文件](_bmad-output/implementation-artifacts/sprint-status.yaml) · [状态历史](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commits/main/_bmad-output/implementation-artifacts/sprint-status.yaml) |
| Git 与证据盘点 | Epic 2 范围 `930d3cb^..850d5fe`，包含首条 2.1，不因 Sprint 边界漏掉前置。Epic 3 范围 `850d5fe..49f0b94`。Sprint 2 业务为 `33ff1eb..49f0b94`，全项目候选增加 `49f0b94..69321fd` 的 UI，独立评审按这个边界区分。BMAD Git 证据工具在三段（Epic 2、Epic 3、Sprint 2 加 UI）均未识别合并提交。回读正式 Epics、Story 规格／验收、决策日志、可用会话摘要及运行回执，未重构未见的会话内容或团队工时。 [Story 与 AC](_bmad-output/planning-artifacts/epics.md) · [决策日志](decision-log.md) · [候选提交 69321fd](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66) |
| Story 行为 | 2.4 的正式外层失败及离线回放均保留，实际取消、交错及故障由独立隔离原件支撑。2.6/2.7 和 2.8 的正向、双序竞争及失败依赖隔离实测，正式只读终态不能替代正向。3.1 保留两次隔离失败、定向恢复、完整独立批和正式 Chrome 恢复，独立批 Django 171 通过／1 既有可选跳过、探针 45/45、HTTP 权限拒绝 50/50。 [2.4](_bmad-output/implementation-artifacts/story-2-4-final-acceptance.md) · [2.6/2.7](_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) · [2.8](_bmad-output/implementation-artifacts/story-2-8-final-acceptance.md) · [3.1](_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) |
| 最终候选行为 | `69321fd` 本机集成技术验证通过。Django 12/12，Chrome 三角色桌面／窄屏 73 项带文档响应的走查、81 条 HTTP 回执；历史 172/172 不算候选新结果。NFR-001 通过版本绑定的历史实测满足正式阈值，20×10 每轮 1 成功、19 明确冲突、1 有效待审占用，零无应答、无重叠。NFR-002 技术验证 175/175＝163 个复用＋12 个收尾实测，合法对照、CSRF、格式和方法检查分列。本次只读已执行批次，不重跑。 [集成报告与回执](docs/final-integration-and-nfr-evidence-69321fd.md#本轮实际回执) · [NFR-001 版本绑定回执](_bmad-output/implementation-artifacts/final-acceptance-reuse.receipt.json) · [NFR-002 收尾与回执](docs/final-nfr-002-closeout-69321fd.md) · [逐例台账](docs/final-nfr-002-case-ledger-69321fd.md) |

### Sprint 2 五条 Story 逐项结账

正式范围仍是 **Sprint 1 八条、Sprint 2 五条**。下表中的日期是已有 Story 验收日期；各次批准的范围按原决定，不推定 Sprint 或全项目签收。原验收、回执和独立评审中的执行阶段各自保留。

| Story | 已交付及实证 | 原延期／处置与待负责人核对 |
| --- | --- | --- |
| **2.4 本人取消** · 11-28，D-057 | 师生可在开始前取消本人待审或已批准预约；隔离实测覆盖释放占用、时序、失败与历史，整改后独立 Django 135/135、探针 17/17。正式批 27 条 Chrome 文档请求，无产品 POST，原外层退出 1，后来的汇总恢复是离线回放。 [验收与独立回执](_bmad-output/implementation-artifacts/story-2-4-final-acceptance.md) · [提交 10c193e](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/10c193e289753592903549dcd483c65ff3886bb1) | M01 已关闭，R01 原不采纳。P01～P13 条件延期，D01 延期并承接 2.5-D02。请核对交付包是否含 P01 需要的规格、检查点及基线清单；隔离工具共用租约和断言改进按原节点跟踪，不当作已修复。 |
| **2.6 管理员批准** · 11-28，D-060 | 开始前、待审且设备可用才批准，保留占用并追加历史。隔离组合实测批准先行和拒绝先行两种等锁顺序，批准获胜时同一时段重申 409；正式只读终态未执行批准。 [联合验收](_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) · [提交 2c6380a](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/2c6380ac608b356df5f0be8251fa4882327e3eab) | D-059 关闭 D01 和 P01～P10，D02 已按原时段和锁内复核口径处置，不是待修缺陷。原 W01——隔离探针超时后处理线程与夹具清理竞态——仍是未证实的延期，需负责人确定后续是否核查。这里的 W01 不是 Story 2.5 的正式授权批。 |
| **2.7 管理员拒绝** · 11-28，D-060 | 开始前按授权拒绝待审、记录非空原因，申请人可见本人原因。隔离实测拒绝获胜后释放原占用，同一时段重申 201。与 2.6 组合 Django 149 通过、1 项既有可选 Chrome 跳过；正式只读终态不替代正向。 [联合验收](_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) · [规格](_bmad-output/implementation-artifacts/spec-2-7-reject-pending-reservation.md) | 首评两项实际偏离及必要回归已核对，D-059 关闭 R1-01～08，Y 首评无新延期，可选跳过不当作通过。请负责人核对首评、S0 后暴露偏差及可公开的封账证据入口，不重做或改判 R1。 |
| **2.8 管理员取消** · 11-29，D-064 | 受控取消待审或已批准预约，需原因。独立实测涵盖本人／管理员取消双序、输入闸口及历史，Django 158 通过、1 项既有可选跳过，PostgreSQL 探针 36/36。正式 17 条 Chrome 文档回执只走终态详情和确认拒绝，业务 POST 为零。 [验收](_bmad-output/implementation-artifacts/story-2-8-final-acceptance.md) · [提交 850d5fe](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40) | P01/P02 按 D-063 关闭，D01～D09 原延期及两项不采纳不变。请核对 D04 历史工具检出路径、D06/D07 的复用证据与用例名，以及与 2.5-D05、2.8-D02 相连的主状态／历史显示风险。 |
| **3.1 设备状态** · 11-30，D-067 | 管理员可切换维修、停用及恢复，留历史且不自动改已有预约。原机独立 Django 171 通过、1 项既有可选跳过，PostgreSQL／HTTP 探针 45/45，HTTP 权限拒绝 50/50；正式恢复为只读管理员走查，未补造状态写入或非空历史样本。 [验收](_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) · [提交 49f0b94](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/49f0b94b236a70073e20e5fe10f883ed6e11f62c) | D-066 的 D01～D06 仍开放。请核对是否继续按原历史展示、断言精度、故障分类、证据复用、权限标签和字符集测试节点维护。11-30 是实际验收日期，不倒填至计划结束日 11-29。 |

[原延期台账](_bmad-output/implementation-artifacts/deferred-work.md) · [负责人决定 D-055～D-067](decision-log.md) · [Sprint 计划与分工](_bmad-output/planning-artifacts/sprint-plan.md)。若出现影响正式 AC、安全性或数据一致性的新证据，再由负责人重判，不把开放延期一并销账。D-069 的 UI 专项及其两项 P3 不属于 Sprint 2 的五条 Story。

### 跨故事发现与建议处置

按架构和规格核对、对抗、边界与验证缺口三个评审视角交叉核查关键路径。以下是回到源码和既有证据后保留的发现。静态可达条件不等同于实测故障，未对每条路径重跑或声称没有其他缺陷。

| 发现 | 当前处置建议与下次预防 |
| --- | --- |
| **共享事务约束得以延续。** 申请、审批、拒绝、取消和设备状态变更复用设备行锁及锁后复核，业务状态与审计在同一事务。拒绝不等于回滚合法按需失效，执行器失败也不等于写失败。UI 增量 `49f0b94..69321fd` 未变更 service、model 或 migration。 [预约服务](reservations/services.py) · [设备服务](equipment/services.py) · [审计服务](audit/services.py) · [FR-017/018 追溯](docs/project-traceability.md) | 保留既有设计。用 **FR-017 → ADR-003/006 → 3.1 → 双向状态交错** 与 **FR-018 → ADR-004/005/006 → 2.2/2.8/3.1 → 冻结候选、等锁跨时刻及回滚** 两条链做抽查。延期不销账。 |
| **读展示仍有跨语句快照风险。** 管理端查询仅锁初始待审设备，已批准记录的摘要和原因／历史分次读取。2.8 已增加批准后取消写入，因此在 Read Committed 下，取消若在两次读取之间提交，静态路径允许页面旧摘要配新历史。3.1 的设备摘要与历史两次读取是同类边界。不是本轮实跑观测，不否定写入原子性或 NFR-001。 [预约查询与取消](reservations/services.py#L314-L474) · [设备历史查询](equipment/services.py#L219-L228) · [既有 2.5-D05、2.8-D02、3.1-D01](_bmad-output/implementation-artifacts/deferred-work.md) | 继续跟踪原编号。请负责人明确 2.5-D05 的后续验证处置，不把现有走查覆盖当作已验证两次读取之间的提交。以后安排定向交错，并分别断言状态摘要与历史行，不改需求或直接重写锁。 |
| **变更聚集于预约视图与服务。** 从 33ff1eb 到候选，`reservations/views.py` 净增 288 行，`reservations/services.py` 净增 194 行。取消、批准和拒绝有相似的入口校验、错误与返回处理，但角色、取消截止和原因各不相同，不能单凭行数认定结构缺陷或粗合并。 [预约视图](reservations/views.py) · [规格与不同 AC](_bmad-output/planning-artifacts/epics.md) | 当前不重构。维护相似入口时先对照完整业务分支和拒绝／未知结果，优先补共用断言与清晰的读写边界。 |
| **启动说明与运行证据是不同材料。** 本机批次绑定业务候选 `69321fd`，不证明后续 README 首次配置脚本已实跑。 [README 启动入口](README.md#windows-本地运行) · [本机归档](docs/final-integration-and-nfr-evidence-69321fd.md#本轮实际回执) | 对外使用说明只引用 README。负责人核对交付版本、说明和应纳入的脱敏证据，不把静态核对补写成运行结果。 |
| **目录筛选的正向匹配断言可补强。** 实现按编号、名称、类别、位置匹配。当前探针检查状态筛选、无匹配、清空和无新增 HTTP，不逐项断言四字段的关键词正向命中。不是当前筛选故障。 [筛选实现](accounts/templates/ui/_catalog_filter.html#L23-L37) · [现有探针](reservations/management/commands/verify_ui.py#L296-L317) | 建议下次维护分别用仅命中一个字段的夹具断言。维持 D-069 UI 人工结论，不扩大交付范围。 |

### 前轮行动、项目度量与实验 A

| Epic 1 开放行动 ID | 进展及建议状态（未写回） |
| --- | --- |
| `epic-1-retro-item-1-windows-preflight` | W01 有同型预检，最终隔离批有阶段回执。建议负责人核对原行动要求的各预检项是否都已落地；本轮不改状态。 [W01](_bmad-output/implementation-artifacts/story-2-5-w01-recovery-evidence.md) · [集成回执](docs/final-integration-and-nfr-evidence-69321fd.md) |
| `epic-1-retro-item-2-verification-evidence` | 已见候选 6 阶段退出码、成功标记、输入与归档散列，3.1 也保留失败后只读验证及恢复。建议负责人确认后可记 `done`。 [集成证据](docs/final-integration-and-nfr-evidence-69321fd.md) · [3.1 原件](_bmad-output/implementation-artifacts/story-3-1-final-acceptance.md) |
| `epic-1-retro-item-3-login-return-path` | 见管理员编辑及角色负例，但本轮未确认同一场景从匿名编辑入口跟随登录、管理员精确返回与师生仍拒绝的整条新回执。保持 `open`，不以普通导航替代。 [最初行动](_bmad-output/implementation-artifacts/epic-1-retro-2026-11-26.md) · [权限台账](docs/final-nfr-002-case-ledger-69321fd.md) |

### 规划深度选择与依据

本项目采用**完整方案设计**。同一设备的并发申请、审批与失效的时间边界，以及师生和业务管理员的权限隔离会跨越多个 Story。若由各会话分别解释，容易产生重复占用、状态转换不一致、越权读写或漏记历史。先以 FR-002、FR-007/008、FR-015/018 明确这些业务要求，再以 ADR-002～006、PC-003～005、PC-008/009 统一服务端授权、设备行锁、锁后判定时刻及状态与历史的原子提交。先定架构和 ADR，才能把共同的不变量拆成各 Story 可验证的 AC，最后在同一系统的两个 Sprint 中实施。 [正式 PRD](_bmad-output/planning-artifacts/PRD.md) · [架构与 ADR](_bmad-output/planning-artifacts/architecture.md) · [项目规则](_bmad-output/planning-artifacts/project-context.md) · [需求到测试追踪](docs/project-traceability.md)

这一档也增加了编写、维护和管理会话上下文的成本。实验 A 可说明两条路径在若干风险边界上的观察差异，但没有可比工时，不能证明全项目的净工时收益。

### 实验 A 封账分析

实验 A 以原 C（北京时间 **2026-11-29 23:59:59**）封账。X＝2.6，使用 `bmad-build` 并实际读入 PRD、架构与 ADR、项目规则和完整 Story 卡。Y＝2.7，另开开发会话，最初实际只收到「请帮我实现实验室预约系统中管理员拒绝预约的功能。」早期登记的长句是候选，不是实际输入。两组从同一业务源码版本 `10c193e` 起步。原件留在可信本机归档，仓库保留脱敏索引。以下按 PPT 第 29、34 页解释原封账数据，不重冻 S0、不改判 R1、不延长 C。 [实际输入及证据索引](docs/team/experiment-a-implementation-evidence.md) · [课程基线第 5 节](docs/course-requirements.md)

**实验过程与对照边界。** 两组分别保存独立评审前的初次实现结果（S0），再通过独立会话按统一标准首评（R1）。现有自动注入和工具记录未发现 Y 在保存 S0 前读取上游规划或 X 材料，但不能据此证明文件系统硬隔离。Y 原开发会话在保存 S0 后、Y 独立首评启动前，因人工交办及工具读取接触了 X 的规划、实现和评审材料。未发现 X 的评审结论直接进入 Y 独立 R1。Y 随后沿用原开发会话整改，因此后续整改阶段不能视为严格隔离，也不能仅凭材料接触判定其造成了某项整改或结果变化。本节的审计补充不属于下文的历史团队确认。 [原生时间与记录位置](docs/team/experiment-a-implementation-evidence.md#y-组实际输入与后续材料接触情况)

| 度量 | X | Y | Y−X |
| --- | ---: | ---: | ---: |
| 平均每 Story 独立会话 ID 数（各 1 Story） | 3 | 3 | 0 |
| 首轮独立评审通过率 | 0/1（0%） | 0/1（0%） | 0 个百分点 |
| 首轮命中项目规则（按规则去重） | 0 | 2 | +2 |
| 截止 C 累计 ADR 偏离 | 0 | 2 | +2 |
| 截止 C 因缺陷在 done 后返工的 Story | 0 | 0 | 0 |

**如何解读差值。** 按负责人提供的 PPT 第 29 页原文，`3／3` 是从开始到 D1 各新开三次正式对话，不是三个人机往返回合。按早期预登记口径补充核算六个正式会话里的组内事务，X 为 **14 条人工消息、10 个完成回合**，Y 为 **11 条人工消息、7 个完成回合**。Y 原开发会话办理跨组事务的 19 条消息和共享协调会话不摊入组内数据。补充数字不替代封账指标，也不能证明哪条路径更省工。首轮通过率和项目规则命中取自独立 R1，Y 的两项规则违反和两项 ADR 偏离均已存在于接触 X 材料前保存的 S0。累计 ADR 偏离和 done 后返工是截至 C 在实际执行条件下的观察值，不能用来推断整改完全隔离时的结果。 [逐阶段计数与排除规则](docs/team/experiment-a-implementation-evidence.md#人工消息与交互回合补充核算)

**为什么难度相当。** 两组都由管理员处理单条待审预约，都要校验权限、取得设备锁、判断开始边界并原子写入状态和历史，各有 8 条 AC。X 另查设备可用且批准后保留占用，Y 校验拒绝原因及申请人可见性、拒绝后释放占用。两者共享主要技术难点，但分支不同，不能据此断定工作量完全相同。 [2.6 规格](_bmad-output/implementation-artifacts/spec-2-6-approve-pending-reservation.md) · [2.7 规格](_bmad-output/implementation-artifacts/spec-2-7-reject-pending-reservation.md)

**差异可能来自哪里。** PRD 的 FR-013／018 明确了拒绝原因和到期失效的业务边界，ADR-004／005、PC-004／005 与正式 AC 将其落实为授权、锁后重读、唯一取时及按需失效的顺序。Y 的开场单句没有这些约束。Y 出现的两处短路与缺少显式上下文相符，拒绝原因带来的特有输入分支也可能解释差异。X 首评同样有变更请求，但无已确认的 PC 或 ADR 实现偏离。不把测试缺口当作实现偏离，也不能分离需求、架构、项目规则、故事难度与既有源码各自的因果贡献。 [FR → ADR → Story → Test 证据](docs/team/experiment-a-implementation-evidence.md)

| PC 规则 | 实际如何起作用 |
| --- | --- |
| **PC-004 锁后唯一业务判定时刻** | 独立首评据此拦下 Y 的两处短路。无效原因提前返回，未进入锁与取时；终态在锁后重读之后、取时之前短路。后者虽然原 HTTP 409 和零写入符合预期，实际数据库取时为零次，仍违反 ADR-004。独立复核确认整改，封账仍按两处实现根因、一个 PC-004 命中处理。 |
| **PC-005 授权范围内按需失效** | 独立首评据此拦下 Y 的到点待审漏失效。已授权且到达开始时刻时，缺失或空白原因使请求返回 400，合法 FR-018 失效和系统历史根本没发生，不是已经失效后被回滚。复核确认整改，不扩大到无权限、CSRF 或畸形输入，也不让拒绝 POST 扫描无关预约。与 PC-004 同属首评 R1-01，关联 ADR-004/005。 |
| **PC-003、008、009、014 是共同校验约束，不额外计数** | 共同设备锁和锁后复核由双序实测验证；服务端角色和归属用合法及拒绝对照查核；状态与审计共同提交由读回和故障验证。PC-014 区分「保留合法失效后拒绝业务动作」与数据库失败的整体回滚或提交未知。这些规则解释了所需保护和证据，没有把关联规则、同根因或测试缺口重复加进封账的两条规则命中。 |

**12 条 Story 情景估计，不是实测也不是工时预测。** 假定每一条都像这对任务、上下文可复用、差值线性累积，Y 相对 X 会多 24 次规则命中、24 个 ADR 偏离，仍没有会话、首过数或 done 后返工的差异。规则命中和 ADR 偏离可由同一根因驱动，不能相加成 48 次避免整改。只有实际少花的整改、复审和跨人交接成本超过编写及维护规划的成本，规划投入才会被抵消。本实验未采集可比工时或成本，**不能判定按 12 条外推能否抵消投入**。可取的做法是在共享事务、授权和失效边界保留简短、可测试的规格与规则，不据此宣称每个故事都需要完整规划。

| 条件变化 | 可能怎样改变情景结论 |
| --- | --- |
| **故事数** | 如果更多故事复用同一套状态机、锁与权限，规划编写成本可由更多故事分摊，并减少重复澄清；如果多出来的多是独立或低风险任务，每条沿用完整模板未必划算。12 本身不是盈亏点。 |
| **团队人数与交接** | 并行开发、审查人轮换或跨角色交接增多时，共同规则可能减少各自推断的歧义；若仍由一位熟悉项目的人实现、接口很少，重复写完整规划的收益可能较小。实验不是不同团队人数的对照。 |
| **领域熟悉度** | 对预约权限、时间边界和事务语义不熟，或同一产品由新成员维护时，显式约束更有价值；熟悉领域且已有稳定、可验证的共用源码时，短规格可能达到相近效果，但不能省略高影响边界。 |
| **变更频率与范围** | 频繁改动若触及多个角色、状态或接口，维护一处共享决策和验证映射可能更划算；若需求经常重写且变化局部，过早固化的长文会反复维护。采用短小、随变更更新的规则较稳妥；本实验未操控变更频率。 |

因此，若共享约束被多次复用、交接频繁且误解会造成昂贵复审，规划可能由净投入转为净收益。若故事彼此独立、成员熟悉领域、约束已由稳定接口和测试表达，或者计划频繁失效，文档维护可能反过来超过节省的成本。这些是反转条件，不是实验观察到的盈亏。

**控制条件与归因局限。** 实验实际执行于 **2026-11-28**。项目负责人 **吴亚彤** 于 **2026-12-07** 本人书面确认，X、Y 两组均由其实际操作。这是事后人工确认，不是执行当日的机器身份回执。原生记录支持同日、同一 Codex CLI 宿主及同一模型配置。两组共用评审材料、核验矩阵和变更请求门槛，执行步骤则有差异。X 在原生会话外完成同轮补证，Y 在 R1 内完成实测，严重度措辞也不完全相同。每组只有 1 条 Story，非随机分配且 Story 与路径绑定。任务顺序、既有源码的隐含约束和操作者知情也可能影响比较，因此不能用这两个样本证明完整规划普遍更优。2.8 共用表单整理不是缺陷返工，3.1 的 11-30 复验不进入 C。 [PC 原文](_bmad-output/planning-artifacts/project-context.md) · [控制条件与证据边界](docs/team/experiment-a-implementation-evidence.md#回顾与结题分析边界) · [X/Y 联合验收提交](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/2c6380ac608b356df5f0be8251fa4882327e3eab)

### 三名成员统一确认与历史反馈

**确认记录 · 2026-12-01（北京时间）。** 根据本会话补充的人工确认，吴亚彤、罗思婕、周何馨三名组员已统一确认，同意按本会话已审阅的 Sprint 2 复盘结论定稿。此处只记录共同结论，不补写会议经过、个人发言或签名。

本次确认未提供单独的修改意见或新增行动认领，因此不代填。上文的改进建议仍为建议，既有行动和延期记录不变。

目前可核对两份署名的 11-19 Sprint 规划审核原文，以及吴亚彤的已有决定。D-014 根据仓库的决策记录转述，D-059 已比对带散列的人工验收原件。以下为已有反馈的原意及其已证结果，不补写三人曾举行 Sprint 2 收尾会议，也不把历史意见当作本次发言。

| 成员 | 已有贡献与真实反馈 | 当时提出的改进或取舍 | 既有分工 |
| --- | --- | --- | --- |
| **罗思婕** | 署名完成业务审核，指出 Sprint 1 只支持申请与查询，提交成功不等于可用设备，且当时不能撤回误提交。认为 Sprint 2 再完成审批、取消和维修停用顺序合理，不能仅按 8／5 条数推断工作量。 [审核原文](docs/team/sprint-planning-business-review.md) · [审核提交 1b856d6](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/1b856d63f7a6a24f2d932a37f5bdc0e3827a315a) | 建议明确第一轮受控演示边界、保留依赖顺序。维修停用保留既有批准预约、由管理员筛选人工处理，师生仍能看到设备当前状态。这些作为历史业务意见，已交付行为见 3.1 证据。 | 业务流程与需求验收规则审核。 |
| **周何馨** | 署名完成质量审核，指出 20×10 当时只有验收定义没有运行、T-02 原复查节点已过，并提前指出 2.6/2.7 不完全等难及上下文串扰风险。 [审核原文](docs/team/sprint-planning-quality-review.md) · [审核提交 7538f7f](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/7538f7f80831d1bc90ebe6ca5d9b171caf979f5a) | 建议保留完整并发标准，留真实锁等待和最终状态，分离标准与边界组，冻结实验隔离条件，不能将文档校验算作实跑。后续原机回执及实验偏差可供核对。 | T-01～T-04 和质量证据检查。 |
| **吴亚彤** | 负责技术实施与项目组织，审阅两份规划审核后在 D-014 批准保留 8／5。D-059 原件确认关闭已复核的 X/Y 项、维持两组首评 0% 和 Y 偏差；D-067 记录原机定向恢复与 Story 3.1 按证据关闭，D-069 另为 UI 专项。 [规划意见处置](docs/team/sprint-planning-review-disposition.md) · [负责人决定](decision-log.md) · [D-059 原件索引](docs/team/experiment-a-implementation-evidence.md) | 既有实际取舍是保留正式 AC，只补必要证据，不重跑已封存首评；3.1 仅在限定范围核对后关闭，不用该决定代替项目签收。 | 技术实施、取舍和最终确认。 |

### 验收建议与负责人实际确认事项

**Sprint 2 和全项目的正式验收均待负责人分别决定。** Story 验收、本机技术结论和 D-069 的 UI 专项签收均按原范围引用，不代替整体决定。以下是待确认项，不是已议定或已认领的改进行动。

#### Sprint 2 验收待负责人确认

- 确认以 Story 2.4、2.6、2.7、2.8、3.1 的 5/5 逐项验收为依据，是否接受 Sprint 2 的整体交付。保留计划结束日 11-29 与 3.1 最后实际验收日 11-30 的区别。 [逐项验收索引](docs/final-acceptance-prep.md)
- 确认 Sprint 2 相关遗留事项的处置，记录整体验收的实际日期、结论和保留项。前轮行动和延期项沿用原编号与状态，除非有明确的新决定。三人已确认复盘定稿，不再作为待办，也不替代 Sprint 2 整体验收决定。 [延期台账](_bmad-output/implementation-artifacts/deferred-work.md)

#### 全项目验收待负责人确认

- 确认最终交付版本，以及是否接受 `69321fd` 本机集成、NFR-001 历史实测复用和 NFR-002 逐例核验的技术结论及适用范围。核对剩余项目级风险和延期处置，记录全项目验收的实际日期、结论和保留项。 [最终验收草稿](docs/final-acceptance-draft-69321fd.md)
- 核对交付分支上的 README 配置、启动和使用入口、脱敏证据、实验 A 封账索引、团队分工与 AI 使用声明，以及约 10 分钟的真实演示录屏及链接。操作说明不算实测回执。确认课程提交的具体时刻与入口，最终只提交唯一 GitHub 项目仓库链接。 [README](README.md#windows-本地运行) · [课程基线](docs/course-requirements.md)
