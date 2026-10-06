# FED-SYS-PUBLIC-FIXTURE-010：已撤销会话与 HTTPS 子应用 Origin 的真实请求绑定

来源：累计 SYS workorder 10.14、10.17–10.21、9.7；DATA 对 public local identity 的 Origin 和 session CSRF 约束。

对应 DAG case：SYS-RESET-MAIL-LIFECYCLE、SYS-OPS-HTTPS-COOKIE。

## Reset：Relational + Exact

产品完成 reset 后，旧两个 session 访问 profile 必须401，原断言保持。重复 token 的公开 API 判断应该使用独立匿名 client：携带已撤销 session 的旧 browser 会被 DATA session/CSRF middleware 正确拒绝401，这个结果不能说明 token 被再次使用。新匿名 client replay 仍必须精确422 INVALID_RESET_TOKEN，继而新password真实登录必须200。没有放宽为接受401，没有删除旧 session 撤销断言，也未清除旧client jar来掩盖其撤销状态。

## HTTPS cookie：Invariant + Exact

owned子应用以 https APP_BASE_URL 启动但 through isolated HTTP listener观察 Set-Cookie发行。该子应用的 local POST login Origin 必须显式等于其实际 supplied https APP_BASE_URL，不能从主应用的 http APP_BASE_URL继承。使用既有真实HTTP helper发送明确Origin，不修改产品允许来源，不跳过CSRF，不让错误origin通过；仍只接受200及恰好一个Secure city311_session cookie。

## 验证

Python3.9两项真实HTTP回归通过：正确child HTTPS Origin获200/错误主app Origin获403；old client留有revoked cookie而独立匿名 replay与newpasswordlogin请求均不携旧cookie。实际产品通过状态来自下一轮小范围真实产品运行。
