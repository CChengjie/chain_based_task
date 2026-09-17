# AUT-03 source clauses

Node increment: JavaScript automation runtime, expression functions, scheduler and delayed jobs.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 10.4.1(a)-(d), 10.4.2(a)-(b) | DELTA where reminder scheduling is first delivered | New reminders start SCHEDULED; snooze moves due time later while preserving old due time/history; SNOOZED remains until the new due time; complete/cancel are terminal and repeated transitions are idempotent. |
| 10.4.3(a)-(b), 13.4.1(a)-(b) | DELTA for scheduled effects | Due EMAIL/IN_APP reminders produce exactly one respective effect, including retry; scheduling uses `BENCHMARK_NOW` and user display uses America/New_York. |
| 10.6.1-10.6.3 | DELTA only if mail retry worker is introduced here | Immediate attempt, retries at 1s and 5s after retryable failure, max three; termination and one captured message rules. |
| JS runtime, expression library, generic delayed-job engine | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Source specifies outcomes, not engine/language/functions. |

Final-ref: `Staff request lifecycle`, `Customer-system integrations`, `Runtime and preservation`.
