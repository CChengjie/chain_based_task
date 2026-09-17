# WEB-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB02-ADMIN-01 | Platform-admin can preview/save/manage named objects; public view changes only after publish; history/rollback and responsive previews work; non-admin is denied. | Draft leaks, publish has no effect, rollback not restored, required object unsupported, or unauthorized access succeeds. |
| WEB02-ID-01 | OIDC/SAML outcomes follow 7.5/11.3; email-match linking waits for explicit confirmation; invalid claims do not create/change accounts; logout ends local session. | Silent account linking, invalid identity creates account, logout leaves session valid, or wrong role/scope outcome. |

Do not score generic Corteza API-gateway configuration, screen names, provider setup UI, or internal role storage absent a source clause. Exact admin credentials come from the task runtime; do not hardcode assumed values. Final-ref: `Configuration and administration`, `Authentication and role scope`, `Authentication and role scope`.
