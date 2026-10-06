# 01–11 关联率修复记录（2026-10-06）

本轮完成来源→断言→case的重建，并通过每个节点的 `evaluation/run.sh --validate-only`。覆盖率统计使用当前权威 workorder 的全部定位点作为分母，直接 `workorder_refs/source.provisions` 作为分子；没有删除定位点、合并分母或把 setup 当产品断言。

| 节点 | 本节点直接关联 | 累计直接关联 | case数 | 配置验证 |
|---|---:|---:|---:|---:|
| 01_FND-CUMULATIVE | 170/178 (95.51%) | 170/178 (95.51%) | 48 | PASS |
| 02_SYS-CUMULATIVE | 383/417 (91.85%) | 547/595 (91.93%) | 233 | PASS |
| 03_DATA-CUMULATIVE | 269/282 (95.39%) | 809/877 (92.25%) | 450 | PASS |
| 04_CMP-CUMULATIVE | 267/280 (95.36%) | 1061/1157 (91.70%) | 626 | PASS |
| 05_AUT-CUMULATIVE | 465/486 (95.68%) | 1511/1643 (91.97%) | 827 | PASS |
| 06_FED-CUMULATIVE | 68/70 (97.14%) | 1579/1713 (92.18%) | 851 | PASS |
| 07_RPT-CUMULATIVE | 87/89 (97.75%) | 1666/1802 (92.45%) | 919 | PASS |
| 08_WEB-CUMULATIVE | 96/98 (97.96%) | 1762/1900 (92.74%) | 1039 | PASS |
| 09_C311-CUMULATIVE | 36/39 (92.31%) | 1798/1939 (92.73%) | 1045 | PASS |
| 10_OPS-CUMULATIVE | 43/45 (95.56%) | 1841/1984 (92.79%) | 1051 | PASS |
| 11_FIN-CUMULATIVE | 28/31 (90.32%) | 1909/2057 (92.81%) | 1057 | PASS |

## 已完成修复

- FND：迁移到当前权威来源，补充真实附录、状态目录、数据库启动失败/恢复和回退场景；当前 170/178=95.51%。
- SYS：迁移当前来源并补充清洁交付、Delivery Notes 和已具备的启动/身份边界；当前 383/417=91.85%，仍有真实会话、动态权限、SMTP故障、存储与外部观察缺口。
- DATA/CMP/AUT：恢复精确来源引用；CMP新增3个定位点，AUT新增27个定位点。AUT同时修复模块权限检查、撤权后的历史可见性、RUN_AS_UNAVAILABLE和持久邮件PENDING队列，并通过Go回归测试。
- 06–11：重建累计DAG，恢复可证明的继承引用；补充RPT source-channel过滤的真实因果夹具和负向校准；修复C311 late adapter的节点内依赖锁定。
- 11 FIN：重新生成当前31个主条款和42个附录的来源绑定，修复继承manifest中已移动runtime artifact导致的构建错误。

## 通过率边界

配置验证通过只代表评测包可解析、来源和断言映射一致，不代表 ref-answer 已通过产品运行。新增的AUT诊断子集因全量运行范围外，不能作为正式分数；该诊断仍发现 sentinel 扫描硬失败，已保留原始证据。06、07、08、10、11的既有全量回执来自更早定义，重建后需要重新运行同版 ref 和 B，不能沿用旧回执作为当前通过率。

因此本次结果可以确认关联率已经明显提升，但还不能声明01–11的ref-answer全量通过率均超过95%。尤其SYS当前关联率91.85%，DATA/CMP/AUT及后续累计率仍低于95%；缺少真实夹具的条款继续标为partial或blocked，不伪造PASS。

完整机器结果见 [summary.json](summary.json)、[summary.md](summary.md)；每个节点的逐定位点账本和trace文件位于本目录。补充细则见 [EARLY-TRACE-20261006-001](../../evaluation-supplements/EARLY-TRACE-20261006-001.md)、[COV95-MIDDLE-20261006-001](../../evaluation-supplements/COV95-MIDDLE-20261006-001.md) 和 [TRACE95-LATE-001](../../evaluation-supplements/TRACE95-LATE-001.md)。
