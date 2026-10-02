# COV90-RUNTIME-001：累计链测试的执行与观察补充索引

唯一索引：`COV90-RUNTIME-001`。适用于 `compressed-chains/03_DATA-CUMULATIVE`、`04_CMP-CUMULATIVE`、`05_AUT-CUMULATIVE` 的本轮 CASE90 evaluator。

本文件补充**评测如何真实执行和采集证据**，不新增产品业务要求，不改变 workorder 规定的值、错误、权限或事务语义。case 定义覆盖、实际执行、运行通过及完整断言闭包分别报告。执行修复与诊断模式的进一步索引见 [COV90-RUNTIME-002](COV90-RUNTIME-002.md)。已有边界细则继续见 [DATA-CMP-EVAL-002](DATA-CMP-EVAL-002.md)、[FND-SYS-EVAL-002](FND-SYS-EVAL-002.md)、[AUT-EVAL-002](AUT-EVAL-002.md)。

来源 locator 中 DATA、CMP、AUT、SYS 分别表示 `03_DATA-CUMULATIVE`、`04_CMP-CUMULATIVE`、`05_AUT-CUMULATIVE`、`02_SYS-CUMULATIVE`。精确来源文件及哈希以各包 `evaluation/contract-evaluators.json` / DAG source inventory 为准；对应的规范正文来自 specification-first 相应节点。下表 Contract ID 和 case ID 已按本轮集成包核对，不把历史包的同名结果复制为新证据。

