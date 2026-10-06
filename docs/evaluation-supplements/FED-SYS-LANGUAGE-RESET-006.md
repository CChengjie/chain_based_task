# FED-SYS-LANGUAGE-RESET-006：账户语言回退与真实密码重置链接

来源：06_FED-CUMULATIVE/evaluation/runtime/foundation/R/work-order.md（继承 SYS），语言 precedence 与 10.10–10.21、16.13。

对应累计 DAG case：SYS-LANGUAGE-FULL-PRECEDENCE、SYS-RESET-MAIL-LIFECYCLE，以及继承 public vocabulary/help 语言 case。

## 实现与边界

语言为 Relational contract：显式有效 query > 有效 language cookie > 当前真实 session 账户 preferred_language > EN；非法 query/cookie 继续往下一层回退。公共 vocabulary 原实现漏掉账户层，现复用真正 session 对应账户读取，不接受伪造 X-Actor，也没有改变 evaluator 的 VI 期望。

重置邮件为 Invariant + Relational contract：重置 token 仅可通过重置链接出现在安全通知中（16.13），链接以部署 APP_BASE_URL 为 origin，随机 token 作为 URL 编码参数。提供 /auth/password-reset 表单调用既有 public POST /api/v1/auth/password-reset/confirm。页面 no-store / no-referrer、无外部资源、JS 读取后从地址栏移除 token，HTML 不反射 query token；服务端仍只保存 digest。链接路径为 workorder 未指定的实现补充，不改变公开 API。

匿名/已登录语言、query/cookie优先级、非法值、未知session共8组合；重置页不反射canary并拒绝错误method；原重置单测改从真实链接提取token，仍检查未知/过期/替换/单次使用/撤销sessions/不泄密和SMTP失败清除token。完整 Go tests 结果见执行记录；下一轮运行外部SMTP lifecycle提供产品证据。
