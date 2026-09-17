# C311-REF-SYS-01 Check Flow

## Classification

- Source-backed black-box assertions: API authorization outcomes from `4.1.1`, Table `4.1.1-A`, `4.2.2`-`4.2.3`, `4.3.1`-`4.3.3`, and `6.5.1`.
- `PREREQUISITE`, not customer score: deployability and test identity setup.
- `AUTHOR-DERIVED`, not customer score: generic user/role CRUD and adapter route coverage.
- Browser UI behavior is deferred to the assembled reference (`FS-AUTH-UI-DENIAL`).

## Deterministic setup

1. Pin candidate commit, browser/runtime versions, isolated deployment, and published seed revision. Reset to the public seed (`3.4.1`, Appendix `15.2`) for the complete-ref run. Use a unique run namespace for any supported disposable test data.
2. Freeze time at fixture `BENCHMARK_NOW`; configure a no-network identity/session fixture using documented product setup. Never place credentials in traces or reports.
3. Load actor roles and department/district assignments from the public seed/fixture manifest. Record role, department, district, and authentication state in evidence, with secret values redacted.
4. Confirm the target operation and object are actual candidate public product operations. If unavailable, mark the case `BLOCKED/DEFERRED`, not pass, and do not call the staged reference adapter.

## Ordered checks

1. Run `SYS01-PW-API-01`: unauthenticated protected read and harmless mutation; record status/error code and before/after public state.
2. Run `SYS01-PW-API-02`: authenticated actor without grant; assert source-defined 403/`FORBIDDEN`, unchanged state, then (only if permission vocabulary is source-backed) grant the minimal role and verify the permitted action.
3. Run `SYS01-PW-API-03`: direct operation call independent of rendered controls; assert authorization still holds.
4. If the complete City311 fixture exists, run `SYS01-PW-API-04` with two departments and district scopes. Compare public list/search results and direct-access outcomes; attempt write/comment with the out-of-scope actor and verify no side effect.
5. In final assembly only, run true UI `FS-AUTH-UI-DENIAL` against the actual employee application and capture denial state without protected record content.
6. Restore fixture to public seed; revoke temporary grants; delete only records created by this run through supported product operations. Never truncate shared databases or remove unrelated audit history.

## Evidence to retain

Candidate SHA; seed/fixture version; actor-role/scope matrix with identifiers pseudonymized; Playwright request summaries (method, route template, status, error code); public before/after state; denial UI screenshot at final suite; redacted logs; cleanup result. No authorization header, password, secret, attachment body, or resident PII.

## Final suite IDs

Final union membership: `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, `FS-AUTH-UI-DENIAL`, and `FS-BASELINE-AUTH-CONTINUITY`. Keep SYS-01-only generic CRUD checks in author-derived platform evidence, not the source coverage score.