| 补充索引 | source_task / workorder locator | 对应 DAG Contract / case | 观察机制及期望 |
| --- | --- | --- | --- |
| COV90-RUNTIME-001-R01 | SYS 11.1、11.2、11.6、21.11；SYS 21.2、21.8；DATA 18.2、18.3；CMP 21.2、21.3；AUT 17.2、17.3 | `COV90-COV90-SYS-BRIDGE-OIDC-CITY-FLOW` / `cov90-sys-bridge-oidc-city-flow`；`COV90-COV90-SYS-BRIDGE-OPS-CITY-RUNTIME` / `cov90-sys-bridge-ops-city-runtime` | `python_case` 仅桥接固定 SYS case ID，调用其真实测试体，复用隔离候选和 Compose context。City SMTP/IdP、观察接口未绑定时返回 `BLOCKED_BY_FIXTURE`；不能将“测试体未运行”表示为 PASS。bridge wrapper 的 status 也不能认证原条款全部条件闭包。 |
| COV90-RUNTIME-001-R02 | CMP 18.9 | `COV90-COV90-CMP-DEFINITION-ACTUAL-ROUNDTRIP` / `cov90-cmp-definition-actual-roundtrip` | `body_from_saved` 直接读此前捕获的 JSON object，序列化为实际 import body。export→新 namespace import→export 的真实文档关系判定；不是人工构造一个相似文档替代原 export。缺 capture 阻塞后继；不把 JSON 拼成未经转义的字符串。 |
| COV90-RUNTIME-001-R03 | DATA 15.1–15.7 | `COV90-COV90-DATA-CLI-EXPORT` / `cov90-data-cli-export`；`COV90-COV90-DATA-CLI-IMPORT-INVALID` / `cov90-data-cli-import-invalid` | `candidate_cli` 仅允许固定 export/import 子命令及受校验 argv。测试输入文件限于 `/tmp/cov90-*.json`；用容器内真实产品命令观察 stdout/stderr、exit、listener。缺命令、错误执行或产品不满足契约保留真实结果，不用 HTTP 结果替代 CLI。 |
| COV90-RUNTIME-001-R04 | DATA 12.2、12.6、12.13 | `COV90-COV90-DATA-OAUTH-EXPIRED` / `cov90-data-oauth-expired`；其他变体对应同组 case | `token_variant` 是固定枚举：expired、wrong_audience、missing_scope、wrong_issuer、invalid_signature、unknown_client。合法基础 token 读 `EVAL_RECORDS_OFFICE_TOKEN_FILE`；变体读 `EVAL_RECORDS_OFFICE_TOKEN_<VARIANT_UPPER>_FILE`。缺文件明确 BLOCKED，不用空 token 冒充具有错误 issuer/expiry 的 token。 |
| COV90-RUNTIME-001-R05 | CMP 13.6 | `COV90-COV90-CMP-ATTACHMENT-SIZE-OVER` / `cov90-cmp-attachment-size-over` | 动态 base64 payload 长度取实际 `ATTACHMENT_MAX_BYTES + 1`；`fixture.base64_over_attachment_limit` 由受限 helper 生成。对齐运行配置而不是硬编码某次部署限制。生成失败是 fixture 问题，不能表示“产品正确拒绝超限”。 |
| COV90-RUNTIME-001-R06 | DATA 9.6–9.9、13.11 | `COV90-COV90-DATA-CLIENT-RATE-WINDOW` / `cov90-data-client-rate-window` | 有真实 bearer fixture 时先等待 61 秒建立新 rate window；之后 61 次请求应在同一窗口完成，第 61 次检查 429/RATE_LIMITED 和 Retry-After 整数秒，health 不受限。serial evaluator 已消费 60 秒观察预算时剩余请求 BLOCKED_BY_OBSERVATION_BUDGET；此预算是避免跨窗口的观察约束，不是产品 SLA。 |
| COV90-RUNTIME-001-R07 | DATA 16.4、16.6；CMP 18.11 | `COV90-COV90-DATA-DOCS-CURRENT-SURFACE` / `cov90-data-docs-current-surface`；`COV90-COV90-CMP-COMPOSE-DOCS` / `cov90-cmp-compose-docs` | 当前 JSON 文档 parser 使用 OpenAPI observation profile。产品返回另一种合法公开描述格式时，需要适配或记 `blocked_by_observation`，不强制所有实现采用 OpenAPI。密钥检查针对已知 runtime credential 实值，不能把文档里的 `password` 请求字段名当泄密。 |
| COV90-RUNTIME-001-R08 | DATA 6.8、6.9；CMP 7.4 等跨请求业务 ID 要求 | `COV90-COV90-DATA-LIST-0-REPEAT` / `cov90-data-list-0-repeat`；具体 CMP case 看其直接 refs | `predicate_adapter.py` 将捕获值作为 JSON 类型化绑定传给 jq，而不是将 ID 文本替换成可执行 jq 程序。arrays/objects 通过 relational matcher 比较；null/缺失必要 capture 不产生 PASS。引号、反斜线、特殊字符不会改变判定程序。 |
| COV90-RUNTIME-001-R09 | AUT 13.1、13.4、13.6(a)、13.6(b)、13.9(a)；10.6、11.5(a) | `COV90-COV90-AUT-CLOCK-OBSERVATION` / `cov90-aut-clock-observation`；`COV90-COV90-AUT-LIVE-CREATE-RECORD-RESTART` / `cov90-aut-live-create-record-restart`；`COV90-COV90-AUT-CLOCK-ROLLBACK-STARTUP` / `cov90-aut-clock-rollback-startup` | 正常 restart/recreate 前，仅更新 runner 自己的 Compose 工作副本，将业务时钟按主机 monotonic elapsed 向前推进，避免原固定 `BENCHMARK_NOW` 变成意外 rollback。候选源码和专门 rollback startup_variant 不改；回退变体必须保留原有输入，验证 listener 前失败。helper 的少量前移裕量是观察安排，不改变 product 时钟契约。 |
| COV90-RUNTIME-001-R10 | DATA 8.3[compose]、8.3[automation]；CMP 18.1；AUT 14.1 | 原 `DATA-PROV-8-3`；后续 `COV90-COV90-CMP-COMPOSE-SERVED` / `cov90-cmp-compose-served`；`AUT-ADMIN-API-AND-TESTS` / `aut-admin-workflow-lifecycle` | CMP 已服务 compose、AUT 已服务 automation，撤销早期对应 root=404 的旧新增场景，记录于 `coverage90-supersession.json`。保留原 source locator 分母，不能将它从 inventory 删除或将后续 root 成功伪称早期 404 测试通过。其他未上线 root 的 404 仍按现行规范验证。 |
| COV90-RUNTIME-001-R11 | DATA/CMP/AUT 全量当前及继承 source inventory；示例 DATA 6.9 | `source_obligations` / 各具体 assertion；示例 `COV90-COV90-DATA-LIST-0-REPEAT` / `cov90-data-list-0-repeat` | `report.py --threshold 90` 只计算具体 executable assertion **直接引用**的唯一 locator。父 DAG 推算关联不计；完整闭包未认证与 runtime PASS 分开。严格 >90 门禁同时检查本节点、累计比例及 native 配置校验。report 规则本身不新增一条产品 case，也不补写不存在的执行结果。 |


