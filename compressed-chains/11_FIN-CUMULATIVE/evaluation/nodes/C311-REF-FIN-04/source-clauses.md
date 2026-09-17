# FIN-04 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| 1.1.1 | All applicable MUST provisions and the Chapter 3 regression surface are dispositioned and evidenced or explicitly blocked. | Final source-coverage gate; process/coverage evidence only, not an independent product behavior score. |
| 1.1.5 | Tests and delivery notes cite stable source provision numbers. | Final traceability gate; no independent product behavior score. |
| 1.2.1, 1.2.3 | Preserve normative distinction: MUST is mandatory; MAY remains optional and is never a mandatory pass condition. | Final normative-strength gate; no independent product behavior score. |
| --- | --- | --- |
| All applicable MUST provisions in §§3-15 | Each required behavior, permission boundary, state transition, external side effect, and runtime constraint has a passing observable oracle. | DELTA as completeness/orchestration gate only; underlying contracts retain their owner and delta/inherited attribution. Not a second/additive behavior score. |
| 14.1.1 and Table 14.1.1-A | Every listed public operation exposes the corresponding observable outcome. | Direct final completeness gate; each operation's behavior is scored once under its stable scenario ID. |
| 14.2.1-14.2.4 | Clean/migrated startup, restart, cross-scope users, declared observations, and domain side effects are exercised. | Direct final regression completeness gate; inherited outcomes are not counted again as new features. |
| 14.3.2 | Required behavior is demonstrated through public product surfaces and declared launch/health/migration/test operations. | Direct delivery evidence gate, not an independent product-behavior point. |

The CI platform, job names, test framework, and coverage percentage are not customer-defined acceptance criteria. §2.3.3 excludes long-duration 24x7 uptime.
