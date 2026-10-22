# v7 publication 与联邦退出认证提案

9 项 publication 与 1 项 federated signout 已通过严格证据校验。提案分别位于 `publication.json`、`signout.json`，未修改共享 projection；是否设为 active 由父任务合并后统一校验。

- Publication：a / b1 / b2 三组共 36 个变体，5 个合规正例 PASS、31 个错误反例 DETECTED。72 份 initial/lifecycle receipt 校验当前产品、完整 evaluator、受控变更与执行清理来源。
- Identity：15 个变体，5 个正例 PASS、10 个反例 DETECTED。11 份 matrix receipt 经来源验证；退出提案使用旧 cookie 重放的两种核心错误，明确覆盖 OIDC 与 SAML。其余 4 组是外部身份诊断，不被冒用为完整身份协议认证。
- 所有变体清理成功且 evaluator 源码未变，两个本任务 driver 已退出；未发现本次 publication / identity 校准容器、网络、数据卷残留。
- 9+1 语义审查无 pending / rejected。有效前置仅 `SYS-PUBLICATION-COMMIT → SYS-PUBLICATION-HISTORY / SYS-PUBLICATION-ROLLBACK`，均包含在同一 9 项提案中，没有外部未认证前置。

正例评分来源是 v7 快速集成运行 `review/integrated-quick-v7-20261014/20261014130941-76974-2721826628-candidate/assertions.jsonl`。

`SYS-OIDC-FLOW` 继续明确排除：尚缺独立 City 授权码兑换与匹配 PKCE verifier 的观察。此处也不证明真实 15 分钟、30 分钟、1 小时、8 小时期限；这些提案不代表整个 02 work-order 已完成。

完整数量、来源、清理状态、前置闭包和提案哈希见 `validation.json`；两个 certifier 日志保存于本目录。