| COV90-RUNTIME-001-R12 | FND 4.6、5.1–5.12、14.4–14.6；SYS 21.5、21.10；DATA 18.8、18.9 | `FND-DATABASE-UNAVAILABLE-HEALTH`, `FND-DATABASE-RECOVERY-READINESS`, `FND-HEALTH-RESPONSE` / `base-database-down` / `base-database-up` / `base-initial-health`，以及 `ops-shutdown-final` | 数据库停机场景后立即运行既有恢复场景；复用 case 和原生 case 一起排序，所有最终停机 case 放在最后。此顺序不改变业务断言，防止评测器自身状态污染健康/持久化测试。旧顺序的中断运行单独保存为 superseded，不能归为产品结论。 |
| COV90-RUNTIME-001-R13 | FND 3.8、4.1–4.3 | `FND-LISTEN-ADDRESS` / `base-alternate-listen` / `base.alternate-listener` / `base.alternate-response` | 启动变体保留本次 owned Compose 的网络标识；启动命令失败不能沿用旧容器的 running/zero 状态。HTTP listener 用真实响应观察，readiness 另判，不能以容器 running 冒充已监听。 |


| COV90-RUNTIME-001-R14 | FND 3.4、3.6–3.11、13.2–13.8；SYS 20.2、20.3、20.4、20.7、20.9；DATA 17.2、17.3、17.4、17.6、17.7、17.9；CMP 19.3、19.7 | `COV90-BASE-COMPOSE-BINDING` / `base-compose-binding`；`COV90-PROD-DELIVERY-NOTES` / `prod-delivery-notes` | 三节点均显式读取真实 runtime services、容器 image/state、交付说明解析结果；静态配置判定用内部原始快照，持久证据继续脱敏。运行清单仅排除带当前 run 所有权标签的评测器 fixture，不排除候选额外服务；同名服务冲突不得被静默覆盖。初始 deployment 和 startup variant 均使用 prepared 自有副本，原始 artifact 仍用于静态要求判定。 |

## 可复用的结果解释

- `direct_case_rate > 90%`：足够多的已登记要求有直接对应测试定义。仍允许某项只有部分条件或某些夹具尚不可用。
- 父 DAG 有测试链接：只说明上层合同有评测，必须检查该条自身 assertion，不能用于本轮直接 case 分子。
- 完整断言闭包达到 95%：另一个历史验收目标，需全量必需条件、关系和边界审核；本轮 90% 定义门禁不会代替它。
- `PASS`：本次具体已执行断言满足契约。`FAIL`、`BLOCKED`、`not_run` 原样记录；case 开头失败后，不能宣称所有后续条款都已经测试。

`report.py --skip-native-validation` 只供快速查看静态比例，报告中的 native validation 是 `not_run`；不得以它作为最终可执行配置验收。最新比例取生成报告，不将本文件的机制说明当运行证据。默认门禁只约束本节点和累计全部来源，`per_source` 的某个继承来源仍可能低于 90%；必须逐来源披露，不宣称每个继承来源都已超过阈值。

## 维护位置

统一流程：[workorder-evaluator-pipeline.md](../workorder-evaluator-pipeline.md)。固定实现：[tools/coverage90](../../tools/coverage90)。集成后的真实定义位于三个节点各自 `evaluation/cases.json`、`contract-evaluators.json`、`R/contract-dag.yaml`；工具指纹随集成刷新。来源或测试体改变后重新检查、生成对应索引和运行证据，旧报告保留历史身份。
