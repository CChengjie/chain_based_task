# CMP v2：已完成的诊断子集，后续由 v3 适配修复替代

本次选中 19 个 case（含显式依赖），两个候选均结束并清理成功。仅为诊断证据，不是完整 release 验证。

| 候选 | exit | PASS | FAIL | SKIPPED | ERROR | NOT_EVALUATED | 清理 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ref | 20 | 40 | 21 | 1 | 2 | 1309 | 0 |
| B | 20 | 29 | 32 | 1 | 2 | 1309 | 0 |

替代监听、恢复监听、数据库503故障场景及恢复场景在两个候选中均通过。SMTP桥接因未绑定 City fixture 而跳过；不能算通过。shutdown 两个 ERROR 来自旧 adapter 把正常 Compose 进度文本当成 transport error，已在 authoring 修复。额外静态/runtime 源适配缺失也在 v3 修复。

旧 v2 结果保留，不用于最终定义校准。选中场景的逐项结果、指纹与原始证据路径见 [JSON](CMP-runtime-verification-v2.json)。完整 runtime 通过率未认证。
