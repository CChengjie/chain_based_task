<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-01/playwright.md -->
# FIN-01 Playwright Specification

No Playwright product journey applies to source manifest/provenance. A public health smoke belongs to runtime acceptance and does not prove manifest correctness. Validate the manifest in an author-side harness against the pinned baseline; do not expose expected hashes/source lists in candidate-facing tests or score them as user behavior.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-02/playwright.md -->
# FIN-02 Playwright Specification

## Applicable user-visible checks

- **FIN02-PW-01 Locale outcome:** select EN/ES/VI on public surfaces; verify translated visible labels/status/error/help and safe English fallback for a deliberately missing translation; preserve valid form state when switching language as required.
- **FIN02-PW-02 Published configuration:** as platform administrator, preview/publish an allowed branding/content version; as a public visitor observe no live change before publication, the new version after publication, and the prior version after rollback.
- **FIN02-PW-03 Help content and continuity:** for every §15.4.1 entry, assert the exact key is available at its specified surface and the initial English text matches the fixed source text; then open/close it with entered form data and verify continuity and focus return. Check translations/fallback separately under FIN02-PW-01; do not invent translations not fixed by the source.

| Help key | Source-defined surface | Fixed initial English text |
| --- | --- | --- |
| `public.request.submit` | Public request submission | Describe the problem, select its type, and provide the location where city service is needed. |
| `public.request.lookup` | Anonymous status lookup | Enter the request number and the email used to submit the request. |
| `staff.request.triage` | Staff triage | Confirm service type, owning department, location, priority, and possible duplicate group. |
| `staff.request.reassign` | Reassignment | Choose an authorized primary assignee and explain why responsibility is changing. |
| `staff.request.bulk-update` | Bulk update | Review selected requests and confirm the same change should apply to every eligible record. |
| `admin.workflow.author` | Workflow authoring | Choose a trigger, add conditions and actions, test the workflow, then activate it. |
| `staff.report.create` | Report creation | Select a report, apply filters, grouping, and sorting, then save or export the result. |
| `admin.brand.publish` | Brand publication | Preview mobile, tablet, and desktop views before publishing a new brand version. |

Generated assets/codegen outputs have no Playwright user behavior oracle. Do not test or score them in this file.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-03/playwright.md -->
# FIN-03 Playwright Specification

## User-visible subset

- **FIN03-PW-01 Resident composition:** submit a valid request, observe its public number/confirmation, and verify the required mail/map fixture effects correspond to exactly that durable CRM request. Component behavior remains attributed to its owning scenario; FIN-03 asserts cross-system consistency only.
- **FIN03-PW-02 Staff composition:** sign in as an in-scope staff actor, triage/assign a request, and verify the resulting CRM status/history/audit agrees with the CivicWorks work order and required notification. Reuse authorization and transition component outcomes from their owner contracts.
- **FIN03-PW-03 Restarted composition:** retain an introduced server-saved draft/request/configuration and any source-defined integration recovery state, restart only the app, then verify linked product/fixture state is still consistent without duplicate side effects.
- **FIN03-PW-04 Admin/integration composition:** publish source-defined content, submit through the portal, and verify the public result and required mail/map/CivicWorks fixture effects form one consistent workflow.

Run these against the assembled application, not a stage adapter. Give each composed assertion a stable FIN03 scenario ID and score only the cross-component consistency not already judged by component contracts. Migration, volume, and readiness checks are runtime checks in `check-flow.md`. FIN-04 consumes these results in its union; it does not award the same FIN03 assertion again.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-04/playwright.md -->
# FIN-04 Playwright Specification

This node runs the user-visible portion of the complete regression suite, not a new feature journey. Execute all final-ref Playwright scenarios referenced by `final-ref-suite.md` against the assembled product and the supported client/viewport matrix. The suite must include public submission/status lookup, staff request update, role/scope denials, admin preview/publish/rollback, profile/reset where applicable, notes/reminders, reports/exports, and keyboard/accessibility scenarios.

For each test, report stable scenario ID, source clause, actor/seed, viewport/client, UI assertions, server-visible outcome, fixture side effects, and artifact location. No source-code matching or static test-script string search is a Playwright pass.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-05/playwright.md -->
# FIN-05 Playwright Specification

No Playwright behavior can establish byte-for-byte source equivalence. FIN-05 consumes the complete behavioral suite from `final-ref-suite.md` and the FIN-04 ledger for the exact pinned reference inputs; if a reference-specific rerun is necessary, it reuses stable scenario IDs and is qualification evidence, not another candidate score. It adds no implementation-specific UI assertions. Candidate code is judged by specified public behavior and runtime contracts, not by similarity to the reference implementation.

