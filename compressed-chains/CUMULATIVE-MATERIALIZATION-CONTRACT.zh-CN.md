# 累计链条 B/ref-answer 物化契约

## 目标

每条能力链都必须物化为一个可独立运行的累计验收包。包内的 B 和 ref-answer 必须来自同一条累计链，而不是把最终 ref repo 同时复制两份。

## 定义

对链条 `L`：

```text
B(L)          = 前一累计检查点的 ref-answer 快照
ref-answer(L) = B(L) + L 的需求增量及其最小依赖闭包
```

唯一的 Greenfield 起点是 `FND-CUMULATIVE`。SYS、OPS、CMP、DATA、FED、WEB、AUT、C311、RPT、FIN 均为 Brownfield 累计链，必须继承前一检查点。

## 完整包要求

每个目录必须包含：

- `B/customer-system/`：可构建、可启动的前一累计快照；
- `ref-answer/customer-system/`：加入本链增量后的可运行快照；
- `evaluation/source-traceability.md`：每个行为到原始条款的映射；
- `evaluation/playwright.md`、`check-flow.md`、`expected-results.md`；
- 独立运行时和确定性 fixture；
- 统一脚本和预期/实际结果报告；
- `provenance`、固定 source commit、hash 和排除清单。

## 代码重构规则

1. 以固定的 `corteza_fde` commit 为 source of truth。
2. 按 Go package、前端 workspace 和装配闭包抽取，不按单文件强行裁剪。
3. `server/app/servers.go`、公共 `server/pkg`、store、provision、vendor 和前端共享组件是跨链装配依赖，必须显式记录为 `SHARED-BASE`。
4. 每个 ref-answer 只能新增当前链条的源条款能力；未由需求支持的功能不得加入评分。
5. 若无法确定前序 B、fixture 或增量边界，状态为 `CODE_NOT_MATERIALIZED`，不能报告 PASS。

## 验收门

- B：必须可运行，并在当前链的新增行为上产生可解释的缺失/拒绝结果；
- ref-answer：通过当前链新增行为和全部继承回归；
- 两者均需区分源码 preservation、运行时适配器、源定义 API 和真实 UI 证据；
- 任何脚本自检、源码 hash 或 build marker 都不能单独构成客户行为通过。
