# AUT-03 expected results

| Scenario | Pass | Fail |
|---|---|---|
| AUT03-REM-01 | Reminder state/time/history follows 10.4 and 13.4; each due channel yields exactly one effect across retries; terminal replay is idempotent. | Early/missing/duplicate effect, lost prior due time, wrong terminal behavior, or schedule ignores supplied clock. |
| AUT03-MAIL-01 | Attempts follow 10.6 timing/count and stop rules; uncertain replay reuses delivery key and yields one captured message. | Wrong retry timing/count, retry after permanent rejection, duplicate message, or no visible terminal failure after exhaustion. |

Timing should be measured against fixture-controlled time and bounded runner tolerance; do not use host wall clock as oracle. Generic JS, expression semantics, queue technology and scheduler internals have no direct source clause. `Staff request lifecycle`, `Customer-system integrations`, `Runtime and preservation` are final members.
