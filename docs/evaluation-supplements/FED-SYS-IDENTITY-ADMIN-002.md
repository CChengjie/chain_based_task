# FED-SYS-IDENTITY-ADMIN-002：身份配置、集成凭据及 account-link 边界

补充 work order 文件：`06_FED-CUMULATIVE/evaluation/runtime/foundation/R/work-order.md`，SYS 11.25–11.32、12.1–12.13、13.17–13.21；DAG case 节点 `cov90-sys-bridge-identity-configuration-concurrency`、`cov90-sys-bridge-identity-integrations-positive`、`cov90-sys-bridge-identity-all-operation-denials`、`cov90-sys-bridge-account-link-unknown`。

原文已有要求：身份配置 PATCH 使用 If-Match；缺少预期版本428，冲突409，成功持久化并增加version；identity配置读取包含有效端点、client identifiers、provider enabled与role mappings，禁止返回secret；MAIL/IDENTITY两条integration记录允许rotate，后续GET不披露凭据；未知、使用过和15分钟过期的link_token均必须422，VALIDATION_ERROR、retryable:false、/link_token、INVALID_VALUE。

补充选择 FED-SYS-IDENTITY-ADMIN-002-A：原文未指定集成轮换的凭据种类。实现轮换由应用管理的集成凭据，生成安全随机值、只存SHA-256摘要、后续仅返回configured布尔/rotation_version。旧凭据验证立即失效、新凭据验证有效、重启后保持。此实现不表示Mailpit SMTP密码或Keycloak远端client secret被轮换；远端provider轮换需要明确provider管理权限和协议。本地凭据轮换的核验函数提供给业务适配器，但本补丁未将该凭据引入SMTP/OIDC协议。

补充选择 FED-SYS-IDENTITY-ADMIN-002-B：PATCH允许非秘密有效配置（provider enabled、端点、client identifiers、role mappings）；未定义的字段或只读configured指标拒绝422且不修改。保存配置会作用于继承federation config discovery及integration连接探测，不只是显示假配置。

account-link使用随机token的SHA-256索引，不在状态键保存原始token；确认绑定已验证identity到原账户、发真实session cookie，decline消费token但不建session。内部issue函数只能由已经验签并匹配账户的callback调用。本补丁新增了消费端及内部接口，**未实现OIDC/SAML callback验签，也不能宣称外部provider完整account-link流程已完成**。验证token未知、重复消费、过期、decline、confirm不新增第二账户及会话建立；内部正向测试不等于真实provider正向验证。

验证：独立/tmp副本三个新增Go测试通过；主产品冻结期间没有修改主repo source/config，也没有修改case期望或扩大通过率。
