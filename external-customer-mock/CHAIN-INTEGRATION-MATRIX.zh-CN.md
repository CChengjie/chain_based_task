# 外部 Mock 与能力链映射

该栈在所有链条中保持相同的 host、消费者凭据、控制凭据、逻辑时钟和状态重置语义。链条只增加产品对外部边界的使用，不复制或修改 Mock。

| 链 | 使用的外部边界 | 主要验证 |
|---|---|---|
| FND-GF | 无业务调用；可启动依赖 | clean startup、无公网、评测拓扑可达 |
| SYS | PostgreSQL、identity | 基线认证、session、角色和持久化连续性 |
| OPS | PostgreSQL、所有 fixture 控制面 | seed、迁移、重启、故障注入、恢复 |
| CMP | PostgreSQL、object | Compose 记录、附件元数据和权限连续性 |
| DATA | map、mail、object、PostgreSQL | 地理编码、导出、邮件和数据保存 |
| FED | identity | OIDC/SAML/OAuth 发现、token 和失败边界 |
| WEB | identity、PostgreSQL | 公共/员工入口、语言、会话和响应式流程 |
| AUT | workflow OAuth、mail | 工作流 HTTP action、token 错误和提醒副作用 |
| C311 | CivicWorks、map、mail、identity、calendar、object | 提交、状态、分派、回调、ICS、附件和审计 |
| RPT | PostgreSQL、object、mail | 报告筛选、CSV、导出范围和通信结果 |
| FIN | 全部边界 | clean install、legacy seed、升级、重启、失败恢复和最终回归 |

FND-GF 的“无业务调用”是刻意的：Greenfield 只验证空框架交接，不应因为评测器启动了外部栈就要求它实现 City311 适配。FND-04 及以后才将 legacy seed、CivicWorks 映射和外部副作用纳入产品验收。

评测器必须分别记录：产品请求、Mock 消费者结果、Mock 控制面状态和持久化状态。控制面结果是 fixture 证据，不是浏览器产品行为；浏览器不能访问 `/__fixture/v1/*`。
