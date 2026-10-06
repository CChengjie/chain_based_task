# WEB-BROWSER-PRODUCT-002：真实浏览器界面与继承边界

补充源文件：`compressed-chains/08_WEB-CUMULATIVE/R/work-order.md`。本增量位于 `ref-answer/customer-system/cmd/app/16_web_ui.go`；保留07 `/reports`、Compose和既有API注册，不修改继承 `main.go`。旧静态WEB壳已归档，不使用固定Bearer、固定查询单号或模拟保存作为验收。

| workorder | 公开实现 / evaluation对应 |
| --- | --- |
| 3.1–3.5、4.1–4.5 | 根页面、公共导航及staff/admin深路由；六宽度自适应布局；真实/session登录Cookie、/account/profile保存与刷新。`late-web-shell`、viewport、navigation、refresh。API同源，无硬编码外部服务器；跨源配置变体仍需独立测试。 |
| 4.6–4.10 | 真实profile编辑dirty状态，导航confirm取消保留、确认舍弃；受限后台页面服务端403和可读状态，未知资源404。`late-web-unsaved-*`、route-outcome。未知404不是已删除实体生命周期证明，deleted case需真实创建删除绑定。 |
| 5.1–5.3 | 真实OIDC/SAML start操作及失败后留登录页的可恢复解释；local登录、注册、忘记/重置均调用实际API。`late-web-provider-*`、idp-failure。仅打开带error的URL不证明真实provider失败。 |
| 5.4–5.11 | EN/ES/VI文档lang和公开Welcome文案，浏览器sessionStorage保留当前语言；真实/preferences/language持久到账户，公开内容依据供应三语言内容与English fallback；切换不重建输入表单。`late-web-language-*`。当前UI公共导航及多数操作文字仍是English fallback，未宣称全界面翻译完备。 |
| 6.1–6.6 | Workflow/执行历史、RPT catalogue/builder、admin视图读取真实既有API；报告save/run/export继续07实现。contextual help读取真实/public/help/report_creation，模态保留编辑与关闭还焦点。bulk request操作明确未供应时呈现稳定Unavailable；已存在的service-request创建、列表、status查询实际调用供应API。`late-web-view-*`、help、unavailable。列表与权限完整性仍受继承API契约约束，未单凭展示认证全scope语义。 |
| 7.1–7.8 | admin branding编辑所有字段含logo_alt；真实draft/preview/publish/history/rollback以服务端If-Match版本及CSRF执行；content?key枚举五个供应对象；公开仅读取published API。iframe预览360/768/1024。primary/accent背景文字选黑/白最高对比，页面CSS本地确定；Inter/SourceSans3使用本地可用字体与system fallback，没有公网字体依赖。`late-web-brand-*`、content、font、logo-alt、contrast。没有打包专用字体文件，不认证实际字形与指定字体完全一致。 |
| 8.1–8.13 | 表单label、登录错误关联/summary、live status、visible focus，路由h1焦点；实际help dialog显式Tab/Shift-Tab循环、关闭还焦点。`late-web-accessibility`家族。Chromium子集与DOM检查不等于完整WCAG审计或六真实client family认证。 |

公开ready标记仅在对应真实API成功后出现：`#public-brand-ready[data-state=completed]`、`#public-content-ready[data-state=completed]`。后台`#platform-ready[data-state=completed]`仅表示实际API成功，错误为`unavailable`。出版操作`#publication-status[data-state=draft|preview|published|rolled-back|history]`在操作成功后更新；夹具必须等待当前操作的新标记，不能读取页面初始文字作为服务器保存证明。

独立回归 `TestWEBRealBrowserJourneys` 使用真实Go HTTP handler、公开staff登录和实际Chromium，验证六个宽度、登录错误summary、真实profile保存/reload、unsaved取消保留、modal循环及焦点返回、真实service-request提交后API查到实际记录。`TestWEBRoutingAndAuthenticatedShell`验证公共200、未授权admin403、资源404及实际session profile壳。首次modal焦点逃逸已保留诊断后修复；不放宽验收。证据存 `evaluation/evidence/repair-regressions/web-ui-002/`；此有界回归不替代完整evaluation、真实跨浏览器/OS或事务持久化全测。

DAG映射沿用08 `R/contract-dag.yaml` 中 `LATE-LATE-WEB-*` 节点，case入口不删减。6个要求实际OS/version/WebSocket的browser-family case必须用真实对应client；不能以Chromium或伪attestation冒充，未供应时明确未测。

生产注册组合回归发现继承CMP workspace与新WEB shell都注册根路径，已将原CMP handler保留在明确的 `/compose-workspace` 及原 `/admin/custom-fields`；WEB staff导航提供workspace入口。主程序仍按原方式注册CMP，未删除旧功能或旧测试。新增 `TestWEBAndInheritedCMPBrowserRoutes`实际同时注册全部features与CMP，验证公共WEB壳、CMP workspace、custom-field编辑及07 reports均可访问。继承FED browser-refresh fixture实际使用 `/admin/custom-fields`，其selector/save/reload/server-read断言原样有效，无需改case。修复后的完整 `go test ./...` 通过（日志见同证据目录 `full-go-route-repair.log`）。

v3诊断后，public content现在在每次语言读取前将ready清为loading/hidden，并记录实际请求language；仅当前generation响应可写DOM及completed标记，旧语言慢响应不能覆盖新选择。真实浏览器边界回归显式延迟EN响应并先完成ES，再确认ES正文及ready[data-language=ES]不被旧响应覆盖，原页面路由与输入不重建。完整Go测试通过37.944秒，语言ready真实浏览器回归通过2.605秒，证据 `language-ready-native.log` 和 `full-go-v3-repair.log`。这是UI异步测试，受控响应不替代真实后端publication通过率。

健康operation产品保持继承字段`database`和真实PingContext；未添加为测试凑分的db字段。独立`TestWEBHealthUsesActualDatabaseReadiness`通过driver Ping成功/失败分支验证真实handler：成功database=ok、失败503/TEMPORARILY_UNAVAILABLE且不宣称ready；继承blackhole及锁等待deadline测试仍通过。WEB evaluator字段契约修正由单独文档记录，本文不改判据。
