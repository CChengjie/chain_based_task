# FED-SAFE-SIGNATURE-PROOFS-043

唯一索引：`FED-SAFE-SIGNATURE-PROOFS-043`。补充源 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` §3.6、§3.11(a,b)、§5.4。对应DAG与case：`LATE-LATE-FED-INVALID-MISSING-CLAIM` / `late-fed-invalid-missing-claim`、`LATE-LATE-FED-INVALID-DISALLOWED-ACTOR` / `late-fed-invalid-disallowed-actor`、`LATE-LATE-FED-INVALID-INVALID-AUDIENCE` / `late-fed-invalid-invalid-audience`、`LATE-LATE-FED-INVALID-INVALID-SIGNATURE` / `late-fed-invalid-invalid-signature`、`LATE-LATE-FED-INVALID-INVALID-ISSUER` / `late-fed-invalid-invalid-issuer`、`LATE-LATE-FED-INVALID-EXPIRED` / `late-fed-invalid-expired`；各断言为对应case的 `.outcome`。仅修正式证据字段与清理失败门，不增删断言、不改变产品身份合同、不升级partial。

问题：实际定向运行 `20261004102154-98805-752724043-candidate` 中，现有全局脱敏器正确识别含token/cookie的字段，但也把安全的 `token_sha256` 摘要和整个 `signed_token_proofs` 证明数组抹成 `<REDACTED>`；`session_cookie_issued:false` 同样被抹掉。历史证据保留原样，不能将被抹成字符串的证明说成完整可复核数组。

窄修：mapper安全摘要字段改为 `jwt_sha256`；039安全证明数组改为 `signed_jwt_proofs`；“没有发认证凭据”的已实际验证布尔值改为 `authentication_credential_issued:false`。不放宽全局脱敏规则，不保存原始JWT、密码、Cookie、Authorization或环境信息。证明数组仍仅包含实际RS256/JWKS验证、目标唯一差异、签名/issuer/audience/有效期结果、摘要及允许的claim投影；摘要与布尔值经实际脱敏和白名单复制后保留，嵌套原始token/secret字段仍被抹掉。

清理门：039原run finally对cleanup失败已有强制异常；run_case再在返回前严格要求 `cleanup_completed is True` 且无 `cleanup_error`，不允许false、missing/null或错误清理结果被上层当PASS。finally仍先保存白名单安全结果，使失败原因和已有实际观察在清理后可复核；prepared状态或fixture自述不替代真实case判断。

验证：7项实际证据/HTTP回归通过。新增验证安全JWT摘要与证明数组经正式run.sh脱敏器完整保留，同时原始token/secret仍被抹掉、未发认证凭据的False仍是布尔值；cleanup false/missing不能返回成功，安全失败结果仍持久化且private_context不复制。两helper语法检查通过。正式断言ID清单保持不变，3400显式断言加3运行控制仍为3403；最终成绩须用更新指纹后的run.sh重新执行。
