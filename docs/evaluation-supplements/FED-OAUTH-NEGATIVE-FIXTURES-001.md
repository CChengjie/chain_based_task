# FED-OAUTH-NEGATIVE-FIXTURES-001：真实 provider 签发的 DATA 负向 token

状态：expired / wrong_audience / unknown_client / wrong_issuer / invalid_signature 均已接入当前 06 evaluator 的真实隔离 provider 自动绑定。运行期间不能修改冻结的 evaluator 或共享 provider。

来源：specification-first/episodes/C311-REF-DATA/R/work-order.md 12.2、12.5、12.6、12.12、12.13；provider 初始配置来自同 episode 的 runtime/identity/city311-realm.json。关联 06 DAG 的 COV90-COV90-DATA-OAUTH-EXPIRED、COV90-COV90-DATA-OAUTH-WRONG_AUDIENCE、COV90-COV90-DATA-OAUTH-UNKNOWN_CLIENT。预期 status/error 继续完全不变。

| case | 隔离 provider 实际产生的 token | 产品预期 |
|---|---|---|
| cov90-data-oauth-expired | 同 issuer/key/client/audience/scope，短 lifespan 正常签发，真实等到 exp 后使用；签发时 introspection active，过期后 inactive | 401 INVALID_TOKEN |
| cov90-data-oauth-wrong_audience | 同 issuer/key/records-office client/scope，临时将该 client audience mapper 设为 fixture-wrong-audience 后正常签发，随即恢复原 mapper | 401 INVALID_TOKEN |
| cov90-data-oauth-unknown_client | 同 issuer/key/audience/crm.export，真实新 client city311-fixture-unregistered，未添加候选产品 active register | 401 INVALID_CLIENT |

工具 external-customer-mock/evaluation/provision-keycloak-negative-fixtures.py 只能用于 evaluator 新建的隔离 City Keycloak。它不改产品、产品 register、workorder 或 case 期望。正常 client 的 mapper 和 lifespan 在 finally 恢复并核验；负向 client 只留在这次 provider 中，带明确 fixture ownership 属性。重复调用只更新其自身 client，遇到同名非 fixture client 则阻塞。运行期间不能与其他 token provision 请求并行，否则可能观察到暂时配置。候选 product 不持有 provider admin 凭据。

wrong_audience 与 unknown_client 使用 7200 秒 lifespan，避免较长完整评测把“错误 audience/未知 client”同时变成过期。expired 使用两秒 token，并实际等待，等待上限十二秒，不修改 token 字节或调整候选时钟。provider 相关 provenance 记录 issuer/audience/client/scope/exp/hash，token 以 0600 私有文件保存；不要提交 token。

环境文件分别为 EVAL_RECORDS_OFFICE_TOKEN_EXPIRED_FILE、EVAL_RECORDS_OFFICE_TOKEN_WRONG_AUDIENCE_FILE、EVAL_RECORDS_OFFICE_TOKEN_UNKNOWN_CLIENT_FILE。当前 runner 已明确记录实际变量与 token_variant，避免把变体缺失误写成有效 token 文件缺失。

当前完整 run 20261003153421-36397-700117924-candidate 中六个 cov90-data-oauth-* case 各两个断言共十二个 SKIPPED：缺失对应 variant token 文件，属于外部认证夹具未提供。有效 token 存在并不能使这些 variant 文件存在。missing_scope 已有真实 provider 获取工具；wrong_issuer 和 invalid_signature 仍需独立负向情景，不能随便复用别的 token 冒充。unknown_client 需要 token 仍然有效且 provider client 活跃，不能通过删除 provider client 使其 introspection 失效来代替产品 register 检查。

自检：独立 Keycloak26 导入原始 DATA realm；三个 variant 正常签发，正常 client 设置恢复。其真实 scope 均含 crm.export；wrong_audience 不含 city-311-crm，expired 的 provider active 由 true 变 false，unknown_client 的 audience 含 city-311-crm。只证明 fixture 可获取，未据此声明产品 case PASS。接入后刷新 package hashes、validate、定向执行 case，再完整评测。

## evaluator 自动绑定

bind_city_services.py 在创建独立 City fixture 时，将 provider 管理员凭据只保存到 0600 context.identity_admin，不注入候选服务的 environment。首次需要 expired/wrong_audience/unknown_client 时，runtime/provision_negative_tokens.py 在该次自有 provider 中正常签发三种变体，缓存 private 文件与来源。后续 expired 缓存按“确实已过期且 provider 证明过 inactive”使用，其他缓存按剩余有效期大于 30 秒使用；过期后重新获取。未知 client 留在这次 provider，带 ownership 标签，未加入产品 active register。负向签发完成并还原配置后强制重新获取 valid/missing_scope token。整个流程串行，异常进入阻塞，不替换评分结果。

runtime/provision_negative_tokens.py 是可审查外部工具的评测包副本，纳入 manifest artifact hashes。应用本补丁后必须执行 refresh_expectations.py 更新所有 fingerprints，再 validate-only。旧的 context 无 identity_admin 时明确阻塞，不能读取任意共享系统管理凭据补救。

## 2026-10-04 新增独立负向来源

- `cov90-data-oauth-wrong_issuer` / `COV90-COV90-DATA-OAUTH-WRONG_ISSUER`：隔离 provider 新建带 ownership 标识的另一 realm，用正常 Keycloak 密钥签发；audience、client、scope 均合法且 introspection active，只有 issuer 不同。遇到同名非 fixture realm 则拒绝改动。预期401 / INVALID_TOKEN不变。
- `cov90-data-oauth-invalid_signature` / `COV90-COV90-DATA-OAUTH-INVALID_SIGNATURE`：先取得 provider 鉴证有效的正常 token，只翻转 signature 的一个字节，header/payload保持逐字节一致，并要求 provider introspection inactive。预期401 / INVALID_TOKEN不变。

独立 Keycloak smoke 已验证上述两种以及 expired、wrong_audience、unknown_client、valid，共六种来源；所有 token 文件权限0600。临时源token随即移除，provenance只记录哈希与变换，不含token原文。fixture能取得不等于候选系统已经通过；真实case结果仍以新版evaluation证据为准。前文关于尚未自动提供的描述仅记录早期历史状态。
