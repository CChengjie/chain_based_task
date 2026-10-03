# 06–10 运行诊断

当前版本的小子集诊断；不能作为全量通过率。覆盖定义报告见 [summary.md](summary.md)。

| 节点 | 候选 | 选定断言 | 清理 |
|---|---|---|---|
| 06_FED-CUMULATIVE | B | {"FAIL": 2, "SKIPPED": 4} | 0 |
| 06_FED-CUMULATIVE | ref-answer | {"FAIL": 2, "SKIPPED": 4} | 0 |
| 07_RPT-CUMULATIVE | B | {"FAIL": 2, "SKIPPED": 4} | 0 |
| 07_RPT-CUMULATIVE | ref-answer | {"FAIL": 2, "SKIPPED": 4} | 0 |
| 09_C311-CUMULATIVE | B | {"SKIPPED": 6, "FAIL": 2} | 0 |
| 09_C311-CUMULATIVE | ref-answer | {"SKIPPED": 6, "FAIL": 2} | 0 |
| 10_OPS-CUMULATIVE | B | {"SKIPPED": 6, "FAIL": 2} | 0 |
| 10_OPS-CUMULATIVE | ref-answer | {"SKIPPED": 6, "FAIL": 2} | 0 |
| 08_WEB-CUMULATIVE | ref-answer | {"PASS": 5, "FAIL": 2} | 0 |
| 08_WEB-CUMULATIVE | B | {"FAIL": 7} | 0 |

UTC公开help接口与交付说明在旧候选中不满足，保留真实FAIL。FED/RPT需要浏览器会话或报表角色/操作映射，C311/OPS需要客户业务、备份/恢复等夹具；缺少能力逐断言BLOCKED，旧runner记录为SKIPPED。WEB保留真实浏览器正负结果。具体原因、版本hash和证据路径见 [runtime-summary.json](runtime-summary.json)。

评测器内部context秘密扫描误报已修复；响应、日志与receipt扫描回归通过。历史环境错误与临时重建读取错误单独留存，不当作产品失败。全量产品评测、完整语义闭包及附约原子覆盖尚未认证。
