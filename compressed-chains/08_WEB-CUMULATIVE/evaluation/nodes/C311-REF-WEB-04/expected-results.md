# WEB-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB04-WF-01 | Named workflow view supports required authoring/activation/history and preserves history; access follows role. | No activation gating, missing required execution fields, history erased, or unauthorized workflow access. |
| WEB04-WF-02 | Authorized HTTP action uses configured OAuth connection, target accepts when valid, execution log exposes status/failure, secret stays masked, admin can revoke/replace. | No target effect/log, wrong auth outcome, secret disclosed, or non-admin can replace connection. |
| WEB04-PREREQ-01 | Generic Discovery is excluded from City311 score. | Assigning source coverage to invented discovery surface. |

Exact target results use 11.4.4 (403/401/503) and 11.4.3 (202), not guessed workflow endpoint behavior. Conditional workflow action families in 7.3.2 are MAY. Final suite: `Customer-system integrations`, `Authentication and role scope`, `Reports, exports, audit and privacy`.
