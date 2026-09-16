# OPS-CUMULATIVE 验证报告

执行命令：`node evaluation/run-playwright.mjs`。候选分别以独立进程启动，端口 19911/19912；证据类型为 `staged-adapter`。

| 编号 | 原始需求条款 | 预期 | B 实际 | ref-answer 实际 |
|---|---|---|---|---|
| OPS-CUM-01 | OPS-01 §3.4.1、§13.3.3 | POST seed 返回 200，`status=idempotent` | 404（预期未实现） | 200，符合 |
| OPS-CUM-02 | OPS-01 §15.2.3 | seed 状态 200，下一编号 `SR-2026-00041` | 404（预期未实现） | 200，符合 |
| OPS-CUM-03 | OPS-02 §3.4.2、§13.3.2 | 保存设置返回 200，`status=stored` | 200，继承 SYS 能力 | 200，符合 |
| OPS-CUM-04 | OPS-03 §3.2.2-3.3.1、§13.1.4 | migration 重放返回 200，`idempotent` | 404（预期未实现） | 200，符合 |
| OPS-CUM-05 | OPS-04 §5.3.2-5.3.3 | 合法回调 200，`accepted` | 404（预期未实现） | 200，符合 |
| OPS-CUM-06 | OPS-04 §10.2.4-10.2.5 | 非法签名 401，`INVALID_CALLBACK` | 404（未注册回调，不能判定产品语义） | 401，符合 staged 契约 |
| OPS-CUM-07 | OPS-05 §14.2.1-14.2.4 | 健康检查 200，`status=ok` | 200，继承 SYS | 200，符合 |

## 判定

B 的 5 个 404 是 Brownfield 增量基线的预期结果，不是启动失败；B 仍可构建并运行。ref-answer 的 7 项全部通过，证明 OPS staged adapter 增量已叠加到 SYS 基线。OPS-02 的真正容器重启和 §13.3.2 全部状态、OPS-04 地图/邮件/CivicWorks 外部 fixture、OPS-05 真实浏览器族与 WCAG 旅程尚未由本包伪造，必须在真实产品/fixture 可用后补测，不能将本报告当作最终 City311 验收。

完整 JSON 证据见 `artifacts/ops-cumulative-playwright-results.json`。
