# C311-REF-SYS-01 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS01-01` / `4.3.2`, `6.5.1` | An unauthenticated protected API request returns HTTP 401 with `UNAUTHENTICATED` and causes no protected state change. | A protected value is returned, mutation occurs, or the source-defined status/code is wrong. |
| `BE-SYS01-02` / `4.1.1`, Table `4.1.1-A`, `4.3.1`, `6.5.1` | Authenticated actor lacking permission gets HTTP 403 / `FORBIDDEN`; mutation has no effect. Role action matrix matches only those source-defined capabilities under test. | Hidden UI control is the only enforcement; API succeeds; state changes on denial; role grant leaks unrelated capability. |
| `BE-SYS01-03` / `4.1.1`, Table `4.1.1-A`, `4.2.2`-`4.2.3` | Out-of-scope request is absent from list/search, direct access is denied, and write/comment has no effect; authorized in-scope action remains available. | Out-of-scope data is listed/read/mutated/commented, or in-scope authorized behavior is incorrectly denied. |
| `BE-SYS01-04` / `4.3.3`, `6.5.1` | Direct public operation call has same auth decision as UI-mediated operation. | Altering/skipping client interaction bypasses authorization. |

## Negative/control cases

- Missing credentials versus a valid but ungranted actor: distinguish 401/`UNAUTHENTICATED` from 403/`FORBIDDEN` per `4.3.1`-`4.3.2`.
- Attempt cross-department and cross-district access independently where fixtures support each boundary; do not infer both from a single scope dimension.
- Make one allowed operation and one forbidden operation as the same actor to detect overbroad grants.
- Verify denied mutation did not create/update/comment/assign a record. Audit side effects are covered by `9.7.1`/SYS-04 final suite, not inferred here.
- UI hidden/disabled state is not proof of server authorization; a direct API denial is mandatory.

## Permitted variation

The UI wording/layout and API error envelope fields beyond the explicit status/error code may vary unless another source provision fixes them. Timing is not scored except that the authorization decision must apply to the attempted operation. No assumption about role inheritance implementation, policy flattening, endpoint names, or revocation cache interval is permitted.

## Prohibited inference and scoring boundary

- Do not pass based on source inspection, presence of RBAC code, role CRUD response, hidden buttons, or a staged adapter route returning a canned denial.
- Generic role/user/membership administration and flattened permission representation are `AUTHOR-DERIVED` / `PREREQUISITE`; exclude from City311 requirement coverage.
- A synthetic unscoped object does not prove `4.2.2`-`4.2.3`; mark scope behavior deferred until actual requests and fixture scopes exist.
- A passing API test does not satisfy `4.3.3` UI-route requirement. Final assembled reference must pass the actual browser denial flow.

## Incremental and final acceptance

At this node, predecessor B (FND-05) is expected to fail the newly introduced role authorization scenarios; the SYS-01 ref answer must pass all applicable SYS-01 delta checks. If the FND-05 baseline already enforces a tested behavior, mark it inherited rather than requiring B to fail it. Final reference must pass deduplicated `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, `FS-AUTH-UI-DENIAL`, and `FS-BASELINE-AUTH-CONTINUITY` against actual seeded City311 data. No numeric 100/100 score is justified until source-backed assertions and fixture operations are frozen.
