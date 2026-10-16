已交付至 `B/customer-system/`，规范输入保持原样。

- [启动与交付说明](B/customer-system/DELIVERY-NOTES.md)
- [446 条需求对照表](B/customer-system/docs/requirements.md)
- [最终审查与验证范围](B/customer-system/docs/review.md)

真实验证：22 个 Go 测试、竞态检测、`go vet`、Docker 构建，以及真实 OIDC/SAML、STARTTLS 邮件、权限、附件、导出、停服恢复和容器重建检查通过。本次测试资源已清理，证据保留于 `evidence/`。

剩余限制：SMTP 接受后、数据库提交前的进程崩溃窗口无法保证不重复投递；密码学负向样本未穷举；集成轮换管理产品凭据，不修改 City 上游密码。