# AUT-01 expected results

| Scenario | Pass | Fail / scoring boundary |
|---|---|---|
| AUT01-WF-01 | A workflow can be triggered by the source-named request event and cause its configured observable action; unauthorized operations remain denied. | Matching event has no effect, non-matching event causes it, or server authorization is bypassed. Do not require a specific UI, route, script language, event ID, or unmentioned action type. |
| AUT01-PREREQ-01 | Platform prerequisite is separately recorded. | Never award City311 requirement coverage for event registration, script loading, or generic permission internals alone. |

`7.3.2` is MAY and is not a mandatory capability unless another node elects to implement it; `4.3.3` / `6.5.1` remain inherited constraints. A public workflow trigger/action may be deferred until a supported surface exists. Final-ref member: `Customer-system integrations` only for source-backed behavior.
