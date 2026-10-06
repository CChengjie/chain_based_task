# FED-LATE-FIXTURE-BINDING-001：late FED 外部夹具能力与真实产品观察

唯一索引：`FED-LATE-FIXTURE-BINDING-001`。来源：06 FED `R/work-order.md` 3、4.8、5、6，以及现有 late FED scenarios/probe；此文不改变期望或制造产品 receipts。

20261004060417-20575-2936611462-candidate 的 21 个 late FED case 缺少 binding。这些项目不能统一用 external Mock 填满。

| 夹具族 | 真实可用输入 | 必须继续补充的能力 |
|---|---|---|
| fed_claims、fed_invalid_* | City Keycloak 可正常签发有效 JWT/OIDC 身份；Mock 只有 opaque access token 和未签名 SAML | 候选真实 OIDC start/state/nonce/callback、JWT signature/key/issuer/audience/time验证；probe公开login操作须支持真实回调链条。现候选仅接受裸JSON claims及literal invalid，不能将解码JWT和字符串signature当作完整身份凭证 |
| fed_session | 真产品登录后的opaque cookie | 时钟binding必须实际推进产品使用的会话时间，IdP logout须真实关联撤销候选session。不能通过本地改时间字段/伪造401替代 |
| browser_refresh | 真实页面、save接口、可观察选择器 | 当前公开UI未提供对应完整保存交互；浏览器脚本不应凭空填selector或截获成功响应 |
| scope | 真实产品账户权限及allowed/denied记录 | 由候选公开操作创建两种记录并真实作用scope，抓取实际ID；外部seed不等于产品导入或授予权限 |
| attachment | 产品真实parent/attachment及viewer会话 | 产品上传、当前parent授权撤销、重读；Mock对象存储不提供候选parent关系 |
| audit_secrecy | 本轮真实seed credential、SESSION_SECRET等及候选实际login产生非空审计 | 本补丁准备真实登录会话并取得非空审计，覆盖已知credential/session canary；identity assertion/mail/attachment body样本仍需相应真实业务行为。该case是已声明的可执行slice，不宣称完整4.8闭合 |
| assurance_* | 候选实际交付的验证源码和notes中的命令/操作 | 没有与要求相符的verification file索引时应暴露未交付。不能写虚构test marker让静态字符串检查通过，不能用Mock自测替候选assurance |

`runtime/provision_late_fed_bindings.py` 只在loopback隔离候选上用本轮seed password进行真实POST /api/v1/session；取真实cookie，随后GET /api/v1/staff/audit-events并要求非空。输出只含公开操作映射和已实际获得的session、已知本轮credential canaries，不含预期审计结果或PASS。token/secret binding文件0600，不提交运行文件；provenance只存状态、响应hash、coverage_credit:false，不记录secret。

runner仅在late-fed-audit-secrecy且用户没有显式EVAL_LATE_BINDINGS时调用本工具；准备成功通过该step context绑定，准备失败仍由原probe记录阻塞。额外登录/审计请求是fixture control，不增加workorder断言计数，不改变case期望。原probe继续从候选读取当前audit并实际检测secret；空audit不能证明secrecy。

登录凭据读取 evaluator-owned `context.work_dir/coverage90-compose.json` 的 `context.app_service` 服务已解析启动 environment；要求 SEED_STAFF_PASSWORD 实际存在，不读取 shell os.environ 的猜测密码，不解析任意候选文件补密码。当前 runner 中并无 seed-fixture.json/runtime_credentials_json，使用现存 resolved launch 来源。实际产品 City annex 的登录名 platform.admin、邮箱 platform.admin@city.example，canonical session 返回 city311_session cookie。

验证：5项本地真实HTTP协议测试通过：从真实响应cookie绑定、登录失败不输出假binding、空audit不放行、公网origin拒绝；runner语法检查通过。协议自检不代表候选产品评测通过。当前仅/tmp待冻结解除；不得在完整运行期间修改正式代码/provider。

应用清单：新增runtime工具与tools自检，run.sh最小插入见FED-LATE-FIXTURE-BINDING-001.patch；将runtime工具加入manifest evaluator_artifacts_sha256，refresh_expectations并validate，再重跑late-fed-audit-secrecy。其余20项的前述能力仍未自动绑定，不能据此宣称解决21项。


实际候选路由联合诊断：复制当前06产品至/tmp（正式冻结树不写），调用真实 `provisionCityDirectory` 初始化来源账户，启动真实 session/audit/security handlers；Python工具从resolved compose读密码、POST真实登录、取得Cookie、GET真实非空audit并生成绑定。检查token对应产品sessions中的platform.admin@city.example、审计非空、文件0600；Go集成测试PASS（1.353秒）。此诊断验证夹具生成和真实路由，尚未等同完整部署中的late case计分。
