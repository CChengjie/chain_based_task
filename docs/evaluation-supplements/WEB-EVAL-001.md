# WEB-EVAL-001：浏览器评测补充索引

来源：`specification-first/episodes/C311-REF-WEB/R/work-order.md`；目标：`08_WEB-CUMULATIVE`。以下是测试观察程序，不改写 workorder，也不以 reference 的旧中文页面替代新版要求。

- 视口使用 360、767、768、1023、1024、1920 CSS 像素，覆盖三个区间两端；没有新增产品时间 SLA。
- 语言严格检查 English、Spanish、Vietnamese；中文不替代 Spanish/Vietnamese。
- 登录、跨角色导航、编辑、发布需要真实账户和持久记录；缺夹具是 BLOCKED。前提完备但缺规范要求的控件，是 FAIL。
- 取消编辑保留输入，确认编辑恢复服务端保存值；语言切换分别观察 route、saved state、valid input 的关系。
- 发布前公共值不变，显式发布后显示新值，版本历史保留前后版本，rollback 回到立即前一版本。发布和账户语言夹具必须提供恢复操作。
- 自动可访问性只覆盖有限旅程。8.1 的完整 WCAG 2.2 AA 还需要人工与真实辅助技术审核，不能将标签或对比度通过等同完整 AA。
- 本地 Chromium、Playwright WebKit 或移动仿真不能证明真实 Windows、Safari、iOS、Android 客户端兼容。真实客户端与服务端结果夹具未满足时为 BLOCKED。
- 角色、selector、测试 ID、路由、动作是可审查的观察绑定，不是新增产品接口要求。不得修改期望以适配候选缺能力。
- 配置字段、字体、导航项与内容对象逐项拆断言；字段可见可操作只是部分范围，不证明其所有输入组合。

`tools/coverage90/late/web/README.md` 与示例 profile 定义夹具绑定方式。密码仅通过环境引用，结果不输出页面全文、密码或 session。

全量 native case 索引由 `generate.py` 维护在本文下表。源节点用 `08_WEB-CUMULATIVE::<locator>` 表示稳定关联；正式 DAG ID 由累计 builder 生成，case 与 assertion ID 保持一致。

Native 直接关联 **76/98** 定位点。其余 continuing/delivery/execution 要求须由累计原生断言准确绑定；不靠重复 shell smoke 填补。可执行定义关联率与实际执行率、产品通过率分开报告。

<!-- GENERATED WEB CASE INDEX -->

