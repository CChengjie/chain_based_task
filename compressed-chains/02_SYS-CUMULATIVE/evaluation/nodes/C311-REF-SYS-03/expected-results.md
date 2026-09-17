# C311-REF-SYS-03 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS03-01` / `4.1.1`, Table 4.1.1-A, `4.3.3`, `6.5.1` | Platform admin can administer specified system settings; non-admin direct call is denied server-side with no public change. | Non-admin can alter config, or only UI visibility prevents operation. |
| `BE-SYS03-02/03` / `7.1.1`-`7.1.2` | Admin can configure listed organization/portal presentation; public font catalog includes exact three named families. | Missing named config option/font or unauthorized change. |
| `BE-SYS03-04` / `7.1.3`-`7.1.4` | Preview is available without publishing; explicit publish changes public view; history and rollback restore an earlier published state. | Draft/preview leaks publicly, publish is implicit, or rollback does not restore prior public state. |
| `BE-SYS03-05/06` / `7.1.5`-`7.1.6` | Each named content object supports draft, preview, publish, history, rollback; public portal reflects selected published version only. | Missing lifecycle operation or draft shown publicly. |
| `BE-SYS03-07..09` / `6.7.1`-`6.7.3` | EN/ES/VI available; English default/fallback; selector works pre/post login and retains choice in session/account; catalog coverage and missing-key fallback match source. | Missing language, wrong default/fallback, choice lost, or missing translation renders blank/unrelated text. |
| `BE-SYS03-10` / `8.4.1` | Language change preserves current page, server-saved state, and valid form field values while changing display language. | Route/value/state lost. |
| `BE-SYS03-11` / `10.7.1`-`10.7.2` | Brand/content exposes version/updated_at; stale write is HTTP 409 `VERSION_CONFLICT`; stored resource remains at current value/version. | Stale write overwrites, returns wrong status/code, or mutates current state. |

## Negative/control cases

- Unauthorized manager direct publish attempt; verify no public effect.
- Preview versus published state and draft versus public state are compared independently.
- Roll back to a prior published version and verify the public page, not only admin history.
- Exercise language selection while logged out and logged in; exercise missing translation independently from supported translation.
- Stale concurrent write must not clobber fresh write; `VERSION_CONFLICT` is exact per source.

## Permitted variation and prohibited inference

Source does not prescribe admin URL, button labels, visual layout, specific settings API, storage schema, generic org/app CRUD, or optimistic concurrency for unrelated settings. Do not score these. A passing generic locale/settings adapter is not proof of a customer portal journey. Do not infer persistence from rendered state without refresh/restart readback.

## Incremental and final acceptance

SYS-03 delta requires the relevant actual brand/content/localization behavior at final browser surface; generic platform settings APIs alone do not pass. Prior nodes' auth/RBAC must remain intact (inherited regression). The assembled ref must pass all final suite IDs in `source-clauses.md` with browser/API against the same pinned runtime and seed. Keep brand/content concurrency and persistence separately reported; do not collapse a stale-write failure into a general “settings works” pass.
