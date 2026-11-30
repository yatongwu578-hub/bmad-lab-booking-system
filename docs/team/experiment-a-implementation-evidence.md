# 实验 A · 实施、度量和证据索引

**期末统计按预登记 C 封账，2026-11-29 23:59:59（北京时间）。** D1 为 2026-11-28T21:10:43.0878369+08:00 的实际首次 done。X 是 Story 2.6（规划支持的 Build），Y 是 Story 2.7（直接实现）。两项取相同业务源码版本 10c193e289753592903549dcd483c65ff3886bb1，分别冻结、独立审查并验收，再按 2.6 → 2.7 集成。预登记人工原件 SHA-256 为 `3A1B06F676356E1AB52201465FBC67F9CFDA505E8427A9BCF018728FFBB5CC57`。 [联合验收](../../_bmad-output/implementation-artifacts/story-2-6-2-7-final-acceptance.md) · [2.6 规格](../../_bmad-output/implementation-artifacts/spec-2-6-approve-pending-reservation.md) · [2.7 规格](../../_bmad-output/implementation-artifacts/spec-2-7-reject-pending-reservation.md) · [D-058～060](../../decision-log.md)

## 按 PPT 29 / 34 的五项记录

| 项目 | X · 2.6 | Y · 2.7 | 口径及证据 |
| --- | --- | --- | --- |
| 平均单 Story 实际对话次数 | 3/1＝3 | 3/1＝3 | 两组实际首次 done 已发生。原开发、独立 R1、针对性独立复核各一；同 ID 续接整改或 Step 05、内部子代理、准备和未开始对话的启动失败不另计。 |
| 首轮 code-review 通过率 | 0/1＝0% | 0/1＝0% | 两份 R1 有变更请求，后续通过不覆盖。 |
| 违反 project-context 规则次数（R1 主值） | 0 项已确认 | 2 项已确认 | Y 命中 PC-004（两处但规则去重）与 PC-005。未确认的假设和仅有测试缺口不计。 |
| 与 ADR 冲突的实现次数（截至 C） | 0 | 2 | Y 的 R1 两处独立根因分别是无效原因绕过锁后时钟及合法失效，以及终态先于采样短路。截止前无新增确认偏离，修复不抹除累计数。 |
| done 后需再修改的 Story 数（截至 C） | 0 | 0 | 核对 D1、集成发布、2.8 增量和 3.1 截止前原档，未见两条 done 后因缺陷重开或修改。D1 前整改不计。 |

| 组 | 原开发与同会话整改 | 独立 R1 | 针对性独立复核 |
| --- | --- | --- | --- |
| X | 01a22061-d073-7c71-b0eb-08392c7f62fb | 01a220cf-f8a2-7b42-983b-0338d46b6538 | 01a221f5-2eca-7521-80a2-29a42c4a9d5e |
| Y | 01a2204b-af50-7cb0-b880-846f4664cada | 01a2214d-c570-7582-b1ac-3f4d1317bdf6 | 01a221f5-fe11-7122-a630-de067150ed38 |

## 原始证据位置及散列

原件在项目可信本机实验归档 experiment-a-preparation-10c193e。以下仅公开可追溯摘要和 SHA-256。原生会话、凭据、Cookie、令牌、正式详情正文及可识别业务原件不放入公开 Git 历史。测试结果、PC/ADR 原判和不同版本的工具均保留。查询详细原件由负责人按归档名称与散列核对。