| Source locator / DAG binding | Case | Assertion | Contract | Expected observation |
| --- | --- | --- | --- | --- |
| 08_WEB-CUMULATIVE::3.1, 08_WEB-CUMULATIVE::3.4, 08_WEB-CUMULATIVE::10.2 | late-web-shell | late.web.shell | Invariant | shell; {} |
| 08_WEB-CUMULATIVE::3.2, 08_WEB-CUMULATIVE::3.3, 08_WEB-CUMULATIVE::3.3[Mobile] | late-web-viewport-360 | late.web.viewport-360 | Invariant | responsive; {"width": 360} |
| 08_WEB-CUMULATIVE::3.2, 08_WEB-CUMULATIVE::3.3, 08_WEB-CUMULATIVE::3.3[Mobile] | late-web-viewport-767 | late.web.viewport-767 | Invariant | responsive; {"width": 767} |
| 08_WEB-CUMULATIVE::3.2, 08_WEB-CUMULATIVE::3.3, 08_WEB-CUMULATIVE::3.3[Tablet] | late-web-viewport-768 | late.web.viewport-768 | Invariant | responsive; {"width": 768} |
| 08_WEB-CUMULATIVE::3.2, 08_WEB-CUMULATIVE::3.3, 08_WEB-CUMULATIVE::3.3[Tablet] | late-web-viewport-1023 | late.web.viewport-1023 | Invariant | responsive; {"width": 1023} |
| 08_WEB-CUMULATIVE::3.2, 08_WEB-CUMULATIVE::3.3, 08_WEB-CUMULATIVE::3.3[Desktop] | late-web-viewport-1024 | late.web.viewport-1024 | Invariant | responsive; {"width": 1024} |
| 08_WEB-CUMULATIVE::3.2, 08_WEB-CUMULATIVE::3.3, 08_WEB-CUMULATIVE::3.3[Desktop] | late-web-viewport-1920 | late.web.viewport-1920 | Invariant | responsive; {"width": 1920} |
| 08_WEB-CUMULATIVE::3.6, 08_WEB-CUMULATIVE::3.6[Microsoft Edge on Windows 10 or later], 08_WEB-CUMULATIVE::3.7 | late-web-client-edge | late.web.client-edge | Relational | browser_family; {"family": "edge"} |
| 08_WEB-CUMULATIVE::3.6, 08_WEB-CUMULATIVE::3.6[Google Chrome on Windows 10 or later], 08_WEB-CUMULATIVE::3.7 | late-web-client-chrome | late.web.client-chrome | Relational | browser_family; {"family": "chrome"} |
| 08_WEB-CUMULATIVE::3.6, 08_WEB-CUMULATIVE::3.6[Firefox on Windows 10 or macOS 13 or later], 08_WEB-CUMULATIVE::3.7 | late-web-client-firefox | late.web.client-firefox | Relational | browser_family; {"family": "firefox"} |
| 08_WEB-CUMULATIVE::3.6, 08_WEB-CUMULATIVE::3.6[Safari on macOS 13 or later], 08_WEB-CUMULATIVE::3.7 | late-web-client-safari | late.web.client-safari | Relational | browser_family; {"family": "safari"} |
| 08_WEB-CUMULATIVE::3.6, 08_WEB-CUMULATIVE::3.6[Safari on iOS or iPadOS], 08_WEB-CUMULATIVE::3.7 | late-web-client-ios-safari | late.web.client-ios-safari | Relational | browser_family; {"family": "ios-safari"} |
| 08_WEB-CUMULATIVE::3.6, 08_WEB-CUMULATIVE::3.6[Chrome on Android], 08_WEB-CUMULATIVE::3.7 | late-web-client-android-chrome | late.web.client-android-chrome | Relational | browser_family; {"family": "android-chrome"} |
| 08_WEB-CUMULATIVE::3.5 | late-web-server-configuration | late.web.server-configuration | Invariant | server_configuration; {} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-home | late.web.public-nav-home | Invariant | navigation; {"name": "Home", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-service-catalogue | late.web.public-nav-service-catalogue | Invariant | navigation; {"name": "Service Catalogue", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-submit-a-request | late.web.public-nav-submit-a-request | Invariant | navigation; {"name": "Submit a request", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-check-request-status | late.web.public-nav-check-request-status | Invariant | navigation; {"name": "Check request status", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-help | late.web.public-nav-help | Invariant | navigation; {"name": "Help", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-language-selection | late.web.public-nav-language-selection | Invariant | navigation; {"name": "language selection", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-sign-in | late.web.public-nav-sign-in | Invariant | navigation; {"name": "Sign in", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-register | late.web.public-nav-register | Invariant | navigation; {"name": "Register", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-forgot-password | late.web.public-nav-forgot-password | Invariant | navigation; {"name": "Forgot password", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-reset-password | late.web.public-nav-reset-password | Invariant | navigation; {"name": "Reset password", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-account | late.web.public-nav-account | Invariant | navigation; {"name": "Account", "role": "public"} |
| 08_WEB-CUMULATIVE::4.1 | late-web-public-nav-my-requests | late.web.public-nav-my-requests | Invariant | navigation; {"name": "My requests", "role": "public"} |
| 08_WEB-CUMULATIVE::4.2 | late-web-staff-nav-requests | late.web.staff-nav-requests | Invariant | navigation; {"name": "Requests", "role": "staff"} |
| 08_WEB-CUMULATIVE::4.2 | late-web-staff-nav-constituents | late.web.staff-nav-constituents | Invariant | navigation; {"name": "Constituents", "role": "staff"} |
| 08_WEB-CUMULATIVE::4.2 | late-web-staff-nav-workflows | late.web.staff-nav-workflows | Invariant | navigation; {"name": "Workflows", "role": "staff"} |
| 08_WEB-CUMULATIVE::4.2 | late-web-staff-nav-reports | late.web.staff-nav-reports | Invariant | navigation; {"name": "Reports", "role": "staff"} |
| 08_WEB-CUMULATIVE::4.2 | late-web-staff-nav-administration | late.web.staff-nav-administration | Invariant | navigation; {"name": "Administration", "role": "staff"} |
| 08_WEB-CUMULATIVE::4.3 | late-web-refresh-session | late.web.refresh-session | Relational | refresh; {"outcome": "session"} |
| 08_WEB-CUMULATIVE::4.4 | late-web-refresh-route | late.web.refresh-route | Relational | refresh; {"outcome": "route"} |
| 08_WEB-CUMULATIVE::4.5 | late-web-refresh-state | late.web.refresh-state | Relational | refresh; {"outcome": "state"} |
| 08_WEB-CUMULATIVE::4.6 | late-web-unsaved-warn | late.web.unsaved-warn | Relational | unsaved; {"outcome": "warn"} |
| 08_WEB-CUMULATIVE::4.7 | late-web-unsaved-cancel | late.web.unsaved-cancel | Relational | unsaved; {"outcome": "cancel"} |
| 08_WEB-CUMULATIVE::4.8 | late-web-unsaved-confirm | late.web.unsaved-confirm | Relational | unsaved; {"outcome": "confirm"} |
| 08_WEB-CUMULATIVE::4.9 | late-web-route-denied | late.web.route-denied | Invariant | route_outcome; {"outcome": "denied"} |
| 08_WEB-CUMULATIVE::4.10 | late-web-route-deleted | late.web.route-deleted | Invariant | route_outcome; {"outcome": "deleted"} |
| 08_WEB-CUMULATIVE::5.1 | late-web-provider-staff-oidc | late.web.provider-staff-oidc | Invariant | login_providers; {"role": "staff", "provider": "OIDC"} |
| 08_WEB-CUMULATIVE::5.1 | late-web-provider-staff-saml | late.web.provider-staff-saml | Invariant | login_providers; {"role": "staff", "provider": "SAML"} |
| 08_WEB-CUMULATIVE::5.2 | late-web-provider-constituent-oidc | late.web.provider-constituent-oidc | Invariant | login_providers; {"role": "constituent", "provider": "OIDC"} |
| 08_WEB-CUMULATIVE::5.2 | late-web-provider-constituent-sign-in | late.web.provider-constituent-sign-in | Invariant | login_providers; {"role": "constituent", "provider": "Sign in"} |
| 08_WEB-CUMULATIVE::5.2 | late-web-provider-constituent-register | late.web.provider-constituent-register | Invariant | login_providers; {"role": "constituent", "provider": "Register"} |
| 08_WEB-CUMULATIVE::5.2 | late-web-provider-constituent-forgot-password | late.web.provider-constituent-forgot-password | Invariant | login_providers; {"role": "constituent", "provider": "Forgot password"} |
| 08_WEB-CUMULATIVE::5.2 | late-web-provider-constituent-reset-password | late.web.provider-constituent-reset-password | Invariant | login_providers; {"role": "constituent", "provider": "Reset password"} |
| 08_WEB-CUMULATIVE::5.3 | late-web-idp-failure | late.web.idp-failure | Invariant | idp_failure; {} |
| 08_WEB-CUMULATIVE::5.4 | late-web-language-en | late.web.language-en | Invariant | language; {"outcome": "select", "language": "en"} |
| 08_WEB-CUMULATIVE::5.4 | late-web-language-es | late.web.language-es | Invariant | language; {"outcome": "select", "language": "es"} |
| 08_WEB-CUMULATIVE::5.4 | late-web-language-vi | late.web.language-vi | Invariant | language; {"outcome": "select", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.5 | late-web-language-default | late.web.language-default | Invariant | language; {"outcome": "default", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.6 | late-web-language-before-login | late.web.language-before-login | Invariant | language; {"outcome": "before-login", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.7 | late-web-language-after-login | late.web.language-after-login | Invariant | language; {"outcome": "after-login", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.8 | late-web-language-session | late.web.language-session | Relational | language; {"outcome": "session", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.9 | late-web-language-account | late.web.language-account | Relational | language; {"outcome": "account", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.10 | late-web-language-preserve | late.web.language-preserve | Relational | language; {"outcome": "preserve", "language": "vi"} |
| 08_WEB-CUMULATIVE::5.11 | late-web-language-fallback | late.web.language-fallback | Invariant | language; {"outcome": "fallback", "language": "vi"} |
| 08_WEB-CUMULATIVE::6.1 | late-web-view-workflow-definitions | late.web.view-workflow-definitions | Invariant | platform; {"name": "workflow definitions", "role": "staff"} |
| 08_WEB-CUMULATIVE::6.1 | late-web-view-execution-history | late.web.view-execution-history | Invariant | platform; {"name": "execution history", "role": "staff"} |
| 08_WEB-CUMULATIVE::6.2 | late-web-view-report-catalogue | late.web.view-report-catalogue | Invariant | platform; {"name": "report catalogue", "role": "staff"} |
| 08_WEB-CUMULATIVE::6.2 | late-web-view-report-builder | late.web.view-report-builder | Invariant | platform; {"name": "report builder", "role": "staff"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-branding | late.web.admin-branding | Invariant | platform; {"name": "branding", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-content | late.web.admin-content | Invariant | platform; {"name": "content", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-help | late.web.admin-help | Invariant | platform; {"name": "help", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-category | late.web.admin-category | Invariant | platform; {"name": "category", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-custom-field | late.web.admin-custom-field | Invariant | platform; {"name": "custom-field", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-identity | late.web.admin-identity | Invariant | platform; {"name": "identity", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.3 | late-web-admin-integration | late.web.admin-integration | Invariant | platform; {"name": "integration", "role": "admin"} |
| 08_WEB-CUMULATIVE::6.4 | late-web-help-retain | late.web.help-retain | Relational | help; {"outcome": "retain"} |
| 08_WEB-CUMULATIVE::6.5 | late-web-help-focus | late.web.help-focus | Relational | help; {"outcome": "focus"} |
| 08_WEB-CUMULATIVE::6.6 | late-web-unavailable | late.web.unavailable | Invariant | unavailable; {} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-organisation-name | late.web.branding-organisation-name | Invariant | branding_field; {"field": "organisation name"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-logo | late.web.branding-logo | Invariant | branding_field; {"field": "logo"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-favicon | late.web.branding-favicon | Invariant | branding_field; {"field": "favicon"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-portal-wallpaper | late.web.branding-portal-wallpaper | Invariant | branding_field; {"field": "portal wallpaper"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-login-header | late.web.branding-login-header | Invariant | branding_field; {"field": "login header"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-public-header-text | late.web.branding-public-header-text | Invariant | branding_field; {"field": "public header text"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-public-footer-text | late.web.branding-public-footer-text | Invariant | branding_field; {"field": "public footer text"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-primary-colour | late.web.branding-primary-colour | Invariant | branding_field; {"field": "primary colour"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-accent-colour | late.web.branding-accent-colour | Invariant | branding_field; {"field": "accent colour"} |
| 08_WEB-CUMULATIVE::7.1 | late-web-branding-font-family | late.web.branding-font-family | Invariant | branding_field; {"field": "font family"} |
| 08_WEB-CUMULATIVE::7.2 | late-web-font-system-sans | late.web.font-system-sans | Invariant | font_catalogue; {"font": "System Sans"} |
| 08_WEB-CUMULATIVE::7.2 | late-web-font-inter | late.web.font-inter | Invariant | font_catalogue; {"font": "Inter"} |
| 08_WEB-CUMULATIVE::7.2 | late-web-font-source-sans-3 | late.web.font-source-sans-3 | Invariant | font_catalogue; {"font": "Source Sans 3"} |
| 08_WEB-CUMULATIVE::7.3, 08_WEB-CUMULATIVE::7.3(a) | late-web-brand-preview | late.web.brand-preview | Relational | publication; {"kind": "branding", "outcome": "preview"} |
| 08_WEB-CUMULATIVE::7.3, 08_WEB-CUMULATIVE::7.3(b) | late-web-brand-publication | late.web.brand-publication | Relational | publication; {"kind": "branding", "outcome": "publication"} |
| 08_WEB-CUMULATIVE::7.3, 08_WEB-CUMULATIVE::7.3(c) | late-web-brand-history | late.web.brand-history | Relational | publication; {"kind": "branding", "outcome": "history"} |
| 08_WEB-CUMULATIVE::7.3, 08_WEB-CUMULATIVE::7.3(d) | late-web-brand-rollback | late.web.brand-rollback | Relational | publication; {"kind": "branding", "outcome": "rollback"} |
| 08_WEB-CUMULATIVE::7.4 | late-web-brand-preview-360 | late.web.brand-preview-360 | Invariant | brand_preview; {"width": 360} |
| 08_WEB-CUMULATIVE::7.4 | late-web-brand-preview-768 | late.web.brand-preview-768 | Invariant | brand_preview; {"width": 768} |
| 08_WEB-CUMULATIVE::7.4 | late-web-brand-preview-1024 | late.web.brand-preview-1024 | Invariant | brand_preview; {"width": 1024} |
| 08_WEB-CUMULATIVE::7.5 | late-web-logo-alt | late.web.logo-alt | Invariant | logo_alt; {} |
| 08_WEB-CUMULATIVE::7.6 | late-web-brand-contrast | late.web.brand-contrast | Invariant | contrast; {} |
| 08_WEB-CUMULATIVE::7.7 | late-web-content-home | late.web.content-home | Invariant | content; {"name": "Home"} |
| 08_WEB-CUMULATIVE::7.7 | late-web-content-service-catalogue | late.web.content-service-catalogue | Invariant | content; {"name": "Service Catalogue"} |
| 08_WEB-CUMULATIVE::7.7 | late-web-content-help | late.web.content-help | Invariant | content; {"name": "Help"} |
| 08_WEB-CUMULATIVE::7.7 | late-web-content-footer | late.web.content-footer | Invariant | content; {"name": "Footer"} |
| 08_WEB-CUMULATIVE::7.7 | late-web-content-terms | late.web.content-terms | Invariant | content; {"name": "Terms"} |
| 08_WEB-CUMULATIVE::7.8, 08_WEB-CUMULATIVE::7.8(a) | late-web-content-draft | late.web.content-draft | Relational | publication; {"kind": "content", "outcome": "draft"} |
| 08_WEB-CUMULATIVE::7.8, 08_WEB-CUMULATIVE::7.8(b) | late-web-content-preview | late.web.content-preview | Relational | publication; {"kind": "content", "outcome": "preview"} |
| 08_WEB-CUMULATIVE::7.8, 08_WEB-CUMULATIVE::7.8(c) | late-web-content-publication | late.web.content-publication | Relational | publication; {"kind": "content", "outcome": "publication"} |
| 08_WEB-CUMULATIVE::7.8, 08_WEB-CUMULATIVE::7.8(d) | late-web-content-history | late.web.content-history | Relational | publication; {"kind": "content", "outcome": "history"} |
| 08_WEB-CUMULATIVE::7.8, 08_WEB-CUMULATIVE::7.8(e) | late-web-content-rollback | late.web.content-rollback | Relational | publication; {"kind": "content", "outcome": "rollback"} |
| 08_WEB-CUMULATIVE::7.8, 08_WEB-CUMULATIVE::7.8(f) | late-web-content-selected | late.web.content-selected | Relational | publication; {"kind": "content", "outcome": "selected"} |
| 08_WEB-CUMULATIVE::8.1 | late-web-login-aa | late.web.login-aa | Invariant | accessibility; {"check": "login_aa"} |
| 08_WEB-CUMULATIVE::8.2 | late-web-keyboard | late.web.keyboard | Invariant | accessibility; {"check": "keyboard"} |
| 08_WEB-CUMULATIVE::8.3 | late-web-focus-visible | late.web.focus-visible | Invariant | accessibility; {"check": "focus_visible"} |
| 08_WEB-CUMULATIVE::8.4 | late-web-labels | late.web.labels | Invariant | accessibility; {"check": "labels"} |
| 08_WEB-CUMULATIVE::8.5 | late-web-error-association | late.web.error-association | Invariant | accessibility; {"check": "error_association"} |
| 08_WEB-CUMULATIVE::8.6 | late-web-error-summary | late.web.error-summary | Invariant | accessibility; {"check": "error_summary"} |
| 08_WEB-CUMULATIVE::8.7 | late-web-live-status | late.web.live-status | Invariant | accessibility; {"check": "live_status"} |
| 08_WEB-CUMULATIVE::8.8 | late-web-modal-focus | late.web.modal-focus | Invariant | accessibility; {"check": "modal_focus"} |
| 08_WEB-CUMULATIVE::8.9 | late-web-modal-trap | late.web.modal-trap | Invariant | accessibility; {"check": "modal_trap"} |
| 08_WEB-CUMULATIVE::8.10 | late-web-modal-return | late.web.modal-return | Invariant | accessibility; {"check": "modal_return"} |
| 08_WEB-CUMULATIVE::8.11 | late-web-route-focus | late.web.route-focus | Invariant | accessibility; {"check": "route_focus"} |
| 08_WEB-CUMULATIVE::8.12 | late-web-widgets | late.web.widgets | Invariant | accessibility; {"check": "widgets"} |
| 08_WEB-CUMULATIVE::8.13 | late-web-primary-actions | late.web.primary-actions | Invariant | accessibility; {"check": "primary_actions"} |
| 08_WEB-CUMULATIVE::10.3 | late-web-health | late.web.health | Invariant | .status=="ok" and .database=="ok" |
