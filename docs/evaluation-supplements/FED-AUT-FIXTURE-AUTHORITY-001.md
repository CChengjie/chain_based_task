# FED-AUT-FIXTURE-AUTHORITY-001

补充 evaluator 建立业务夹具时的身份选择，不改变产品 workorder 权限。来源：SYS 用户管理的管理员权限、CMP 模块定义管理权限，以及 AUT 非管理员设计者的隔离约束。

原 `cov90-aut-second-account-fixture` 以 workflow designer 创建第二 staff；`cov90-aut-required-target-fixture` 同样以 designer 创建 CMP 模块。旧产品返回 403 合法，但阻塞后续 19/10 个断言。夹具现在显式依赖 `cov90-sys-seed-platform-admin`，使用产品登录后保存的管理员 cookie 和真实 CSRF token。第二账号登录使用带 Origin 的匿名本地身份请求。

工作流操作仍使用 designer 原会话；管理员身份仅创建用户和目标模块。保留原断言 ID、201/200 状态与后继捕获，不把授权拒绝改为接受成功，也不赋予 designer 用户或模块管理权限。

DAG 关联：第二账号前置控制节点及引用 `cov90-aut-other-session` 的 AUT designer/visibility/history 契约；目标模块前置控制节点及引用 `cov90-aut-required-target` 的 CREATE_RECORD 必填验证、运行时 null 验证契约。详细逐项断言可按 captures 检索 `evaluation/config/cases.json` 与 contract projection。

验证：需在正式产品运行中确认前置建立成功、designer 的后续权限断言仍有效，不能只依靠配置验证。
