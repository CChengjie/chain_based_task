# CMP-CUMULATIVE 累计验收包

本包以 `SYS-CUMULATIVE/ref-answer` 作为 Brownfield 起点。`B` 保留 SYS 全部能力但不包含 CMP 增量；`ref-answer` 仅实现需求条款明确的服务请求幂等创建和自定义字段定义接口。接口是测试适配器，不能替代最终 Corteza UI 证据。

运行：

```bash
node evaluation/run-playwright.mjs
node evaluation/run-external-integration.mjs
```

外部集成验证会启动独立客户 Mock，并通过 `OBJECT_API_BASE_URL` 验证产品实际调用对象存储边界；未配置该变量时，保留 staged adapter 的本地行为。

完整条款和场景见 `evaluation/source-clauses.md`、`playwright.md`、`expected-results.md`。
