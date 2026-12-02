# 候选 69321fd · NFR-002 收尾

2026-12-01（北京时间）。**NFR-002 技术验证 175/175（100%），失败 0，已登记的适用用例缺证 0。** 结论限于候选 69321fdefe7a109dd15e15f2e7ec9bbdab0bba66 和正式矩阵的角色、入口、目标及授权条件，不是负责人签收。

[正式 PRD](../_bmad-output/planning-artifacts/PRD.md#nfr-002-权限隔离) · [原项目权限矩阵](nfr-002-permission-matrix.md) · [上一轮候选矩阵](final-nfr-002-matrix-69321fd.md) · [19 路由逐例台账](final-nfr-002-case-ledger-69321fd.md) · [统计及输入散列](../_bmad-output/implementation-artifacts/nfr002-closeout-reconciliation.receipt.json) · [Git 候选](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/69321fdefe7a109dd15e15f2e7ec9bbdab0bba66)

## 必补四格及额外缺证

| 实测 | HTTP 和判定 | 信息及副作用 |
| --- | --- | --- |
| HEAD /identity/ 未知会话 | 提交从未发放、数据库无对应行的会话夹具，302 回登录页并保留身份页回跳 | 无正文、身份或角色信息，未建立认证会话，五表前后相等。 |
| HEAD /identity/ 已到期会话 | 正常登录签发后保留会话行，仅将它的过期时间置于过去，再发 HEAD，302 回同一登录入口 | 与未知会话为独立夹具和 HTTP 回执。无正文或身份信息，未建立认证会话，五表及会话行前后相等。 |
| POST /reservations/manage/{id}/approve/ 初始停用 | 管理员真实登录后，首次访问目标前已停用。表单 CSRF 被接受，登录守卫因无有效身份返回 302。另用独立会话省略令牌，CSRF 阶段 403。 | 不泄露受限详情。目标仍为到期待审，不触发 FR-018。独立未来有效占用保留，预约、占用、历史均不变，零业务 SQL、判时、提交。 |
| POST /reservations/manage/{id}/reject/ 初始停用 | 独立管理员账号、会话及目标。首次到达时账号已停用，有效 CSRF 被接受，登录守卫 302。省略令牌的独立对照为 CSRF 403。 | 不泄露预约、申请人、设备或处理原因，预约、占用、历史不变，零业务 SQL、判时、提交。 |
| 对账补证 | 身份 GET 的真实到期会话 302。管理员详情缺失对象由匿名、普通学生、教师、带旗标学生和停用管理员分别访问，返回 302／403／403／403／302。本人详情在真实等待设备锁时，分别停用或改成非申请角色，均返回 403。 | 均验证拒绝、无受限数据泄露、不改变预约／占用／历史。本人详情两案替换查询实现变更前的旧 I6 读用例，不叠加。 |

有效 CSRF 的两个停用管理员 POST 被身份守卫拦截，**不属于 CSRF 403，也不同于有效登录的普通用户被业务角色拒绝的 403。** 回执只保存判定和快照／散列，不记录令牌、会话值、密码或完整响应正文。

- [必补四项及两个 CSRF 对照](../_bmad-output/implementation-artifacts/nfr002-closeout-run-20261201-162136-582-2e5f49567b6c4477ad5e2635b027b6bc/cases.jsonl) · [归档清单](../_bmad-output/implementation-artifacts/nfr002-closeout-run-20261201-162136-582-2e5f49567b6c4477ad5e2635b027b6bc/archive.sha256)
- [六项对账补证](../_bmad-output/implementation-artifacts/nfr002-closeout-run-20261201-162757-583-ed02a3326e0a4d59b317e3683e1ea074/cases.jsonl) · [归档清单](../_bmad-output/implementation-artifacts/nfr002-closeout-run-20261201-162757-583-ed02a3326e0a4d59b317e3683e1ea074/archive.sha256)
- [本人详情两项锁后撤权](../_bmad-output/implementation-artifacts/nfr002-closeout-run-20261201-163546-478-8f1ae858feda470baa264b125f616a5c/cases.jsonl) · [归档清单](../_bmad-output/implementation-artifacts/nfr002-closeout-run-20261201-163546-478-8f1ae858feda470baa264b125f616a5c/archive.sha256)

## 分母和对账方法

| 类别 | 复用计入主分母 | 本轮计入主分母 |
| --- | ---: | ---: |
| 未知／错误登录凭据 | 2 | 0 |
| 角色拒绝 | 71 | 3 |
| 匿名 | 36 | 1 |
| 未知、已到期、注销后或停用会话 | 32 | 6 |
| 异主 | 8 | 0 |
| 等锁期间撤权 | 14 | 2 |
| **通过／适用** | **163/163** | **12/12** |

分母外单列 **57 个合法对照、7 个同形对照、22 个 CSRF、32 个格式、7 个方法检查**。未挂载的 /admin/、/register/、/accounts/register/ 为 3 个不适用入口记录，不计授权分母。计数采用已有矩阵列明的授权等价类，不穷举无关 HTTP 方法或替换编号。

台账唯一键是身份／会话、路由、HTTP 方法、对象归属或存在／到期风险、授权阶段。同键只取主证。3.1 的第二个普通学生在同一管理入口不增计，旗标身份保留。2.5 已覆盖的现存设备筛选不重复累加 3.1，缺失设备筛选独立。缺失本人预约只作为异主同形对照。历史每条证据定位到 JSONL 行号／数组索引，或实际通过的方法行和具名子断言。实验 A 的本机原件只读复算，不复制原始请求，路径及输入散列保留。

## 环境与验收边界

候选本地 HEAD 和本地 origin/main 跟踪引用匹配，活跃源码未改。三个成功批次均只连接 127.0.0.1:5433/test_lab_booking，以 lab_booking_test 运行，PostgreSQL 17.12、Read Committed。原生退出均为 0，前后候选源码散列一致。五表业务／会话基线归零，12 表、19 条迁移及权限快照相同，回环服务停止。清理范围不包括回退序列计数。

两次未完成的取证批次原样保留。首批是探针包装语法错误，第二批误把正确登录回跳中的原请求路径识别为详情泄露，实际状态、CSRF、业务 SQL 和快照已留存。只修取证脚本、不改业务源码。最终集成、NFR-001、教师拒绝入口和历史全量回归未重跑。没有提交、推送或代签。课程基线 §4.1 的 FR→Story／AC→Test 见 [项目追溯](project-traceability.md)。

### 必要时在普通 Windows PowerShell 重现

本轮已实跑。下列命令只重现对应缺证切片，并各创建新目录。

```powershell
Set-Location -LiteralPath 'F:\softwork\SE-Management\bmad-lab-booking-system'
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-nfr002-closeout.ps1' -Scope Initial
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-nfr002-closeout.ps1' -Scope Supplement
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-nfr002-closeout.ps1' -Scope LockRead
```
