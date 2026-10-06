# RPT-EVALUATOR-INHERITANCE-001：07 累计执行器继承修复

2026-10-04。对应节点：`compressed-chains/07_RPT-CUMULATIVE`。这是执行器与夹具边界补充，不修改 workorder 的业务要求。

## 来源与关联

业务源文件：本节点 `R/work-order.md`；继承来源分别为 01 FND、02 SYS、03 DATA、04 CMP、05 AUT、06 FED 的 `R/work-order.md`。关联 DAG：本节点 `R/contract-dag.yaml`，映射记录仍由 `evaluation/config/contract-evaluators.json` 管理。

本次保留全部 07 case、DAG 和 FED/RPT scenario 标识。将已经在 06 正式全量验证的通用执行代码合入 07，而不拿 06 的评测结果作为 07 PASS。

| 关联 case / 节点族 | 新执行边界与判定 | 未证明的范围 |
| --- | --- | --- |
| SYS bridge / SYS 身份、邮件、数据库与运维节点 | 启动真实隔离 City 夹具；使用实际部署的账户密码、CSRF 与 Origin；真实停服/恢复；记录实际 HTTP 状态与去敏响应哈希 | 配置验证不等于产品通过 |
| DATA/CMP 账户导入、类别保留等累计 case | 13 个已声明完整列表观察步骤可在有界预算内读完真实分页；保留每页证据、原 matcher/capture 和关系断言 | 不能把单页完整性当全量完整性 |
| `late-fed-claims-projection` | 真实 OIDC Code/PKCE/JWKS 验签后比较身份投影，重复登录 actor ID 稳定 | 不使用预生成 PASS 收据 |
| `late-fed-invalid-*` | 真实 provider mapper / owned 标准 OIDC 变体，登录 401、无 session、完整账户集不变；合法基线仍可登录 | 依赖不可用时保留 BLOCKED/SKIPPED |
| `late-fed-session-idle` / `absolute` | 独立当前候选部署、保留 PostgreSQL、受控业务时钟，真实 profile 在阈值前 200 后 401；绝对超时排除 idle 混淆 | JWT/state/nonce 时间仍使用实际墙钟 |
| `late-fed-session-idp-logout` | 真实 Keycloak 回调，最多 20 秒观察 profile 撤销；验证无关 local session 保留 | provider 的 sid 与 sub 行为不擅自扩大 |
| `late-fed-browser-refresh` | 真浏览器保存、刷新、服务端 GET 三方一致 | DOM 成功不等于数据已保存 |
| `late-fed-restart-check-index` | 实际交付重启验证文件与说明索引相互关联 | 索引 PASS 不宣称整个重启持久化行为已验证 |
| FED/RPT scope、attachment、scope_export | 独立角色 CookieJar；匿名请求不带已认证 session；真实导出 artifact 与当前权限筛选、上传字节及撤销校验 | 保留原有权限断言，不接受任意 2xx |
| RPT retention 与 CSV | 严格 RFC3339 解析、七个日历年计算，保留原 RPT 判定分支 | 无新增产品 PASS 证据 |

## 等待与证据

保留 `evaluation/run.sh` 唯一入口。普通候选与 release 运行都拥有隔离进程组、总预算、终止转发和有界清理；启动、分页、回调和 owned deployment 各自有期限。公开证据只从明确白名单收集：HTTP 路径/状态、响应哈希、当前运行 session/fault/mapper 结果；private context、密码、cookie、token、原始 JWT 不复制到公开证据。

## 回归验证

shell/Python 语法检查通过。07 执行器回归：真实观察安全 7 项、分页 4 项、watchdog 4 项、provider provisioning 5 项、HTTP transport 3 项、SYS fixture 5 项，共 28 项通过。

证据：`evaluation/evidence/repair-regressions/rpt-inheritance-001/regression-results.json`、`copied-files.json`。provision 测试动态 import 需要将 runtime 放入 PYTHONPATH；独立 Go transport fixture 使用 GO111MODULE=off。

上述是执行器回归，不是产品 evaluation 分数。正式 07 评分须在 case 配置和全部执行文件指纹更新、自检完成后，使用当前 ref-answer 重新完整运行。SKIPPED、NOT_EVALUATED 均不得算作 PASS。
