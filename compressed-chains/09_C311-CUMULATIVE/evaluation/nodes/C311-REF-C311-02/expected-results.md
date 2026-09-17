# C311-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31102-PORTAL-01 | Successful portal submission creates one stable numbered `SUBMITTED` request with `PORTAL_ANONYMOUS` or `PORTAL_AUTHENTICATED` channel and source-defined origin/default; it shows/sends confirmation and starts from the fixed next seed number. | Duplicate or missing request, wrong status/number/channel/origin, or no confirmation. |
| C31102-DRAFT-01 | Server-saved draft is visible to creator/authorized staff, survives refresh/restart, remains DRAFT without number until submit, then gets request number. | Lost/unauthorized draft, pre-submit number, or draft is not submit-capable. |
| C31102-LOOKUP-01 | Exact match reveals only public status/history; each mismatch returns equivalent generic not-found and empty detail. | Either mismatch reveals credential validity or request details. |

Server count/status/email must accompany UI confirmation. The source does not prescribe the lookup API route, exact generic message text, consent wording, or account-link UI; status UI is the oracle. Final-ref: `Resident request lifecycle`, `Runtime and preservation`, `Reports, exports, audit and privacy`.
