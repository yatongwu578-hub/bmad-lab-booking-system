# Story 3.1 正式运行 · 管理员取证定向恢复

状态仍为 `review`。本记录承接 [D-066](../../decision-log.md) 的最小正式冒烟范围，不是最终验收。原始批次 `F:/softwork/outputs/story-3-1-formal-20261130-190001-778-25093cdc/` 保持原样。已核对 `SHA256SUMS` 的 60 个文件，清单自身 SHA-256 为 `4C2B4DECA8104A36AEEA3514EDB98376A5F0F7983B3C3E986ED0EF3A34733CCC`。

**归档说明。** 此页描述恢复前状态及当时使用的命令。定向恢复已通过，不再重放。见[最终验收](story-3-1-final-acceptance.md)。

## 原始失败与有效结果

- `cdp-admin` 原生退出 `1`。stdout 记录 Chrome 取证就绪，stderr 为 `STORY25_W01_BROWSER_FAILED: CDP receipt timed out for Page.navigate.`。管理员成功完成登录及身份断言。下一步设备详情 `GET /equipment/1/` 未出现在 CDP 请求或 HTTP 守卫记录中。身份断言至报错约四秒。未触发详情页 DOM 断言，也没有对应的鉴权、CSRF、防写拒绝或业务异常证据。服务端两条 `WinError 10054` 均发生在 WSGI 读取原始请求行时，不能单独证明超时的底层原因。
- 真实运行已越过先前的迁移比较阻塞。授权前、浏览器前、浏览器后三次只读回查均正常退出，19 条 `app/name`、结构和业务快照一致。预约 2、设备 2、历史投影 1、账号安全投影 3，投影散列不变。浏览器前后历史设备关联散列也一致。防写守卫没有拒绝事件，记录的 POST 均为登录或退出的技术会话操作，没有设备状态或预约业务 POST。
- 授权原生退出 `0` 且唯一提交标记为 `STORY31_FORMAL_GRANT_COMMITTED`。相对于授权前，权限增量只包含 `lab_booking_app` 的 `public.equipment_equipment.UPDATE(status)` 和 `public.audit_operationhistory.SELECT(equipment_id)`，无表级新增和转授权。授权后及浏览器退出后，以运行角色只读回查均确认两列有效。恢复路径不包含 `GRANT`，若实时 ACL 与成功回执不符则停止。
- 原服务就绪事件确认启动器 PID `11792` 与实际服务 PID `28196` 的直接父子关系。守卫末条为 `stop`，服务原生退出 `0`。现场检查原服务 PID 均不存在，`8007` 与四个原 Chrome 调试端口 `50367`、`58977`、`52056`、`53794` 均无监听。没有终止未知进程。
- 匿名、学生、教师三段已全部成功，合计 20 个有效文档请求。原管理员 3 个文档请求保留在失败档案中，不计入恢复覆盖。正式样本设备 `1` 无非空设备历史，按照 D-066 不造样，非空分支沿用独立隔离验证证据。

## 只补管理员取证

管理员后续允许页的导航改用既有已实测的异步 CDP Runtime 导航方式，仍逐项核对实际 HTTP 方法、同源路径和查询、响应状态及页面断言。回环守卫复用隔离验证的多线程 WSGI 模式和限时读取，防止单个空闲连接阻塞业务请求。沿用既有 Chrome 取证、UTF-8 日志、分流文件、原生退出码、PID 归属和唯一证据目录做法。未放宽守卫、未加入重试，未改动业务源码。

使用原批次目录运行 `-PrepareOnly` 已退出 `0`。它验证了清单与归档原生退出回执、已提交的精确授权增量、19 条迁移回查和三个通过角色，生成了定向恢复回执。生成服务的 Python AST 和 Chrome 驱动的 Node 语法均通过。此步骤没有访问正式库，也没有启动 Chrome。

在普通 Windows PowerShell 执行以下一条命令。不要再运行不带 `-ResumeAdminFrom` 的旧命令。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-story-3-1-minimal-formal.ps1' -ResumeAdminFrom 'F:\softwork\outputs\story-3-1-formal-20261130-190001-778-25093cdc'
```

恢复先核对原档、实时迁移、结构、ACL、业务快照与设备样本，再只启动管理员 Chrome 取证，最后重作业务快照及 ACL 只读回查。保留新批次路径、`STORY31_FORMAL_SMOKE_OK`、`formal-receipt.json`、各阶段真实退出码和 SHA 清单。核对这些实际成功证据之前不标记 `done`、不录入最终验收决定、不提交或推送。不重跑 Django、隔离探针或 NFR-001 历史测试。
