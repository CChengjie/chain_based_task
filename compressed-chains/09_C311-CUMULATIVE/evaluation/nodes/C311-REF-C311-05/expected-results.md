# C311-05 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31105-STAFF-01 | Role/scope and queue filters match; only valid transitions succeed; reassignment preserves state/collaborators and produces exact audit/notification consequences. | Cross-scope leak, unauthorized mutation, invalid edge changes state, or missing required side effect. |
| C31105-STAFF-02 | Notes append; reminders obey lifecycle; eligible bulk operation changes all selected atomically, otherwise none and failure is identified. | Note overwrite, duplicate reminder side effect, partial bulk mutation, or wrong confirmation count. |
| C31105-STATE-01 | Every §10.1.2 allowed edge succeeds only with actor/required-field/current-version validation; each successful edge is atomic and has required audit/public-history fields; reopen approval precedes resumed work. | Any listed edge missing or wrongly allowed, invalid edge changes state, transition lacks a required side effect, or work resumes before approval. |

Use source values/status graph from 10.1. Do not add priority semantics or unspecified filter operators/error text. Bulk edit fields and close precondition must be exactly 10.3.3; only a single source-defined authorized route is sufficient. Final-ref: `Staff request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.
