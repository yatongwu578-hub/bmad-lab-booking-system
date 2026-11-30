# Story 3.1 · 隔离验证交接

2026-11-29｜BMAD 6.12.4 Build Step 3｜`in-progress`。已实现单一设备状态维护切片，不是开发自测通过或独立评审。 [规格](spec-3-1-equipment-status.md) · [正式 AC 与取证矩阵](story-3-1-checkpoint-1.md) · [决定 D-065](../../decision-log.md#d-065-2026-11-29-负责人批准-story-31-实施)

变更只落在设备入口、同一设备锁下的状态写入及设备审计服务。受影响预约由管理员主动打开原筛选，设备状态变更/设备历史不触发 FR-018。基础资料与状态更新各写各列，预约、拒绝/批准和取消的服务、共享锁查询、时钟、FR-018、数据库配置和迁移均未改。历史 NFR-001 的 20×10 标准组仍适用，不重跑；本 Story 的设备交错、受控边界和真实事务故障必须取得新回执。Story 2.8 的 36 组探针原证不覆盖本次改动、原件保留。 [NFR-001 历史证据](story-2-1-final-acceptance.md) · [2.8 原证](story-2-8-final-acceptance.md)

唯一实施基线为 [850d5fee8cbbfbdd72b11af84da187622b219c40](https://github.com/yatongwu578-hub/bmad-lab-booking-system/commit/850d5fee8cbbfbdd72b11af84da187622b219c40)。核对了 PowerShell 解析、既有 159 个测试名与本 Story 代码差异。沙箱中使用原 `.venv\Scripts\python.exe --version` 退出 103，无法访问其基础解释器，同时受保护的 `pgpass` 不可读。未在沙箱重跑，不替换解释器，不声称已取得新测试结果。本次没有连接数据库、迁移、GRANT 或正式冒烟。

在普通 Windows PowerShell 运行一次下列命令。脚本自行定位仓库、获取隔离租约，固定使用 `127.0.0.1:5433/test_lab_booking` 和原环境。无需填写结果表。

```powershell
& 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -NoProfile -ExecutionPolicy Bypass -File 'F:\softwork\SE-Management\bmad-lab-booking-system\_bmad-output\implementation-artifacts\run-story-3-1-isolated.ps1'
```

把窗口打印的批次目录发回即可。预期（**尚未执行**）保留并匹配 159 个旧测试名，加 13 个新 Django 测试，发现共 172 项。新增必需项不跳过，唯一可选旧 Chrome 项按实际记录。独立连接探针为 45 个场景，实际 HTTP 角色矩阵 48 个入口用例及 2 个锁后撤权用例，格式和 CSRF 负例不混计。脚本分别归档原始 stdout/stderr、各原生退出码、SQL/阶段结果、快照、夹具清理和散列。成功后应有 `batch.receipt.json` 的退出 0、`batch.stdout.txt` 的 `STORY31_ISOLATED_BATCH_OK`、`regression-counts.txt`、`probe.jsonl`、前后快照及 `archive.sha256`。失败也保留原始输出，不用历史结果填补。

须核对实跑回执及验收矩阵后才进入 `review`，新会话执行独立 `bmad-code-review`。不接触正式数据库、不将 ACL 授权包含在此批次，不标 `done`、不自动提交或推送。保留 Sprint 8/5、实验 A 原件/口径/共同截止及历史工作树证据。 [课程基线](../../docs/course-requirements.md)
