# FED-SYS-CUMULATIVE-FIXTURE-009：累积版本契约与可恢复的真实操作夹具

## 来源和节点

- SYS：evaluation/runtime/foundation/R/work-order.md 13.7、13.16、13.19–13.21、15.2、16.13。
- DATA：specification-first/episodes/C311-REF-DATA/R/work-order.md 6.3、6.6、6.29，后继版本契约覆盖 SYS 中较早的 expected-version 语法。
- Case/DAG：SYS-ADMIN-IF-MATCH、SYS-ADMIN-ROLLBACK-NO-HISTORY、SYS-PUBLIC-CONTENT-LANGUAGE、SYS-RESET-MAIL-LIFECYCLE、SYS-OPS-COMPOSE-BOUNDARY、SYS-OPS-CHANGED-STATE-PERSISTENCE、SYS-OPS-HTTPS-COOKIE、DATA branding version、AUT 当前管理员角色恢复。

## 判断规则

Exact：累计 SYS publication endpoint 的 If-Match 缺失或非 quoted decimal 按 DATA6.29 返回428 EXPECTED_VERSION_REQUIRED；合法但过期decimal返回409 VERSION_CONFLICT和当前version。大数字不允许整数溢出后变成合法当前值。DATA6.6要求 draft PATCH 同样推进 version；publish和rollback仍各推进一次。测试改成真实的变更序列，不固定旧错误version。

Relational：rollback-no-history先于首个HOME publish运行，前置服务登录由bridge自身建立、无case dependency。若合法产品已seed两个以上published版本，则无法建立无前态fixture，明确BLOCKED_BY_FIXTURE而不报产品FAIL；0或1版本都无previous published state，失败后整个record和版本history必须完全不变。

Normalized/Relational：public language fallback明确PATCH VI为空；PATCH省略VI可合法保留历史值，不能据此强行要求fallback。

Relational：owned运行默认seed password满足原有新密码边界，正向seed登录请求绑定实际runtime seed；负向password/canary不替换。修改profile/password、真实重启/重建后新密码成功和旧密码401均保留，finally能合法恢复旧password。调用者显式提供非法恢复密码时仍不能放宽产品校验。

Invariant：reset SMTP使用 supplied SSL_CERT_FILE CA，保持TLS>=1.2及真实hostname验证；不关闭证书验证。真实本地STARTTLS/auth/message roundtrip验证CA信任。

Relational：只有owned sys-https-cookie随机子容器通过compose clock wrapper时，先停止主app、防止共享durable state并发写，再按既有monotonic baseline推进clock；不改 intentional startup variant override，不删除highwater，不把clock倒退。finally清理子容器并恢复主app健康。

Invariant：runner副本将已创建的City network明确设为external；cleanup仅在City与app全部down后，验证name=ownerproject-default、明确evaluator owner label、无attached containers，再remove。拒绝非owned/shared network、仍占用network；不修改客户产品compose或外部customer mock。

Relational：当前第二platform_administrator使用真实session/cookie/CSRF撤销或恢复另一管理员角色，应获200；普通账户仍403，匿名401；auditActor为真实调用者，不硬编码platform-admin。

## 验证

产品累计Go测试全部通过25.926s；新增真实TLS SMTP、real cookie/CSRF second-admin与expected-version边界。Python3.9三个fixture回归通过（owned child选择、seed/顺序、network ownership/occupied boundary），shell和runtime语法通过。实际产品evaluator结果需下一轮运行，以上测试不记作产品PASS。
