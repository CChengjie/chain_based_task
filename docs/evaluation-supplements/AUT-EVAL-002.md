# AUT-EVAL-002：执行引擎、OAuth 和边界测试观察规则

补充来源：`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md`。
DAG 索引：该包 `R/contract-dag.yaml` 中的 `05_AUT-CUMULATIVE#<定位点>`；每条断言的源文件哈希、定位点、DAG obligation、case ID、Contract 类别和实际期望均记录在 `tools/coverage90/aut/bindings.json`。
本索引只规定如何构造和观察测试，不增改 City 的业务需求。

| 唯一细则编号 | 来源条款 | 对应 case / DAG 定位 | 类型与边界 |
|---|---|---|---|
| AUT-EVAL-002-01 | 5.13、5.15、8.17 | `cov90-aut-model-and-versioning`、`condition-*`、`reject-non-string-expression-*`；同号 DAG obligation | 规范解释：分别测试最小/最大合法字符串、Unicode 字符、相等阈值、大小写敏感包含、null 与 false/0 的区分，以及表达式位置的 number/Boolean/object/array/null。不要求未知额外响应字段全部消失。 |
| AUT-EVAL-002-02 | 6.1、6.8–6.10、6.14 | `cov90-aut-reject-*`、`validation-error-code-catalog` | 观察方式：写前/写后比较列表计数，检查 HTTP 状态、JSON Pointer、明确规定的错误码。计数相等只是拒绝原子性的一部分，不宣称整个数据库相等。 |
| AUT-EVAL-002-03 | 4.5–4.16、9.2 | `cov90-aut-event-*`、`enabled-gate`、`failed-record-transaction`、`unresolvable-module` | 观察方式：实际提交创建/更新/删除记录，再查 execution 和外部收到的快照；失败事务后检查旧记录及 execution，再通过成功写证明同一 trigger 有效。各 case 结束后关闭 workflow，防止共享模块触发相互污染。 |
| AUT-EVAL-002-04 | 7.5、7.6、7.9、10.10、10.17、11.6 | `cov90-aut-inflight-*` | 观察方式：受控目标把请求保持 20 秒，先独立观察已发出请求，再改变定义、停用或重启。20 秒是测试控制参数，不是产品必须支持的响应时限；允许产品自己的连接超时，仍检查选中版本和没有新定义的效果。普通结束与中断分别判定。 |
| AUT-EVAL-002-05 | 11.8–11.14、12.6–12.21 | `cov90-aut-http-*` | 规范解释与观察方式：目标侧记录每个 POST 的时间、状态、request_id、payload 和授权存在性；验证 retry 次数、相同 key、只有一次逻辑 effect。1 秒/5 秒的下限用 0.85/4.85 秒抵消取样误差；观察上限不新增业务 SLA。INVALID_TOKEN 后的额外请求不占两次 retry。 |
| AUT-EVAL-002-06 | 12.1–12.4、12.13、12.19、12.22(b) | `cov90-aut-http-*`、`oauth-reuse`、`oauth-expiry`、`oauth-revoked` | 观察方式：受控 token endpoint 验证真实 Basic 或表单凭据、grant、scope，验证已发行 bearer 的墙钟有效期；错误凭据失败。只保存凭据匹配 Boolean、token fingerprint，不输出原始 secret/token。`expires_in=1` 是夹具分区，不改变产品协议。撤销测试不等于已经验证替换凭据的 12.22(a)。 |
| AUT-EVAL-002-07 | 3.6、12.5、12.16(b) | `cov90-aut-http-redirect` | 未显式列出的攻击边界：目标返回 302 指向同主机不同端口的第二 origin；第二 listener 记录是否出现 Authorization。origin 包含端口，不能把“同一主机”当作“同一 origin”。这是既有不泄漏 token 要求的边界，并非新业务规则。 |
| AUT-EVAL-002-08 | 14.19–14.23 | `cov90-aut-paging-token-relations`、`listing-tail-and-ties`、`parameter-error-shapes` | 观察方式：从真实分页结果拿 opaque token，读下一页比较不同 ID，再改变 page_size 验证 token 绑定；分开验证 malformed 参数和合法空结果。只走过两页不表示全部分页路径已经覆盖。 |
| AUT-EVAL-002-09 | 5.11、5.21、7.17、14.18 | `cov90-aut-second-*`、`designer-*`、`run-as-recheck`、`denied-write-no-change` | 观察方式：独立登录另一个账户，通过已认证管理员创建/授予角色；撤销后用既有 session 验证权限重算。需要恢复第一管理员角色的路径；失败的 fixture 创建或登录必须标为前置阻塞，后继响应不能拿空 ID 冒充需求失败。 |
| AUT-EVAL-002-10 | 13.1、13.3–13.7、13.9 | `cov90-aut-clock-*`、`execution-clock-source`、`future-under-benchmark` | 观察方式：运行提供 2026-09-23 的业务时钟起点；历史 start/end 以及更新后的时间应在该时钟上，2026-09-24 的 schedule 在业务时钟上尚未到期。日期前缀与时间增长只是局部断言，不证明所有时间来自单一源。正常 restart 的 BENCHMARK_NOW 必须推进，只有 rollback case 故意使用过去值。 |
| AUT-EVAL-002-11 | 6.16、8.2(b)、8.5(b) | `cov90-aut-required-target-fixture`、`create-null-runtime`、`effect-*` | 观察方式：专用 required target 模块与 source 模块分开；校验缺字段的创建拒绝，以及动态 null 的运行失败不创建记录。SET_FIELD/ASSIGN 通过实际提交 source 和后续读记录验证副作用。 |
| AUT-EVAL-002-12 | 6.17–6.19 | `cov90-aut-cycle-activation`、`cycle-enablement` | 规范解释：构造 current definition 已无环、active_version 仍可能有环的两个模块/两个 workflow，区分存储校验与 live graph 校验；校验被拒绝 action 的完整 representation Pointer。关闭/移除其他会构成路径的 fixture trigger，避免偶然路径导致误判。 |
| AUT-EVAL-002-13 | 9.11 | `cov90-aut-expression-failure-sanitization` | 局部观察：验证拒绝读取运行配置的表达式时，公开诊断包含可用错误码/Pointer而没有 stack、secret、绝对路径；此 case 是 validation 边界，不替代 runtime expression failure 的全部断言。 |

尚未补成完整可执行断言的规则应继续列入缺口：缺失的 `annexes/expression-language.md` 使 9.8/9.10 的时间和大小上限无法确认；缺失 Compose permission annex 的条件语义使逐角色/逐记录 scope 无法凭空设定；邮件 durable PENDING/幂等 key、完整凭据替换和 security-wall clock 仍需对应观察接口。不能把这些统一改成通过，也不能把此文档中的测试观察参数升级为新的业务要求。

主 workorder 的执行环境说明与产品要求分开报告；若要求缺失的 City runtime 原样运行，应显式报缺少夹具。受控 workflow target 是测试观察适配，不宣称等同于未提供的完整 City identity/mail 服务。
