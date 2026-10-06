# FED-SYS-REAL-OUTAGE-FIXTURE-022 — 真实身份服务停机前置

来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 11.22、11.23、21.9；case为cov90-sys-identity-outage，DAG COV90-COV90-SYS-IDENTITY-OUTAGE，原三条cov90.sys.identity.outage/error/no-session断言保留。

旧case没有停止实际运行的City身份服务，却要求正常登录起点返回503；之前产品404掩盖了前置错误。改用现有SYS-IDENTITY-OUTAGE真实测试体：只停止本轮所有的identity服务，观察OIDC与SAML起点的503、消息与retryable，再在finally恢复并等待实际发现端点就绪。bridge将真实OIDC请求的HTTP status及payload作为观察字段返回，原exact503与错误结构分别读取该真实观察，不凭test-body通过状态生成期望值。no-session仍通过独立匿名GET/session观察。

未取得实际HTTP观察时断言不能通过；停机/恢复失败保持明确基础设施或夹具失败，不使用健康provider人为503。不增加case/断言数量。运行入口仍为evaluation/run.sh。
