# WEB-REAL-FIXTURES-003：真实浏览器观察夹具与异步准备边界

唯一索引编号：`WEB-REAL-FIXTURES-003`。

补充文件：`compressed-chains/08_WEB-CUMULATIVE/R/work-order.md`。对应 evaluation DAG：当前 `late-web-*` case 对应的 WEB 3–8 节 contract 节点；具体条款沿用每个 case 的 `workorder_refs`，不修改原需求或期望。

`evaluation/runtime/provision_web_profile.py` 从本轮 evaluator 已解析的启动配置读取真实 seed 密码，初次匿名登录公开 `/api/v1/session`。需要账户状态的 case 通过公开 `/api/v1/accounts` 创建独立 constituent，再实际登录和查询 profile；不在浏览器注入伪造权限、session 或服务端状态。每项准备均记录 method、path、HTTP status 和响应摘要哈希，`coverage_credit=false`，不能替代评分断言。

完整 profile 只写本轮私有 work directory，权限 0600；run.sh 传给浏览器私有 context，公开证据不复制密码、cookie、CSRF、完整 profile 或原始响应。准备失败只影响对应 case，不能自动通过。已有用户提供的真实 observation profile 保留优先级。

| 条款 | 准备与可执行观察 | 补充边界或限制 |
| --- | --- | --- |
| 4.3–4.8 | 独立 constituent 的 `/account`，真实 profile display_name；刷新比对 saved DOM；原生确认取消保留编辑、确认重新读取提交值 | 等待 account-ready，避免初始空 DOM 被误作真实保存值；case 本身不保存未提交编辑 |
| 4.9 | constituent 访问真实管理员页面，观察 server-gated denied | 不通过隐藏导航推断权限 |
| 4.10 | 缺少真实删除后 browser resource route 时保持独立缺夹具 | 未知路径 404 不能冒充删除生命周期 |
| 5.3 | UI 实际启动提供方请求，实际失败后显示解释和重试控件 | 不构造 `?error=` 查询参数冒充提供方故障；若配置提供方成功则该失败夹具不成立 |
| 5.9–5.11 | 独立账户偏好实际保存后登出再登录；保留 route/input；真实缺翻译键 Privacy notice 使用英文 | account case 恢复 EN；等待语言提交完成，不在请求尚未提交时退出；只证明指定 fallback 文本 |
| 6.1–6.5 | 实际 API 载入 workflow、report、管理视图；独立 account 的 help dialog | ready 只在对应实际 API 成功后成立；帮助不提交或丢弃输入 |
| 6.6 | 明确未供应的 `/staff/bulk` 显示稳定 unavailable，且没有 fabricated record DOM | 不把已供应的请求提交/列表当 unavailable；有限指定页面观察 |
| 7.1–7.8 | 查询真实 draft、published、版本 history，必要时通过正式 publish 建立真实 baseline；浏览器执行 draft/preview/publish/history/rollback；恢复 published 与 draft | PATCH 与 publish 各推进版本；prior published version 来自公开 versions，不假定等于当前 draft version。恢复会产生新历史版本，不删除原历史 |
| 7.4–7.5 | 实际 preview-width 控件改变 frame 宽度；真实管理员 draft/publish logo_alt，再观察公共 logo | Logo 观察结束恢复原 publication；不伪造图像 alt |
| 8.2–8.13 | 原生登录错误、真实 modal、键盘关闭 help、实际 route focus、live status | 原生 HTML dialog 与 role=dialog 均属于真实 widget；缺必要控件仍 FAIL。有限操作不认证完整 WCAG AA |

浏览器 adapter 保持原断言，仅对实际异步状态作严格等待：指定控件 visible 最多 5 秒、HTML language 与选择一致最多 5 秒，publisher/公开页面完成标记对应真实响应。不将 loading 当 ready，不扩大为无限等待，不调整结果范围。

六个真实客户端 family 仍分别需要真实 OS/version 和可连接浏览器；本机 Chromium 仿真不能证明 Windows Edge/Chrome、Safari、iOS 或 Android。替代服务器位置需要真正配置变体。当前 helper 不提供虚构这些 fixture，不将它们计为 PASS。

工具校准 `tools/test_web_profile_preparation.py` 检查真实 HTTP 注册/login 次序、初次匿名登录、0600 输出、公开 receipt 无密码/session、注册失败不输出 profile、外部 origin 与 symlink 输出拒绝。该校准与原生 Go 产品上的 focused Chromium 回归均只是诊断；正式分数仍由节点单入口 `run.sh` 的完整冻结运行给出。

## Account isolation and real identity controls

The current diagnostic exposed additional fixture rules: Register/Forgot password/Reset password are actual links, so the provider profile binds their real accessible names. The after-login language case now uses a separately registered constituent. Each publication case registers its own account and uses the real administrator role-grant API before a genuine browser login; this preserves the shared seed administrator's existing language preference. Otherwise a preceding VI selection on the shared administrator made a subsequent EN draft appear unchanged at the VI public boundary. Account-ready is required before selecting language so an in-flight profile response cannot overwrite the selection.

Focused native regression retains three provider PASS observations separately from four final after-login/content publication/selected/history PASS observations (all publisher restoration PASS). These are diagnostic checks, never a merged full score; the formal frozen version must run again.
