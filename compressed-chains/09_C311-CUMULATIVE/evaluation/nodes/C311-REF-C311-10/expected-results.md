# C311-10 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31110-REPORT-01 | Reports, audit and exports obey source columns/format/pagination/scope; no unverified/opt-out contact. | Wrong rows/format/order, audit mutation or unauthorized data. |
| C31110-MAIL-01 | Preview and capture are correct/sanitized; retries stop at source bounds; uncertain replay yields exactly one message; exhaustion visible. | Unsafe HTML, wrong sender/recipient/body, duplicate capture, retry after permanent error or missing terminal state. |
| C31110-REM-01 | Reminder states/history/time and notification multiplicity satisfy 10.4. | Lost prior due time, repeated effects, invalid terminal transition or time ignores benchmark clock. |

10.6.2(b) says permanent 4xx, while 11.5.6 names 550/553 permanent and 421/451 retryable; flag this wording inconsistency. Do not expand the classification beyond the provided fixture contract. No unspecified retry UI/button text is scored. Final ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Customer-system integrations`, `Staff request lifecycle`.
