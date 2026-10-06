# FED-IDP-CALLBACK-RESTORATION-042

唯一索引：`FED-IDP-CALLBACK-RESTORATION-042`。补充源 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` §3.12(c) 及 §5.4；对应 DAG `LATE-LATE-FED-SESSION-IDP-LOGOUT`、case `late-fed-session-idp-logout`、断言 `late-fed-session-idp-logout.outcome`。此补充修正 evaluator-owned provider 配置恢复的验证，不改变产品logout权限范围，不增删断言，也不升级原 partial。

问题实证：定向运行 `20261004102154-98805-752724043-candidate` 的实际观察记录 providerDELETE204、backchannelPOST200、最终profile401，但 `callback_configuration_restored.restored=false`。原 fixture 仅将原client attributes再次PUT回Keycloak；Keycloak以merge处理attributes，原本不存在的临时backchannel key不因省略而被删除。原实现只记录恢复失败而仍允许case PASS，因此那一轮PASS不能证明fixture完整恢复。后续中断的全量证据须保留为未完成历史，不据此给新版本计分。

修正：真实单clientGET取得修改前完整attributes。恢复时，原本不存在的三个临时key明确设null使Keycloak删除；原本存在的值与全部其它attributes按真实baseline恢复。无论是否启用observer，恢复PUT204之后都必须真实GET，并对全部attributes规范JSON SHA-256逐值比较。不一致抛出验证失败，case FAIL；observer仍保存false和两份摘要，不能把204当恢复成功。keys为 `backchannel.logout.url`、`backchannel.logout.session.required`、`backchannel.logout.revoke.offline.tokens`。不保存clientsecret、token、headers或原配置正文。

验证：独立owned supplied Keycloak实测两种baseline——三个key全不存在，以及三个key有原值——都真实Code登录、provider session DELETE204、产品profile401，恢复后的全部attributes与baseline一致。安全证据 `/tmp/fed-logout-restore-041/result.json`（临时目录编号不是文档索引）。四项独立HTTP回归还验证：缺失key真正删除；已有值和其它attributes保留；provider恢复PUT204但GET仍错误必须FAIL；没有observer也必须FAIL。断言清单保持3400显式项，加3个运行控制共3403。新正式结果需以更新指纹后的run.sh重跑为准。
