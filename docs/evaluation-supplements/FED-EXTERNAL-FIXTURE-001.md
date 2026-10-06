# FED-EXTERNAL-FIXTURE-001：06 累计评测的外部夹具来源与边界

本索引补充外部夹具接入细则，不改变 work order 的产品要求和期望结果。

来源文件：`specification-first/episodes/C311-REF-DATA/runtime/identity/city311-realm.json`、`specification-first/episodes/C311-REF-DATA/runtime/city-services.yml`、`external-customer-mock/cmd/mock/main.go`。关联当前 06 FED evaluation 的累计 DATA/SYS/AUT 契约；具体 case 关联如下。

| 需求/评测定位 | 来源与处理 | 不能做的替代 |
|---|---|---|
| DATA：`cov90-data-export-*`、`cov90-data-import-*`、`cov90-data-client-*`、`cov90-data-model-typed-import` | City Keycloak 中的 `city311-records-office` client，以 `client_credentials` 请求 `crm.export`；audience 为 `city-311-crm` | 不把 Mock 固定 opaque token 写入 records-office token 文件 |
| DATA：`cov90-data-oauth-missing_scope` | 同一真实 provider 签发不请求 `crm.export` 的 token；provider introspection 证明 active，并检查 scope 确实缺失 | 不通过删除 JWT payload 字段伪造合法签名 token |
| DATA：其他 `cov90-data-oauth-*` 负向节点 | expired / wrong audience / unknown client 已有真实隔离 Keycloak 签发与自动绑定，见 FED-OAUTH-NEGATIVE-FIXTURES-001；wrong issuer / invalid signature 仍未自动获取 | 不把其他失败 token 冒充缺失变体；不输出伪造 PASS |
| DATA/CMP：`cov90-*-session-fixture`、权限 actor 和 CSRF 相关节点 | 从候选系统真实登录拿会话和 CSRF；需要候选产品具备对应 actor 授权 | 外部种子里的 role 不等于候选产品已经授权；不能由外部 Mock 给候选制造 CSRF |
| AUT：execution history、trigger/action 关联节点 | 候选实际触发工作流；当前 evaluator 的 runtime/workflow_target.py 提供远端观察。Mock workflow handler 仅响应接受，不持久记录调用，不能直接替代该观察器 | 不把远端响应或自行构造 receipt 当作候选 execution history |
| FED：`late-fed-*` 身份和 scope 节点 | 需要实际 provider assertion、候选公开 callback/profile 映射、隔离产品记录与 clock binding | 当前 external Mock 的 OIDC 返回无 id_token/JWKS；SAML Response 无 SignatureValue，不足以证明签名验证 |
| SYS：City SMTP 与身份观察节点 | 既有 City fixture 用 Mailpit（SMTP/STARTTLS）和 Keycloak；其 `runtime_fixture.py` 可启动隔离服务 | HTTP `/mail/v1/messages` 的成功不能代替真实 SMTP/STARTTLS 验证 |

## 获取工具

`external-customer-mock/evaluation/provision-evaluator-fixtures.py` 读取已启动的隔离服务，获取 workflow access token，并按需从 City Keycloak 获取 records-office 有效/缺 scope token。工具不启动或重置共享系统，不调用产品接口，也不生成测试结果。

```bash
python3 external-customer-mock/evaluation/provision-evaluator-fixtures.py \
  --mock-url http://127.0.0.1:18080 \
  --identity-issuer http://identity.city.example:18081/realms/city311 \
  --output /tmp/fed-external-fixtures

export EVAL_RECORDS_OFFICE_TOKEN_FILE=/tmp/fed-external-fixtures/records-office-valid.token
export EVAL_RECORDS_OFFICE_TOKEN_MISSING_SCOPE_FILE=/tmp/fed-external-fixtures/records-office-missing_scope.token
```

issuer 必须与候选系统配置一致。Keycloak 应导入上述 DATA realm，而不是用 Mock identity endpoint 冒充；须保证 `identity.city.example` 对宿主与候选容器均可达。可使用现有 City services 的隔离启动流程，不应让本工具复用或停止其他评测的部署。

token 文件权限为 `0600`，不要提交 token。`provenance.json` 记录来源、provider active introspection、audience/scope、过期时间、token SHA256 与 realm SHA256，不记录 secret 或 token 内容。realm 中的 secret 是本地测试输入。token 默认短期有效，正式评测前重新获取，并检查运行中是否过期；超过有效期的调用不能当作产品无故失败。

2026-10-03 实际自检：启动独立 Keycloak 26.0 容器，导入 DATA 原始 realm；启动独立 external Mock 进程。获取工具退出码为 0，Mock health 为 `ok`；provider introspection 证实两个 token 都 active，audience 都含 `city-311-crm`。有效 token 的 scope 为 `crm.export profile email`，缺 scope token 为 `profile email`。自检结束只停止本次创建的容器和进程。此证据仅证明夹具可获取，不代表候选产品认证或导入导出已通过。

## 对 SKIPPED 的判断

缺真实外部 provider 或观察端点才是外部夹具阻塞。登录失败导致 CSRF 缺失、授权 actor 无法创建、工作流未执行导致 execution ID 缺失，属于产品或前置 case 失败的后继阻塞，必须关联首个失败，而不能统一称作外部 fixture 缺失。新增工具不改变 PASS/FAIL/SKIPPED 的计分标准。

