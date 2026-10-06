# City311 外部客户 Mock 栈

这是评测器提供的独立外部依赖，不属于 B/ref-answer 产品代码。它从 FND-GF 到 FIN 共用同一组确定性边界，并通过环境变量注入给候选系统。

## 需求来源

[`requirements-detail-table.md`](requirements-detail-table.md) 逐条记录与本 Mock 相关的 Buffalo 311 RFP 原文、CivicWorks 公共消费者合同、Mock 观察面和 Eval 证据。该文档明确区分客户需求、公共外部协议、二次分析和仅供评测使用的控制面；Mock 自测通过不代表候选 CRM 已满足对应产品需求。

## 启动

```bash
docker compose up -d --build
curl http://127.0.0.1:18080/healthz
```

不访问公网。`postgres` 首次初始化时加载 `postgres/init/001_legacy.sql`，提供可迁移的 legacy 用户、请求、部门/地区和 CivicWorks 映射；`customer-mock` 在一个隔离服务中提供 CivicWorks、legacy adapters、GIS/Open311/SOAP、SMS/CTI/IVR、聊天/社交、通知、附件、导出、OIDC/OAuth、工作流、ICS 和对象存储边界。所有接口都是确定性 fixture，不是任何真实供应商产品的副本。

## 消费者与控制者

产品只使用 `mock-consumer-token`、`X-Benchmark-Run-Id: city311-local`，访问 `/civicworks/*`、`/map/*`、`/mail/*` 等消费者接口。评测器单独使用 `mock-control-token` 访问 `/__fixture/v1/*`，进行 reset、故障注入和 snapshot。控制 token 不得进入浏览器、产品 API 或候选源码。

## 链条使用边界

- FND-GF：可启动该栈，但只验证构建/启动，不要求产品调用外部服务。
- SYS/OPS/DATA/FED/AUT/C311/RPT：按对应需求条款逐步启用身份、持久化、地图、邮件、CivicWorks、legacy adapters、工作流、ICS 和报表外部观察。
- FIN：在同一栈上执行 clean install、legacy seed、重启、迁移、故障恢复和完整回归。

所有状态保存在命名 volume 中；使用控制接口 reset 后可重复运行。内部控制接口不是产品行为证据。

## 契约验证

```bash
go test ./...
node evaluation/contract.mjs
node evaluation/callback-contract.mjs
node evaluation/legacy-contract.mjs
node evaluation/legacy-stateful.mjs
node evaluation/legacy-postgres.mjs
node evaluation/channel-contract.mjs
MOCK_URL=http://127.0.0.1:18080 node evaluation/integration-contract.mjs
```

各 Node 脚本输出 JSON 结果到 `evaluation/artifacts/`，并以非零退出码表示失败。`integration-contract.mjs` 需要先启动 Mock。

`evaluation/legacy-contract.mjs` 额外验证 RFP 中 IPS、Treekeeper、User Fee、MUNIS 的最小方向性接口。当前 Go Mock 不连接 PostgreSQL；`postgres/init/001_legacy.sql` 是供产品迁移验收使用的独立 legacy 输入，不能视为 Mock 已完成迁移或双向回写。

`evaluation/legacy-postgres.mjs` 使用隔离 Compose 项目直接验证该输入：clean seed、重复迁移、写入后仅重启 PostgreSQL，以及重启后的记录/回写保持。结果写入 `evaluation/artifacts/legacy-postgres-results.json` 和中文证据文件；脚本结束时只删除本次隔离项目及其 volume。

## 累计评测夹具接入

`evaluation/provision-evaluator-fixtures.py` 可获取外部 workflow token，以及由独立 City Keycloak 真正签发的 records-office 有效/缺 scope token，并记录可审查的来源。当前 Mock 的 `/identity/oauth/token` 仅返回 opaque token、SAML 响应未签名，不能用作验证签名身份的替代。CSRF、候选平台管理员授权和 AUT execution history 必须来自候选产品本身。具体来源、case 关联和运行方式见 [FED-EXTERNAL-FIXTURE-001](../docs/evaluation-supplements/FED-EXTERNAL-FIXTURE-001.md)。
