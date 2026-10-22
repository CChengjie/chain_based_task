# 25 个非配置候选的语义审计

本报告不认证 Contract。审计范围固定为 25 个候选；其中 24 个保留为待新执行证据认证的候选，SYS-OIDC-FLOW 继续 partial。全量 runner 成功、当前源码绑定的正反例和前置闭包仍缺一不可。

新增修复前回归有 5 个失败子场景；修复后 38 个 owned 工具测试通过。5 个新增 Go 错误变体均完成 Docker 编译，尚未作最终运行校准。旧评测/旧校准记录均未重写。

| Contract | 语义审查说明 |
|---|---|
| CURRENT-BASE-VERSION-B | Default/overridden image build identities; this node does not claim the whole version-command protocol. |
| CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION | Default build identity is observed by an isolated default image build, with wrong-default mutation. |
| CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS | All exact EN/ES/VI status values, labels and fallback languages; duplicate members and wrong labels rejected. |
| CURRENT-OPS-CORRELATION | Legacy owned assertions cover one-character input; semantic matrix covers full allowed alphabet, maximum length, absence, invalid character and overlength on success/error paths. |
| CURRENT-OPS-SHUTDOWN-FINAL | Finishing and persistently blocked in-flight requests, new-connection refusal, bounded exit; delayed-exit mutant. No long-lifetime claim. |
| CURRENT-PROD-LANGUAGE-PREFERENCES | All supported language selections and browser-observed cookie state/attributes, plus legacy assertions. |
| CURRENT-PROD-MISSING-LANGUAGE | Anonymous and authenticated missing-language error representation plus owned legacy cases. |
| CURRENT-PROD-UNKNOWN-HELP | Unknown key status/error/message/retryable checked; whole help content matrix is a separate obligation. |
| CURRENT-PROD-UNSUPPORTED-LANGUAGE | Unsupported and lowercase language rejected with prescribed validation representation. |
| CURRENT-PROD-VOCABULARIES | All eight vocabularies, exact ordered values for three languages and normative fields. |
| SYS-ACCOUNT-LANGUAGE | Every supported language persisted through independent authenticated account profile; legacy and new assertion set considered together. |
| SYS-ATTACHMENT-TOKEN-OWNERSHIP | Anonymous bearer, authenticated bearer, owner/nonowner/no-session before and after restart; candidate-declared same-origin receipt adapter. One-hour expiry excluded from this node. |
| SYS-BRANDING-FONTS | All three allowed fonts and invalid-font unchanged snapshot. |
| SYS-FEDERATED-SIGNOUT | Fixed profile-only denial blind spot; original cookie replay now checks visitor session projection and a second protected endpoint. Fresh faulty-product calibration required. |
| SYS-INVALID-LANGUAGE-ATOMIC | Missing/unsupported values preserve both account preference and cookie state with/without an existing preference cookie; independent faults for both stores. |
| SYS-OIDC-FLOW | UNRESOLVED: requested code/S256/scopes and callback-created session do not prove real City token redemption with the matching verifier. Explicitly excluded from certification; remains partial. |
| SYS-PUBLICATION-ADMIN-AUTHORITY | Fixed unchanged denied PATCH body. All fourteen resources now receive distinct valid denied body and full unchanged readback. |
| SYS-PUBLICATION-COMMIT | All fourteen records, distinct publications, version increments, every observed historical payload retained and actual rollback. Unsupported history payload adapter remains a probe gap. |
| SYS-PUBLICATION-CONCURRENCY | Fixed unchanged conflicting/missing-header PATCH body. All fourteen resources use distinct valid bodies, six invalid header forms, full unchanged readback. |
| SYS-PUBLICATION-DRAFT | All fourteen records, two distinct draft edits, admin/public published snapshot unchanged. |
| SYS-PUBLICATION-HISTORY | Fixed old-history actor/time blind spot. Every prior actor and exact timestamp instant retained; new versions match actor/request time and descending complete inventory. Commit prerequisite required. |
| SYS-PUBLICATION-PREVIEW | All fourteen records, twice; prescribed representation and complete admin/public snapshots unchanged. |
| SYS-PUBLICATION-RECORDS | Fourteen records, exact five content keys, ten branding fields, states/version/update-time progression on PATCH/publish/rollback. |
| SYS-PUBLICATION-ROLLBACK | Initial no-previous rejection and unchanged snapshot; later restores immediate previous publication with exactly one version increment. Commit prerequisite required. |
| UNTESTED-01_FND-CUMULATIVE-9.2 | Real preference request observed blocked inside PostgreSQL then completed within shutdown grace; immediate-close mutant. |

## 观察边界

- 历史版本响应的载荷字段不由 work-order 固定；当前 adapter 支持明确列出的 state/published_state/published。无法解释的布局报告探针缺口，不能产品 PASS。
- OIDC 需要独立 City 侧 CODE_TO_TOKEN/LOGIN 事件或等价受控证据，关联本次授权代码与兑换；只看到应用已认证不能证明 PKCE 兑换。本轮不扩大 fixture 改造。
- 配置、邮件、数据库布局、长时期限及网络等其它节点不属于这 25 个目标的新增语义认证审计。

新增 check 清单、作者工具命令见 handoff.md。
