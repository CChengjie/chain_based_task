# WEB-LOGO-PUBLICATION-005

补充源文件：`compressed-chains/08_WEB-CUMULATIVE/R/work-order.md` 7.1、7.3、7.5；继承 SYS 的品牌 draft/preview/publish/history/rollback 契约。

对应 evaluation DAG：`LATE-LATE-WEB-LOGO-ALT`；case `late-web-logo-alt`。相关关系检查为 `late-web-brand-preview`、`late-web-brand-publication`、`late-web-brand-history`、`late-web-brand-rollback`。

`PATCH /api/v1/admin/branding` 接受非空字符串 `logo_alt`。它与 logo 保存在同一版本的 draft 中，只有明确 publish 才影响公开品牌；preview 读取 draft，history 与 rollback 读取对应已发布版本，重启后保持两者各自状态。非管理员不能修改该字段，空值或非字符串以现有验证错误返回，失败不会推进版本。

继承种子未声明 alternative text 时不自动插入默认字段，以保持既有精确 JSON 契约。WEB UI 的 logo 必须使用已发布版本中的管理员文本，不能把 fixture 中的期望值直接渲染为产品结果。

组件回归：`go test ./cmd/app -run TestWEBLogoAlternativeTextFollowsPublication -count=1`，验证无发布时不可见、两次发布、回滚对应文本、持久化恢复和非管理员拒绝。组件结果不是完整 evaluation 分数；实际渲染由真实浏览器 case 验证。