| 实际阶段与原件名称 | 标识或 SHA-256 |
| --- | --- |
| X S0 Git 冻结 | a400c77efe4141e2d6bd4638e59b172e0d29f2ac |
| Y S0 Git 冻结 | 502b5ec7390b1c0ae5e617172e4d4b6569038ba7 |
| X 同轮独立 R1 封存结论 r1-conclusion.md | 57B7E883CABAC9758CAA2B5FCF0625B1C1879AD5623363EDBC0460C0D1F38913 |
| Y 独立 R1 r1-original-review.md | C9FEB6BCB57098DB3CAC15A8A1D17A178542988A8503F39CBB5D332989BD5F56 |
| X 整改后复核归档清单 review-x/SHA256SUMS | 9560F65DD0CF356D3546144B174353F033B9E49112F96E3E4E940CE5F73EF8D7 |
| Y 整改后复核归档清单 review-y/SHA256SUMS | F3F06DC8C518054E113C1EDE73ABA6FB6679B128AEB9A3D018B965ED891F664F |
| D-059 候选人工验收 owner-acceptance-D059.md | 87207B1BD4FA76A45FDE9F48D8035BC9421B8B842FD7422E1CA004F5D8BF4A3C |
| X Step 05 原会话与本地状态回执 | 1A09E0388F80C81B4649A21BC574481B364A415C29A64363E7A12E0535B1CAFA |
| 集成源码 integrated-source-receipt.json | 36FBED07FAB4AC1630CCB30AF48032750B074D0BAC7DAE425545838ADA5B4606 |
| 全量和双序 PostgreSQL 组合实证 integration-unified-203159-verified.json | D5DB5398D33D8FECA43961F6A5375B6FD671A154A901383E725C21EC55D5E461 |
| 正式只读 formal-readonly-204808-verified.json | 8BA5275E891D4E5F1467DD14FF831FCC3D5E21DBC175F2821FF5729E729A5438 |
| 正式第一次失败 formal-detail-205458-audit.json | EB4DC753F23079B739C1A9855B08CEA419B81939F66F80700884F6A2CDF87957 |
| 原 / 修复后守卫启动脚本 | 6595E843A22C51924AFA3534B29C5C40612500436921D878839EA3F9B945F696 / 4AEF188527D66702BBAB0DABAC653EE36A20556ECB9F29F290F504CBD967138D |
| 正式成功 formal-26-27-detail-20261128-210544-286/formal-detail-receipt.json | 5BADFDC029FF40FCBFB4F8B80832BFDE2D7E5FD0FBDDE5808F7590BC7E5D9181 |
| 同一正式成功批 40 项证据清单 SHA256SUMS | FA80CAC7132BDEC8CB6D8507FE28851E127BF8D5858546650CDC2C9416CAD91F |
| Y 在 S0 后跨组信息暴露审计 | 06C1300093E1EAA120EEF11E82247BC9AE6894B85156E5D19E298A9D0EF83534 |

X 的 S0 后测试整改、P06 原始成功阶段与外层退出码未捕获的补证，以及 Y 的定向、PostgreSQL 和全量证据，均通过各自的复核 SHA256SUMS 追溯，未重新冻结。Y 的原开发会话在 S0 已封存之后、整改之前接触到 X 评审材料，不能称整改阶段依旧严格隔离；并无据此改判 S0 或另开的 R1，也不据此断言某处实现的因果来源。未为正式场景创建安全待审核样本，正向写入、表单及故障由隔离原件证明。

## 回顾与结题分析边界

- 截至 C，Y−X 的五项差依次为 0 次、0 个百分点、+2 条规则、+2 个 ADR 偏离、0 个返工故事。审批／拒绝同是管理员处理单条待审、开始时间和单事务审计，但批准另查设备可用、拒绝有原因及申请人可见边界。差异集中在锁后时钟与 FR-018 的业务拒绝边界，不能分离需求、架构与上下文各自贡献。
- 截止证据是 [2.6/2.7 发布](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/2c6380ac608b356df5f0be8251fa4882327e3eab)、[2.8 增量](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40) 与 [3.1 截止前原档](../../_bmad-output/implementation-artifacts/story-3-1-run-20261129-232326-285-e1c9e5b618534f2cbb619f31922dda1e/source-before.sha256)。2.8 只将拒绝表单共用清理抽到基类，未改原语义，不是因缺陷返工；3.1 未改变审批／拒绝流程。11-30 复验不计入观察期。
- 12 故事线性情景为 0 次会话差、0 个首过差、24 次规则命中差、24 个偏离差、0 个返工差。两类问题计数可能有重叠，不能累加成 48 项收益，也不能直接兑换工时。对共享事务、授权与失效边界，团队有依据保留可复用的短规格与显式规则；没有同尺度工时证据，不能判定全套规划的净工时收益。
- 样本仅二且非随机，故事与路径绑定；操作者知情、实现和审查的顺序、成熟源码隐含约束，以及 Y 的 S0 后、整改前跨组材料暴露都限制归因。未重冻 S0、重评分 R1、延长 C 或倒填观察。
