# DATA 累计验证报告

执行器：`evaluation/run-playwright.mjs`。B 继承 SYS ref；ref-answer 增加数据域的最小公开行为。

| ID | 条款范围 | 预期 | B | ref |
|---|---|---|---|---|
| DATA-B-01 | 11.7 导出前置 | 未实现 DATA 路由返回 404 | 404 PASS | - |
| DATA-R-01 | 11.7/权限 | 无凭证导出返回 401 | - | 401 PASS |
| DATA-R-02 | 10.2.4 分派结果 | 合法请求返回 201、ASSIGNED、work_order_id | - | 201 PASS |

DATA-03 回调幂等、签名和不回退场景因原规格缺少 CivicWorks companion contract，保持 BLOCKED，不虚构协议。报告结果是 API adapter 证据，不代表真实外部集成已验收。