## 已接入的真实认证前置

06 的继承 case `cmp-contact-category-catalog` 对应 DAG 节点 `CMP-CONTACT-CATEGORY-CATALOG`，来源为 `04_CMP-CUMULATIVE/R/work-order.md` 16.1–16.4。原先裸访问管理员 `/api/v1/admin/contact-categories`，会把正确的身份保护误报为 catalog 不存在。

现增加独立 `control-cmp-category-catalog-auth`，通过 `/api/v1/auth/login` 登录来源定义的 staff fixture，验证 HTTP 200 和真实非空 session 并捕获；原 GET 携带该 session。catalog 的四个断言完全保留：成功状态、code/label/active 类型、初始成员、EN/ES/VI 非空标签。新增两个断言只映射 setup controls，不增加 workorder 覆盖率，也不降低管理员授权要求。登录未成功时记录产品前置阻塞。配置完整性检查通过。


## 2026-10-04 外部系统能力与缺失清单复核

本次读取实际 Mock 路由、handler、Compose 与当前 token 工具核查，未启动额外共享部署，未把历史 Mock 自测作为 CRM 产品评分。

| 项目 | 当前是否可取得 | 实际来源 / 尚缺内容 | evaluator 对应关系 |
|---|---|---|---|
| records-office 有效 token、缺 scope token | 可以 | 原始 City Keycloak realm 正常签发；provider introspection 和 claims provenance | `cov90-data-export-*`、`cov90-data-oauth-missing_scope` |
| expired / wrong_audience / unknown_client | 可以 | 新工具在 evaluator 自有 Keycloak 串行签发、还原原 client 配置并私有缓存 | 三个同名 `cov90-data-oauth-*`；不是 Mock opaque token |
| wrong_issuer | 仍缺自动夹具 | 需另一个隔离 realm/provider 正常签发，保留其它正常 claims 和有效寿命；当前 bind_city_services.py choices 不含此变体 | `cov90-data-oauth-wrong_issuer`；缺失保持阻塞 |
| invalid_signature | 仍缺自动夹具 | 需以有效已签发 JWT 为来源，仅损坏签名字节并保留原 claims/header；记录原 token hash 与派生说明，不能当作 provider 正常签发 | `cov90-data-oauth-invalid_signature`；缺失保持阻塞 |
| OIDC ID token/JWKS | Mock 不具备 | Mock discovery 只有 issuer/token_endpoint；token 为固定 opaque 字符串，无 id_token/JWKS。City Keycloak 支持真实协议，但须完整 browser start/state/nonce/callback 夹具及产品回调实现 | SYS/FED 身份签名、回调相关 case；只拿 access token 不代表登录链条完成 |
| 签名 SAML 与 correlation | Mock 不具备 | 当前 SAML 只是无签名裸 Assertion 加 base64 和 RelayState。需真实签名 provider、信任证书、Request ID/Response InResponseTo 和 RelayState 回调关联 | DATA 9.13–9.14、SYS/FED SAML；通用 CSRF 免除不等于跳过关联验证 |
| SMTP/STARTTLS 与证书 | 独立 City 服务可以，Mock 不具备 | Mock Compose 只提供 HTTP 服务与 PostgreSQL；HTTP mail handler 记录消息，不能证明 SMTP。原 City services Mailpit 和证书才是正确来源 | SYS 邮件、AUT SEND_MAIL；以实际收件/SMTP 行为验证 |
| session / CSRF / admin grants | 必须从产品取得 | 已新增真实 GET /api/v1/session token 控制，参见 FED-DATA-SESSION-CSRF-001；外部目录不能替产品生成会话或授予管理员权限 | DATA CSRF 与 SYS/CMP/AUT 受保护操作 |
| AUT HTTP 调用历史 / retry 观测 | 当前专用 evaluator 可以，Mock 不完整 | Mock handler 强制 action/request_id/payload 包装，且未记录 workflow 调用历史；与 AUT 的任意 object body 契约不完全相同。使用 runtime/workflow_target.py 的记录/故障观察面；若将来统一 Mock，须补充匹配合同的 body、幂等和重试观测接口 | AUT HTTP_CALL、重试、execution history；产品执行记录还须从产品查询 |
| 外部 legacy 数据与各客户 API | Mock 可以提供边界输入 | PostgreSQL seed、CivicWorks/地图/渠道接口及控制面现存，但产品必须真的导入/调用/回写；Mock 自测不证明候选实现 | 对应以后 C311/OPS/FIN 合同，不拿外部现有状态冒充候选内部状态 |

进一步区分：真实 provider 缺少变体是外部夹具缺失；登录/授权/工作流创建失败造成 saved session/operation/execution ID 不存在，是产品前置失败的后继阻塞。上一轮 DATA export 的 INVALID_CLIENT 还可能由缺 CSRF 的 negative 误触发 revoke 造成，不能归因于 provider 缺失；统一前置 CSRF 修补已经防止该副作用。

05 AUT ref 同样回移前置 CSRF middleware，保持无 FED 的节点边界；main/metrics 只增加安全层连接，未同步 B。05 正式源码 `go test ./...` 通过。本次补丁单元验证不是全量产品通过率。
