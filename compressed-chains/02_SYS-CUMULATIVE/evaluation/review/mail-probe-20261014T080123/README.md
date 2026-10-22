# SYS 邮件外部观察与校准

`runtime/sys_mail_probe.py` 通过产品 HTTP、真实 City Mailpit 和受控 SMTP 协议端点产生 78 个细粒度检查。它不读取候选数据库或源码，不执行候选 shell。`draft-case-bindings.json` 只是条款绑定草案，不是认证结果，也没有修改正式配置。

执行入口：

```bash
docker build -t city311-sys02-mail-probe evaluation/runtime/mail-probe
python3 evaluation/runtime/sys_mail_probe.py --base-url "$BASE_URL" --context-json "$PRIVATE_CONTEXT" --output "$RECEIPT"
```

context 使用 runner 的固定 application/City Compose 参数。探针会重启当前 application，并短暂停止当前 City mail，因此应放在网络观察窗口结束后、长时组建立账户前执行。原始协议数据只保存回复码、单调时间、TLS/AUTH 状态和收件人哈希；不保存 AUTH 参数或邮件正文。

| 证据 | 实际结果 | 说明 |
| --- | --- | --- |
| `mail-final.json` | 78/78 PASS | EN/ES/VI × 3 通知、真实 SMTP、预览、净化、幂等、1s/5s 重试、终止和恢复 |
| `mail-adapted-registry.json` | 78/78 PASS | 加入允许 JSON 投影适配和动态凭据观察后的最新正例 |
| `bad-translation-early-retry-v2.json` | 校准 PASS | 临时产品副本错误 ES 主题 3 项被拒绝，421/451 提前重试均被拒绝 |
| `skip-starttls-v2.json` | 校准 PASS | 临时产品副本绕过 STARTTLS 被拒绝 |
| `skip-auth-v2.json` | 校准 PASS | 临时产品副本绕过 SMTP AUTH 被拒绝 |
| `smtp-observer-pooling.json` | 5/5 PASS | 真实连接验证明文/无认证被拒绝；同一 TLS 认证连接复用后仍观察新故障；容器清理成功 |
| `long-setup-fixed.json` | SETUP_ONLY | 7 项账户、重置与关联前置正常；正式 15 分钟/30 分钟/8 小时期限均未执行 |
| `long-setup-registry.json` | SETUP_ONLY | 加入私有 HTTP 观察后前置仍通过 |
| `dynamic-registry-live.json` | 0 个命中 | 23 份产品响应/日志观察、22 个动态凭据值；不等于所有不可见存储秘密均已验证 |
| `dynamic-registry-mail-live.json` | 0 个命中 | 最新邮件运行的 157 份产品 HTTP/日志观察、28 个动态凭据值 |

原始 `long-setup.json` 的关联前置失败已保留。原因是隔离 Keycloak 默认丢弃临时用户的未声明属性，生成的断言缺少必要角色/范围；产品拒绝正确。修复仅设置隔离 realm 的 `unmanagedAttributePolicy=ADMIN_EDIT` 并回读验证属性，不修改原始附件或产品要求。

故障注入只给拥有的 application 网络命名空间添加精确目的地址/端口的临时 DNAT 规则，流量转到拥有的协议端点。没有主机规则修改、共享 DNS alias 替换或对其他项目的控制。每次探针 `finally` 均检查规则与容器清理；清理失败属于 INFRA_ERROR。

尚不能由此认证的部分：16.12 缺译回退（原始三种模板均有全部语言，公共 API 无删除模板入口）；16.13 未知存储密码哈希；16.23 第一次尝试“立即”的单独延迟界限；16.26 SMTP 接受后数据库终态提交失败/进程崩溃；16.14/16.16/16.28 的全部角色组合；16.4 缺失字段反例。重试检查含真实协议失败时刻，容许 50ms 测量误差与 1.25s 调度开销，未缩短产品时钟。

16.28 未固定内部 JSON 成员名。受控适配支持 `delivery_id/id`（也支持 Location）、`delivery_key/key`、`delivery_state/state`、`attempts/attempt_count`、`terminal_outcome/outcome` 和 `recipients/to`；未知或冲突表示报告探针缺口，不把不支持的表示判为产品不合规。其允许变体由单元测试验证；尚未在第二个完整产品实现上运行。

现有凭据注册表将产品 origin 的 HTTP 原文放在 runner 私有目录（目录 0700、文件 0600），公共证据仅输出来源、位置与哈希。11.25(b)、12.11、17.8 只豁免唯一首次发行响应的精确字段；重复发行、其他字段、后续读取或日志仍会失败。session cookie 仅豁免 Set-Cookie 内的正常运输位置。短无效输入只在凭据命名 JSON 字段中精确匹配，以免把测试值 `1` 误认为普通业务字段泄密。已捕获请求的 SAML 编码断言和解码 XML 纳入扫描；未经过探针的服务器间身份令牌仍是观察边界。

这些正例和局部反例不能单独将整个邮件模块或 SYS 标为 active。最终认证必须与完整 observable、其他角色/安全检查、前置依赖和正式评测证据合并审计。
