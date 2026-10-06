# RPT-INTEGRATION-CONTRACT-009：集成导出实时授权与过滤

补充 `compressed-chains/07_RPT-CUMULATIVE/R/work-order.md` 第6.1–6.11条，对应 `LATE-LATE-RPT-INTEGRATION-*` 与同名 `late-rpt-integration-*` case。继承 DATA 的真实 issuer/JWKS/RS256 token 检查与 server-side registry 保持有效；不接受伪 bearer 或预录PASS。

## 注册与有效记录范围

平台管理员可以 `POST /api/v1/admin/integration-clients`，body：

```json
{"client_id":"provider-issued-client-id","granted_scopes":["crm.export"],"scope_account_id":"opaque-existing-account-id"}
```

成功201；重复client409；未知/无权限/inactive scope账户或非法scope422；匿名401、非平台管理员403。注册不签发token、不配置identity provider、不存client secret。真实provider必须独立为该client签发正确azp/aud/iss/scope的token。

管理员可 `POST /api/v1/admin/integration-clients/{id}/scope`，body `{scope_account_id}` 绑定新scope账户。角色、department/district与active每次export重新读取；丢失report authority下一次403。已有legacy registry没有新增scope字段时保持供应系统部署全局导出权限，避免改变继承契约；新增注册必须指定记录范围。新scope存放在现有事务状态 `rpt.integration.scope.<client>`。

## 导出及cursor

`GET /api/v1/export/accounts|audit-events` 保持稳定ascending id排序、原默认page_size和1–100边界、updated_since、items/next_page_token/generated_at、每client滚动一分钟60次和第61次429+Retry-After。

新增entity相关typed filters：accounts的账户id、actor type、email、姓名、login identifier、语言、分类、active/optout、created_at/updated_at；audit-events的event/entity/actor/source channel及occurred_at。支持原DATA typed `filter=field:op:value`（eq/ne/in/present，日期lt/le/gt/ge），也支持named equality filter。未知query参数、字段、operator、重复singleton参数、非法类型或日期均422 `INVALID_FILTER`。

首次snapshot先按client当前scope与filter筛选，再记录export audit，保证audit不进入当前成员集合。cursor绑定client/entity/page_size/全部query filters/当前角色和记录范围指纹；当前scope改变后旧cursor400 `INVALID_PAGE_TOKEN`，必须重新请求新snapshot，不能继续读取旧越权范围。服务端每个请求仍重新校验真实token与registry active/grants。

## 验证与限制

组件回归 `TestRPTIntegrationRegisteredLiveScopeFiltersContinuation` 通过真实公开注册、RSA签名/HTTP JWKS验证、正负scope canary、entity相关filter、未知filter422、改变scope后cursor拒绝、新请求使用新scope以及role撤销403。已有DATA snapshot与rate回归保留。组件测试不替代完整evaluation中的真实Keycloak provisioning、客户端签发token与现场60/61观察。
