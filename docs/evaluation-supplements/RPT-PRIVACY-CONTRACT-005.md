# RPT-PRIVACY-CONTRACT-005：删除与联系方式导出补充

补充 work order：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md` 第5.3–5.6、7.2–7.5、8.4–8.5条。DAG/case：`LATE-LATE-RPT-CONTACT-EXPORT` / `late-rpt-contact-export`、`LATE-LATE-RPT-ACCOUNT-DELETE` / `late-rpt-account-delete`、`LATE-LATE-RPT-SERVER-AUTHORITY` / `late-rpt-server-authority`。

## 公开操作

`POST /api/v1/staff/privacy/accounts/{account_id}/delete` 需要 `{confirmed:true}`。仅本人或平台管理员有权；匿名401、其他已登录用户403、没有确认422。账户 id 是原有不透明 id。重复确认返回已有终态，不产生新tombstone。

同一原有持久事务内：清除密码和密码hash、login identifier、全部旧session、password-reset token及当前profile的姓名、email、department/district、分类与语言；停用账户、撤销角色；保留原id、federation subject binding、业务记录和不可变审计；保存新随机tombstone及所关联的record/audit IDs。保留federation binding使现有验证callback的inactive-account检查拒绝重建已删除身份。

`GET .../{account_id}/profile` 返回当前profile；完成删除后返回无原始姓名/email/login identifier的匿名profile。`GET .../{account_id}/references` 返回 `{tombstone_id,record_ids,audit_ids,deletion_status:"completed"}`。两者同样需要本人或平台管理员；本人删除会立即失去session，因此后续需授权管理员读取。提交失败由原有事务回滚，公开返回503 `DELETION_FAILED`，不宣告部分完成。历史审计不被改写。

`GET /api/v1/staff/reports/contact-emails` 需要管理员或部门经理，CSV五列为 `email,display_name,primary_category,preferred_language,email_opt_out`。当前账户必须active、optout=false、在请求者当前scope内，并具有由原有经过签名验证的FED callback建立的 `sys.federated_identity.*` 绑定。仅email非空或旧profile显示verified_email不证明验证来源；这些local账户不进入导出。email是原有只读identity字段；FED callback更新它时重新验证provider claim。导出snapshot固定后才写真实审计。

## 未隐含扩展

work order 7.1仅约束受七年闭单规则治理的记录。当前继承模型没有closed_at、七年规则或指定关闭事件，RPT introduction明确City311-specific records之后引入。不能以fixture给任意账户/Compose record传closed_at，宣称产品具备七年retention。本补充没有伪造闭单或retention PASS；`late-rpt-retention` 保留实际适用性/夹具限制，直到明确哪种业务实体受该规则约束。

## 组件验证

`go test ./cmd/app -run '^TestRPT'` 包含确认前状态不变、真实删除后的session/reset credential撤销、profile匿名化、audit引用保留、不改写audit和未验证email拒绝。此为组件回归；真实完整evaluation与现场fixture观察单独报告。

## 删除身份key碰撞边界

删除保留内部actor key及原provider binding。除了原subject inactive检查，新增subject不得通过声称旧内部key对应email来覆盖tombstone；经过真实签名验证的另一个subject也必须401。继承`POST /api/v1/system/users`对同一已删除key的管理员重建返回409 CONFLICT。其他既有用户创建语义不改变。`TestRPTDeletedIdentityCannotBeOverwrittenByNewSignedSubject`执行真实HTTP Code/PKCE/JWKS、公开确认删除、新subject登录拒绝、管理员重建拒绝与原subject登录仍拒绝。
