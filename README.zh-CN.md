# Corteza City311 FDE

该仓库集中管理 City311 FDE 的累计能力链、节点验收材料和外部客户 Mock 系统。

## 目录

- `compressed-chains/`：累计能力链。`01_` 到 `11_` 是按方案文档排列的稳定展示入口；原无编号目录保留兼容旧脚本。
- `external-customer-mock/`：PostgreSQL、CivicWorks、legacy adapters、GIS/Open311/SOAP、通信渠道、附件、导出和备份等确定性外部边界。
- `compressed-chains/chain-order.yaml`：机器可读的链条展示顺序。

编号是阅读顺序，不替代各包 `provenance.yaml` 中声明的真实依赖关系。原 55 个节点的需求与验收材料现已全部收录到各累计包的 `evaluation/nodes/`；FND 的 Greenfield 实现仍按 `01_FND-CUMULATIVE/MATERIALIZATION-BLOCKED.md` 标记为未物化。

## 外部 Mock 验证

```bash
cd external-customer-mock
go test ./...
go vet ./...
node evaluation/contract.mjs
node evaluation/callback-contract.mjs
node evaluation/legacy-contract.mjs
node evaluation/legacy-stateful.mjs
node evaluation/channel-contract.mjs
```

`integration-contract.mjs` 需要先启动 Mock（例如 `docker compose up -d --build`），然后执行：

```bash
MOCK_URL=http://127.0.0.1:18080 node evaluation/integration-contract.mjs
```

所有接口都是 benchmark fixture，不是生产供应商系统副本。控制面 `/__fixture/v1/*` 只供评测器使用，禁止产品代码或浏览器访问。

## 提交原则

提交节点代码、需求溯源、Playwright/HTTP 验证脚本和中文报告；不要提交本地 `.env`、Docker volume、临时状态或生成日志。每个累计包的 `B`、`ref-answer` 和 `evaluation` 应保持可独立运行。
