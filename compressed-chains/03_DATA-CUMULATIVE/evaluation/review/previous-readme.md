# DATA cumulative evaluator

唯一入口仍为 `run.sh`。先运行 `./run.sh --validate-only`，再以 `./run.sh --candidate ../ref-answer/customer-system` 或 `../B/customer-system` 运行。`baseline.json`是期望注册表，不是保存的执行结果；`refresh-bindings.py`仅更新声明与文件指纹，不生成通过证据。

定向诊断可设置 `EVAL_CASE_PREFIX=data-expanded-`。报告会明确 `complete_inventory=false`，总分为空，不能作为release或全量验证证据。完整运行不设置此变量。执行资源以run ID隔离并清理。

新增signed-sink adapter真实计算HMAC并覆盖原始字节。需要有效身份服务token的case要求 `EVAL_RECORDS_OFFICE_TOKEN_FILE`；缺少时逐断言BLOCKED。当前隔离环境的身份服务故障adapter尚不支持完整正向身份链，细节见 `docs/evaluation-supplements/DATA-EVAL-001.md`。

维护文件：`source-migration.json`、`annex-inventory.json`、`added-assertion-map.json`；全量清单为 `docs/DATA-evaluator-case-inventory.json`。DAG已绑定当前FND/SYS/DATA来源并补齐主文件定位点，语义完整覆盖与实际通过率仍须分开。

签名adapter回归：`ruby test-sink-signature.rb`。三个测试、24个断言验证原始字节绑定、时钟分区及负向签名。

文档格式观测器的回归入口是 `ruby test-docs-observation.rb`。合法非OpenAPI格式会阻塞这组parser专用断言，不作为产品失败；需要添加相应格式的语义观察器。保存的全量报告仍会输出旧格式 `requirement_coverage`（注册合同库存489/489）；它不代表877个workorder定位点完整覆盖，请以 `coverage-plan.json` 与共享trace的独立分母为准。

## CASE90 current report

The current direct workorder-to-case ledger and configuration gate are in
`docs/evaluation-results/coverage90/summary.md` and `summary.json`.
These supersede earlier case-association totals, but do not replace historical
runtime evidence or certify full semantic coverage. Current candidate verification
is recorded separately in that directory with definition fingerprints.

The integrated case fragments are maintained in `tools/coverage90/`; rebuild and
validate them using the CASE90 steps in `docs/workorder-evaluator-pipeline.md`.
Supplemental source/DAG/case indexes are in `docs/evaluation-supplements/`
(`FND-SYS-EVAL-002`, `DATA-CMP-EVAL-002`, `AUT-EVAL-002`, `COV90-RUNTIME-001`).
The single product evaluation entry point remains this directory's `run.sh`.
