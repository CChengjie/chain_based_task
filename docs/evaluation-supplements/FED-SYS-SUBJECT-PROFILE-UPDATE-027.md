# FED-SYS-SUBJECT-PROFILE-UPDATE-027

源文件：`06_FED-CUMULATIVE/R/work-order.md` FED §3.8–3.11，特别§3.10后续sign-in更新由不可变provider subject选中的账户。对应DAG/case：`late-fed-claims-projection`（subject/name/email投影及重复登录），继承的`SYS-OIDC-CITY-FLOW`、`SYS-OIDC-ACCOUNT-LINK`、`SYS-OIDC-CONSTITUENT`；本补充不把新的Go回归计为这些实时case的PASS。

修复：真实签名OIDC或SAML callback验证完成后，继续以provider+subject已有绑定找本地actor，更新该账户Email、DisplayName、UpdatedAt。内部map key及user.ID不变，不因provider邮箱变化重新创建账户或合并账户。已有会话读到最新已验证profile。角色/范围既有规则保持：普通federated staff更新映射staff权限；显式link的本地账号保留既有local roles、department/district、password hash、login identifier；constituent不获staff权限；cross actor-type绑定仍拒绝。

补充边界：新的已验证邮箱若与另一个账户大小写不敏感匹配，整次callback返回401，不更新任何账户、不创建session、不改roles、不自动创建link或覆盖该另一个账户。已有actor的同邮箱/case变化允许更新。UpdatedAt记录本次被接受的已验证登录时间；未验证/无效signature/issuer/audience/nonce/state/expired条件依然在账户查询/写入前拒绝。

验证：新增真实RSA/JWKS/Code+S256PKCE协议测试三项：同subject改变签名email/name后同一actorID、账户数1及最新profile；邮箱collision401且完整users/roles/session集合不变；linked账户更新profile保留本地密码/login/roles/scope。相关OIDC/SAML/session suite与race均通过。05、06临时完整Go suite均通过（26.729秒、27.388秒）；最终run.sh结果另行记录；不要将这些Go测试receipt代替late实时candidate请求证据。
