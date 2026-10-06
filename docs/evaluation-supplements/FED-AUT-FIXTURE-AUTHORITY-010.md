# FED-AUT-FIXTURE-AUTHORITY-010：独立会话与显式来源模块权限

唯一索引 `FED-AUT-FIXTURE-AUTHORITY-010`。对应 `compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 8.2(b)、8.5(b)、8.7–8.9、5.21、7.17；继承 `04_CMP-CUMULATIVE/R/work-order.md` Section 9 的模块当前权限契约。

对应 DAG：`COV90-COV90-AUT-EFFECT-SET_FIELD`、`COV90-COV90-AUT-EFFECT-ASSIGN`、`COV90-COV90-AUT-RUN-AS-RECHECK`，以及其前置case `cov90-aut-module-fixture` 和 `cov90-aut-second-account-fixture`。

当前失败根因之一是run-as-recheck最终恢复管理员时，使用第二账号X-Session头却由主会话CSRF夹具提供身份；真实第二账号cookie没有独立保存，恢复返回403，造成后续正向effect源记录创建403。修复方式为把第二账号登录保存到独立cookie jar，所有明确引用该第二账号的请求使用同一cookie jar，CSRF也从真实第二会话获取。撤权、拒绝更新和拒绝激活的原断言全部保留，不以主账号代替第二账号。

正向动作fixture另外通过真实平台管理员cookie和公开模块permissions PATCH，显式只给隔离的AUT来源模块中的workflow_designer create/read/update权限，不赋delete，不改全局产品默认权限和其他模块。这是场景前置setup，HTTP200作为控制断言，不计作新增workorder覆盖；正向动作仍必须真实触发、留下SUCCEEDED执行记录且改变目标值，不能用授予权限本身判定动作通过。

完整评测中的原证据保留，新的fixture必须经过后续实际产品评测。临时JSON变换验证：仅第二账号登录cookie、明确引用其会话的请求身份、AUT模块fixture权限setup发生变化；所有业务拒绝断言保持。
