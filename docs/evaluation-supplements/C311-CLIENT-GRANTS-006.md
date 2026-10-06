# C311-CLIENT-GRANTS-006

补充来源：`09_C311-CUMULATIVE/R/work-order.md` 2.1、2.2、2.6、2.7、2.9、2.10；权威 City311 附录3.5、3.13、4.73–4.74。对应DAG `LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST`，case `late-09_c311-cumulative-service-request`；客户端权限还关联继承DATA签名bearer和撤权case。

附录允许crm.export和service_requests.write，但此前客户端登记仅允许crm.export；seed客户端不能靠私改状态获得新授权。当前保留seed原授权，提供真实管理员 `POST /api/v1/admin/integration-clients/{client_id}/grants`，JSON字段granted_scopes必须为非空、无重复、最多两个白名单值。原POST登记也支持这两个规范scope。权限更新不签发token，不绕过真实issuer、audience、签名、expiry或产品登记状态。

未知客户端404、匿名401、非管理员403、未知或重复或空scope422。成功更新提交持久授权与不可变审计；持久化失败503并回滚业务状态。旧token立即受新产品授权约束，撤销write后即使其签名scope仍含write也必须403。请求幂等key按实际client ID隔离。

`TestC311ClientGrantsUseAdministratorAndLiveSignedToken` 使用真实本地签名issuer/JWKS与公开产品API，验证provider声明不能代替产品授权、真实grant后的创建、非法更新不变、旧token撤权、重启后的授权保留。该回归已通过；正式分数来自完整evaluation运行，不由此原生回归替代。

这是明确接口选择：附录指定支持scope但未指定管理操作的路由或载荷，因此在此唯一索引记录，并不额外发明客户必须实现的管理URL。真实fixture通过管理员API准备本轮授权，不能手工编辑候选数据库或伪造bearer。
