# FED-REAL-REMAINING-IDENTITY-039

补充文件为 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 3.4(b)、3.11(a,b)、2.5、2.6、5.1。对应 DAG 节点为 `LATE-LATE-FED-INVALID-INVALID-AUDIENCE`、`LATE-LATE-FED-INVALID-INVALID-SIGNATURE`、`LATE-LATE-FED-INVALID-INVALID-ISSUER`、`LATE-LATE-FED-INVALID-EXPIRED`；case 为各节点对应 `late-fed-invalid-*`，断言为 `.outcome`。

错误 audience 使用 038 相同的 owned Keycloak mapper 事务。将 mapper 改为真正覆盖 `aud` 的 hardcoded claim，独立 Code/PKCE 兑换 ID token，验证真实 JWKS 签名、issuer、expiry、nonce；aud 必须严格为 `fixture-wrong-audience`，不能仍含合法 client audience。JWT header 和 payload 通过拒绝重复 key 的解析，防止重复 `aud` 造成误判。其余身份 claim 与合法基线一致，finally 恢复原 mapper。真实 Keycloak 和原生 Probe 已通过此负例。

另外三项在独立 owned 标准 OIDC 故障夹具上运行。当前被测 candidate 源文件完整计算 hash 清单，实际构建并启动另一组独立产品、PostgreSQL、持久卷和隔离网络；仅该部署的 runtime issuer/JWKS 与 client secret 指向故障夹具。正常本轮评测实例不受影响。夹具实际执行授权码生成、密码认证、单次 code 消费、PKCE S256 verifier 校验和 RSA/JWKS 签名链；不会调用接收裸 JSON claim 的登录入口。

先验证合法基线：真实 Code/PKCE 登录 callback 200、profile 200、第二次登录 actor ID 相同。之后只改变一个目标条件：

- invalid-signature：从正常签名 JWT 仅翻转签名字节；签名源通过可信公钥校验，变体必须被同公钥拒绝；header/claims 不变。
- invalid-issuer：由同一可信 RSA key 真正签名，只改变 `iss`；签名有效、audience/expiry/nonce/claim 全部仍合法，不以错误签名掩盖 issuer 检查。
- expired：由同一可信 RSA key 真正签名，只将 `exp` 设为已经过去的时刻；签名/issuer/audience/nonce/claim 仍合法。不把延迟兑换 code 误称为 token 过期，因为 token 的 exp 从兑换时生成。

每个失败必须 callback 401、该独立浏览器 profile 401、不颁发产品 session cookie，且真实 records-office bearer 全部分页账户集合前后相同。之后再次使用合法基线登录，确保 prior committed 状态仍可使用。独立 fixture 的 PASS 必须来自这些实时断言，不能来自 provider 准备成功、源码字符串或预制结果。

证据包括 candidate 源 hash 清单、实际构建镜像、全部 browser/product/provider HTTP 的状态和响应 hash、每个账户分页观察及前后完整 ID 集合、JWT/可信 JWKS hash、签名有效性、单目标 claim 变化和无重复 claim 证明。私密 token、provider credential/context 和 runtime secret 覆盖文件在清理时删除；公开证据不包含密码、cookie 或原始身份 assertion。所有自有容器、卷、网络和 provider server 在 finally 中清理。

独立标准 provider 的三项负例和三项原生 Probe.scenario 已通过，合法基线前后均通过。错误 audience 的真实 Keycloak 原生 Probe 也通过。定向结果位于 `/tmp/fed-real-remaining-identity-039/real-audience-result.json`、`fault-evidence/result.json`、`native-fault-evidence/native-result.json`；这些不替代节点最终全量 `run.sh` 分数。

本补充不证明 supplied Keycloak 对任意故障都会产生同样响应；它验证当前产品对标准 Code/PKCE 和已验证签名链上的四个指定边界是否正确拒绝。036、038、039 合并后九项身份 case 都具备可执行真实观测，但是否计为通过仍须在本轮 `run.sh` 实测。

运行预算：独立故障部署使用 90 秒总启动/观察预算，清理另有最多 36 秒的独立预算，低于外层 180 秒限制。SIGTERM/定时预算用专用 BaseException 中断，不能被 readiness 的 except Exception 吞掉；network/provider/application 启动前登记实际 owned 资源，launch 未返回也可以清理。已真实在 provider-readiness 阶段分别 SIGTERM 和 timer 到期验证：均返回 BLOCKED，4 秒内完成，容器、卷、网络无残留。

账户观测限制为 20 页、2000 行、60 秒总预算；每次请求和每段读取采用剩余时间，流式读取也检查总 deadline，非终止页达到限制时明确 BLOCKED，绝不把截断集合视为完整集合。实际 20 页不终止测试验证停止和每页 proof 保留。正常原生 wrong-issuer 负例再次通过，完整 HTTP/account 分页观察保留。

构建前先捕获当前 candidate 的独立不可变源码快照，核对捕获前后 hash 一致，随后只构建该快照，防止并发修改后错误归属镜像源码。运行 secret/issuer override/context/token 文件只进入私密 TemporaryDirectory；只有明确定义的去敏 result JSON 白名单复制至共享证据。Mapper 事务另输出 identity-mapper-proofs/{variant}.json，包含 JWT/JWKS hash、实际验签与目标条件、其他身份 claim 一致和 restored mapper hash，不含原始 token/nonce/secret/env。
