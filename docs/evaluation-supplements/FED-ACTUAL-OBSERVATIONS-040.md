# FED-ACTUAL-OBSERVATIONS-040

唯一索引：`FED-ACTUAL-OBSERVATIONS-040`。补充源 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` §3.6、§3.11(a,b)、§3.12(a,b,c) 及 §5.4 的可复核验证记录。对应 DAG 为 `LATE-LATE-FED-CLAIMS-PROJECTION`、8 个 `LATE-LATE-FED-INVALID-*`、`LATE-LATE-FED-SESSION-IDLE`、`LATE-LATE-FED-SESSION-ABSOLUTE`、`LATE-LATE-FED-SESSION-IDP-LOGOUT`。对应 case 为同名小写 `late-fed-*` 及各 `.outcome` 断言。此补充增强证据持久化，不增加或删除 case/断言，不升级原 partial 状态。

每个外部 case 的真实公共请求观察单独保存到 `evaluation/evidence/<run>/requests/actual-observations/late-case-<sequence>/`。保留实际 HTTP method/status、无 query 的 path、响应原始字节 SHA-256，以及账户 export 每一页的独立观察；不保留响应正文、Cookie、Authorization、密码、nonce、原始 JWT 或环境字典。失败/Blocked 也会保存已经发生的安全观察，不从 fixture 已准备推导 PASS。

运行器只复制当前 case 对应的白名单：`late-probe-observations.json`、idle/absolute 对应 `session-boundary-evidence/*.json`、指定 fault condition 的 `identity-faults/<condition>/result.json`、指定 mapper variant 的 `identity-mapper-proofs/<variant>.json`。每个 JSON 经现有脱敏器处理，并写入当前 case 的文件 SHA-256 索引。039 可直接写入当前 case 目录，随后同样脱敏并建立索引；无效 JSON 删除并记录 `invalid_json_not_saved`。不复制整个临时目录，不复制 private-context、capability、tokens、compose/env；拒绝 artifact 或其目录的符号链接。case 开始前清理对应 scratch 观察，避免把上次 case 的文件当本次观察。035 child 即使实际失败也在判 PASS 前保存真实输出，随后临时部署目录清理不会抹掉正式证据。

037 provider 操作保留实际 admin/session DELETE204、产品 backchannel callback POST 的实际完成日志 status/hash、配置更改后读取并恢复的实际 attributes hash。产品 callback 的200证明公共边界已经接受；它不等同于 evaluator 独立查看和验签 provider 私密 logout_token。产品实现的独立 RS256/JWKS、issuer/audience/iat/jti/events/no-nonce/sid/sub 拒绝测试另见037。Mapper proof 的独立实际 JWT/JWKS 验签及目标变体验证由038/039记录，亦不保存 token。

若 provider callback 异步送达，IdP logout case 最多观察20秒，单次请求 timeout 受剩余预算限制，每次 profile200/401均留证，不调用产品 local logout。最终必须观察到401；非200/401立即失败，预算耗尽失败。该窗口用于有界观测送达，不更改产品§3.12(c)立即撤销要求，也不把长期等待当验证。当前实测 supplied Keycloak单session DELETE同步返回后，产品立即401；默认global多sid通知限制与sub-only模式范围仍按037披露。

Fixture provenance 用8个具体 negative condition与真实准备列表做差，不再使用含混 `fed_invalid_*`。准备错误仅记录phase、error_type及固定去敏说明；`coverage_credit:false` 保持，prepared不计通过。

验证：5个证据/真实HTTP回归通过（白名单、脱敏、scratch清理后仍可读、符号链接、直接写入结果/坏JSON、异步观察）；5个fixture preparation回归通过。037真实 owned Keycloak 双session精准撤销、sub-only global撤销、实际driver callback POST200、provider DELETE204、配置原/恢复attributes hash一致，无关local200；实际临时证据 `/tmp/fed-evidence-refresh-040/real-result.json`、`logout-observations.json`。Go backchannel/session相关回归通过。正式3400个显式断言保留，连同3个运行控制仍为3403；正式分数以冻结后run.sh重跑为准。
