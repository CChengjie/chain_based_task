# C311-06 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31106-SCOPE-01 | Cross-boundary list/search omission and direct denial hold; explicit API errors; override requires reason and is audited. | Any out-of-scope data/action leaks, wrong auth status/code, or override lacks reason/audit. |
| C31106-CONST-01 | Profile validations/multiplicity, email verification, relation uniqueness/access/notices, historical snapshots and origin override audit match clauses. | Unverified email replaces current, historical snapshot changes, duplicate relation accepted, forbidden constituent gains access, or audit missing. |

Exact seed credentials are runtime supplied. Role names/data come from Table 4.1.1-A/15.2; no invented users/routes. Source does not fix override reason text or notification body. Final-ref: `Authentication and role scope`, `Staff request lifecycle`, `Reports, exports, audit and privacy`.
