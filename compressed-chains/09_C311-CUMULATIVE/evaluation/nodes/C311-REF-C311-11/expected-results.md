# C311-11 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31111-FINAL-UI-01 | Public journeys are usable at every executed minimum client/viewport; exact public result, request/email state, privacy behavior, saved continuity, keyboard/accessibility outcomes meet source. | Any supported browser/width cannot complete journey, leakage on mismatch, duplicate/partial request, or accessibility blocker. |
| C31111-FINAL-UI-02 | Role/scope-driven staff/admin journeys produce correct durable state and exact audit/fixture side effects; invalid/unauthorized actions have no partial effects. | UI-only success without domain state, scope leak, missing required side effect, or inconsistent state/history. |
| C31111-FINAL-API-RT-01 | Documented public API/runtime/fixture contracts pass independently; unsupported CivicWorks protocol remains SOURCE GAP until companion pinned. | Treating browser mock as external integration proof, skipping restart/migration or claiming unknown client coverage. |
| C31111-TIME-01 | User-visible instants use exact §6.6.2 pattern and wall-time conversion for the applicable EST/EDT offset; source-defined machine timestamps include an explicit UTC offset. `Z` is optional under SHOULD. | Wrong display pattern, wall time inconsistent with the instant/offset, or machine timestamp without an explicit offset. |

Authenticated constituent journeys are not eligible for a pass/fail result until the runtime manifest pins a credential to a seeded constituent. The source seed guarantees constituent records only. Report these scenarios as blocked and exclude neither them nor their clauses from the final coverage denominator.

This node is not a new source of requirements: it composes/deduplicates the applicable original MUSTs from §§3-15. Require each behavior ID to occur in the final suite once as a scored assertion, with owner node and earlier inherited occurrences linked. SHOULD/MAY and author-derived design choices remain unscored. Final-ref: `Full final-reference union`, `Browser compatibility`, `Full final-reference union`.
