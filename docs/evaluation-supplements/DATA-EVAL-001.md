# DATA-EVAL-001：DATA evaluator 的签名、边界和夹具观察程序

类型：测试观察程序与规范解释。没有新增产品业务要求。

来源：`specification-first/episodes/C311-REF-DATA/R/work-order.md`；当前 SHA256 为 `2cfe4c4c81eb37b13e970ba295ae4fe7d167537135a1b4f62eb6509cd8abcdee`。

## 签名观察

对应原文11.1—11.6、11.10—11.13；DAG节点 `DATA-REGISTERED-SIGNED-SINK-LIFECYCLE` 与 `DATA-EXP-SINK-*`；case为 `data-signed-sink-lifecycle` 和 `data-expanded-sink-*`。具体断言ID、逐定位点对应和期望见 `docs/DATA-evaluator-case-inventory.json`。

原文要求HMAC-SHA256覆盖 `timestamp + '.' + exact_request_body`。观察adapter `evaluation/sink-signature.rb` 从请求原始字符串计算签名，不先解析或重新排列JSON。`tampered` 模式对另一组字节签名，而发送原始请求，验证改变字节不能保留授权。

时间分区采用当前时刻附近、过去299秒、未来299秒、过去301秒、未来301秒。299/301是避开整数秒边界和请求传输抖动的观察点，产品窗口仍是原文300秒。当前没有可冻结服务器时钟的夹具，因此没有宣称完成精确300秒边界验证；若传输延迟越过窗口，应核查观察时间而不能新增产品响应SLA。

缺失签名、缺失时间戳、非十六进制签名、错误HMAC分别有独立case。已接受同一message_id的重复请求比较原业务ID和receipt关系；不忽略业务ID。

## Bearer夹具

对应12.1及13.1—13.3、13.7；DAG `DATA-REGISTERED-OAUTH-EXPORT-BASIC`；case `data-oauth-export-basic`。

`auth_fixture`过去被runner静默忽略，现必须从 `EVAL_RECORDS_OFFICE_TOKEN_FILE` 读取身份服务签发的token。该变量是evaluator观察接口，不是新增产品配置要求。缺少文件时，只把该case的断言标为 `BLOCKED`，理由为 `blocked_by_fixture`，不计产品失败，也不使用无签名token替代。

现有隔离runner仍把身份服务指向不可达地址，主要为历史故障检查服务；有效bearer正向闭环还需要启动City身份服务，并使应用issuer、token issuer与JWKS观察一致。仅给token文件并不足以证明这一步完成。没有伪造这项正向通过。

## 权限与文档

原文4.17、7.3、9.10、10.7、11.15、12.14、14.9、14.10明确列出的路由各有未认证Exact断言，对应 `DATA-EXP-PROTECTED-*`。这只验证未认证拒绝，管理员正向成功、跨权限403及拒绝无状态变更仍需要独立断言。

原文16.1—16.2的明确操作各有描述存在、method、security及responses断言，对应 `DATA-EXP-DOCS-OPERATION-*`。同两次GET的JSON关系断言不能证明原文16.5要求的重新生成字节相等；此缺口保留。

原文17.2和17.8规定的有限字段集合、served-root集合有Exact断言，对应 `DATA-EXP-DELIVERY-DECLARATION`。早期FND/SYS的delivery-note键集合存在当前阶段覆盖规则，旧case失败须依据当前DATA条款审核，不能把旧键集合强加给当前交付。

## 来源范围

877是FND/SYS/DATA三个主workorder的独立定位点分母。annex另行固定在 `evaluation/annex-inventory.json`（8个文件、74个编号定位点）；这份清单未完成DAG与可执行断言闭包，未纳入877分母，也没有以100%主文件入图率宣称全规范完整覆盖。

## 文档格式的观察能力边界

16.2未规定OpenAPI格式。当前route/method/auth/status观察器只解析OpenAPI JSON：HTTP200且采用另一合法格式时，相关断言标为 `BLOCKED` / `blocked_by_observation`，不能判产品失败。HTTP404等缺失操作仍是实际结果，不由格式保护豁免。OpenAPI认证说明可以在operation或顶层继承，也可采用标准公开默认值；不强制每个operation显式携带security数组。

`test-docs-observation.rb`使用HTML和自定义operations JSON两个negative specimens验证它们不会被判产品失败，并验证缺少endpoint的404不会被隐藏。这不是自动证明这两份描述符合16.2的全部语义；仍需相应格式adapter审核。
