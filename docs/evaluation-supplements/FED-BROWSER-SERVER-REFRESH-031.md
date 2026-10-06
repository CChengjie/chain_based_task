# FED-BROWSER-SERVER-REFRESH-031

来源：`compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 4.1、5.5；继承 CMP custom field 的公开管理接口。Case `late-fed-browser-refresh`，DAG `LATE-LATE-FED-BROWSER-REFRESH`。

既有 CMP workspace 的 custom field 保存此前只添加当前页面DOM，刷新并不重新读取服务器；写入也没有真实session CSRF。现在一般产品UI通过 `GET /api/v1/session` 获取当前CSRF，向 `POST /api/v1/admin/custom-fields` 保存完整定义；加载/保存后/刷新均从 `GET /api/v1/admin/custom-fields` 渲染实际服务器字段。module选择器从真实namespace/module公共目录加载，供用户选择所属module，不识别case编号，不使用localStorage缓存当作持久化。

入口 `/admin/custom-fields` 映射到既有 workspace 的 fields view，普通workspace导航同样使用真实API加载与保存。字段行以DOM textContent显示，避免将用户字段名称当HTML执行。保存成功状态只在实际成功响应并完成服务器读取后出现。

判断方式：Relational + Invariant。实际headless浏览器选择真实module，填写随机字段名、点击保存；必须观察到成功POST响应，取得可见字段；随后真实reload，显示值与保存前及已提交期望一致。适配器还独立读取实际服务器列表，必须存在唯一对应field_key且type一致，因此单靠重建DOM或localStorage不能通过。

依赖：真实Node+Playwright+Chromium。默认使用已安装的playwright及对应浏览器；如desktop workspace模块与已安装浏览器版本不同，可显式提供运行时 `PLAYWRIGHT_MODULE_PATH`（真实Playwright包目录）与 `PLAYWRIGHT_CHROMIUM_EXECUTABLE`（真实已安装headless Chromium可执行文件）。未配置/不可执行的浏览器保持BLOCKED，不填PASS receipt、不下载浏览器、不在产品UI暴露这些运行参数。

本机验证使用desktop workspace Playwright包和已安装Chromium headless1223。真实产品HTTP server启用DATA CSRF与request ID中间件；浏览器真实POST201、reload GET200后恢复字段，另一个独立HTTP客户端确认服务器存储。反向边界：浏览器成功保存/显示但服务器验证索引故意指向不存在字段时，必须FAIL，不能因页面显示正确通过。

范围限制：这一case证明当前custom field保存的浏览器刷新行为，不认证所有产品编辑界面或application-only restart；后者保留其独立case。最终分数以完整evaluation运行证据为准。


Durable regression evidence: `compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/repair-regressions/v15-027-034/031-real-browser-regression.log`; source checksums are recorded alongside it. Full run.sh measurement remains separate.
