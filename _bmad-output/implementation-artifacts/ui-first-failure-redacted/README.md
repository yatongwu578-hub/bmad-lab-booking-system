# 首次 UI 隔离验证失败 · 脱敏副本

这是 2026-11-30 首批失败的可审阅副本，不是新一次测试。原始批次及原清单保留在本地，不纳入提交，也不从公开索引链接。

- 原生 Django 退出 **1**。运行 172 个方法，170 通过、2 个失败方法、0 错误、0 跳过。Django 原始页尾为 `FAILED (failures=3)`，其中两条断言分别来自学生和教师子测试。旧启动器计数文件只登记了 1 个显式 `FAIL` 方法行，其数值原样保留，不作为最终计数依据。
- 两个失败方法是 `reservations.test_occupancy.EquipmentOccupancyTests.test_ac7_empty_and_past_do_not_imply_reservable_and_submit_rechecks` 和 `reservations.tests.ReservationTests.test_ac1_both_roles_follow_detail_submit_with_csrf_and_read_own_result`。可选旧 Chrome 检查实际执行并通过。
- 在原 stderr 的两处隐藏字段值位置使用 `[REDACTED]` 占位，其余日志文字不改。副本回执只重算 stderr 字节数和摘要，退出码、stdout 校验和编码口径不改。复制前校验了原件 20 个归档成员，副本逐文件检查未包含任一被移除的值。不要把副本清单与本地原件清单混用。

[退出回执](regression.receipt.json) · [脱敏 stderr](regression.stderr.txt) · [原输出计数文件](regression-counts.json) · [副本 SHA-256 清单](archive.sha256)
