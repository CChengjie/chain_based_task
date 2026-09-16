# OPS-CUMULATIVE 累计验收包

本包以 `SYS-CUMULATIVE/ref-answer` 作为 Brownfield 起点：

- `B/customer-system`：完整 SYS 累计能力，不含 OPS 新增端点；
- `ref-answer/customer-system`：在同一 SYS 代码上加入 OPS-01～05 的可观察运行能力。

## 运行

```bash
node evaluation/run-playwright.mjs
```

脚本分别启动 B（19911）和 ref-answer（19912），逐项通过 Playwright `APIRequestContext` 执行条款场景，并写入 `evaluation/artifacts/ops-cumulative-playwright-results.json`。

当前实现仅声明 staged-adapter 证据。Corteza 真实 UI、CivicWorks/邮件/地图外部 fixture 尚未在本包中伪造；相应场景必须在真实产品运行时补测。
