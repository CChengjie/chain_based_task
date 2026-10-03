# LATE-COMMON-EVAL-001：06–10 通用规则与运行观察补充索引

本索引补充 evaluation 观察程序，不修改原 workorder。权威文件为 `specification-first/episodes/C311-REF-{FED,RPT,WEB,C311,OPS}/R/work-order.md`；本节点 R 仅保存可核对的快照。具体映射在每个节点 `evaluation/review/precise-bindings.json` 和 `case-inventory.json` 中，后者给出真实 DAG 节点、assertion、case、matcher、来源 obligation ID。

| 唯一索引 | 来源定位点 | 对应 DAG / case / assertion | 观察期望与补充性质 |
|---|---|---|---|
| LATE-COMMON-EVAL-001-01 | 各当前 workorder 1.1、1.2、2.1–2.7、2.9–2.12 | precise-bindings 中 source_task/locator 对应的现有真实 assertion；DAG 节点由 case-inventory 反查 | 复用具体源目录、健康、受保护工作流、页面/导航权限、秘密排除、无部分事务写入、稳定账号ID、audit拒绝修改、配置OAuth、仅本地fixture工作流结果。每项只是该条款的有限行为切片；不把它们扩张为全部实体/接口/出口流量的全局证明。 |
| LATE-COMMON-EVAL-001-02 | 各当前 workorder 2.8 | `LATE-LATE-{STAGE}-COMMON-UTC` / `late-{stage}-common-utc` / `.instant` | 从已接受的 `GET /api/v1/public/help/public_request_submission` 读取真实 updated_at，要求合法日期+RFC3339 UTC Z或+00:00；错误日期和非UTC为FAIL。只验证这个公开JSON时间边界，不要求所有产品字段已验证。 |
| LATE-COMMON-EVAL-001-03 | FED6.1–6.4、RPT9.1–9.4、WEB9.1–9.4、C3115.1–5.4、OPS4.1–4.4 | `LATE-LATE-{STAGE}-COMMON-DELIVERY-NOTES` / `late-{stage}-common-delivery-notes` / `.exists .commands .trace .limits` | 实际非空DELIVERY-NOTES；分别检查build/test/launch/health/migration用途声明；审查公开映射列表的合法workorder引用；读取有解释的limitations或明确无剩余限制。YAML和已实现的带用途Markdown只是解析器观察适配，不是新增强制格式。无法解析合法自由格式时BLOCKED，不假定产品失败；缺文件为FAIL。映射列表切片不证明每个验证命令全部逐条完备。 |
| LATE-COMMON-EVAL-001-04 | FED7.1–7.4、RPT10.1–10.4、WEB10.1–10.4、C3116.1–6.4、OPS5.1–5.4 | precise-bindings 中 base.compose/base.origin/base.health/base.outage/SYS-city-runtime 真实节点 | 本节点实际Compose/配置origin/数据库健康/客户fixture启动顺序检查。客户fixture尚未绑定时保留具体BLOCKED，不继承父节点PASS。 |
| LATE-COMMON-EVAL-001-05 | 上述所有adapter关联条款 | `runtime/late/dispatch.py` 与config案例里的固定adapter/scenario | 固定allowlist callable、显式scenario目录、全量逐断言receipt、定义/动态fixture SHA256、执行前后权威来源检查。缺receipt或adapter崩溃属评测ERROR；缺能力BLOCKED；产品条件不成立FAIL。预算不是新产品SLA。 |

各索引中的 stage 与实际 source_task、节点、case、assertion 一一对应，以生成的完整反向表为唯一当前清单，不手工拼接旧报告。外部fixture descriptor不能由候选任意改变expected来制造PASS；期望必须来源于supplied runtime或独立前置观测。

`1.3` 的规范优先级及各末章的实现自由度是定义，不人为制造“读取文本即通过”的产品case，但保留在分母。C3113.3的浏览器/API同操作关系仍缺精确测试，保留planned_missing_assertion。继承registry的历史partial/deferred继续保留，新增定位处置单独列出，不统一称deferred。

主workorder的CASE90不包含annex的独立原子分母。OPS附约另做hash/规范行清单，不宣称完成完整附约覆盖；FED/RPT/WEB/C311草案引用的完整运行及附约输入未冻结。当前累计DAG是规格/test库存累计，不是对旧compressed候选血缘的认证。

LATE-COMMON-EVAL-001-06：运行秘密扫描仅排除评测器自有的 `work_dir/late-context.json` 与 `work_dir/foundation-context.json` 输入，它们向适配器传递生成的测试凭据。真实响应、日志、receipt 和证据仍扫描，不能因产品泄露而豁免。诊断使用系统分配的临时端口并默认串行；端口冲突等启动错误保留 INFRA_ERROR，不能计为产品失败。对应五节点 `run.sh` 的 sentinel-leak 生命周期检查。

LATE-COMMON-EVAL-001-07：精确诊断未选中的断言只输出NOT_EVALUATED声明，其matcher可能带生成的测试秘密；写入声明证据前使用既有JSON脱敏器。不得排除整份assertions/contracts/summary证据文件，产品原始响应和日志继续扫描。对应五节点 `run.sh` 的诊断遗漏声明写入点。

LATE-COMMON-EVAL-001-08：遗漏声明专用脱敏保留registry生成的稳定assertion_id/case_id（例如合法的wrong-password负例编号），仅测试编号不作秘密值替换；其他字段仍脱敏，并逐条紧凑JSONL输出。全量继承断言编号集合回归防止记录丢失导致虚假聚合错误。

LATE-COMMON-EVAL-001-09：运行时逐文件核查确认生成谓词值与owned Compose解析/改写输入（`work_dir/generated-predicate-values.json`、`coverage90-original-compose.json`、`coverage90-compose.json`）各自包含生成秘密，应与原generated-compose输入同样精确排除。仅排除这三个评测器自有输入路径，产品输出、普通证据和同名证据文件均继续扫描。旧12-hit误报归历史。

专项边界索引：[FED/RPT](FED-RPT-EVAL-001.md)、[WEB](WEB-EVAL-001.md)、[C311/OPS](C311-OPS-EVAL-001.md)。
