<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-01/playwright.md -->
# RPT-01 Playwright plan

**RPT01-UI-01:** Authorized report user opens the report catalogue/builder named in 12.2.1, selects a required report, date range/filters, grouping and multi-column sort, saves, reruns, and exports CSV. Assert visible values/zero-result state, saved definition ownership, and downloaded CSV bytes. **RPT01-UI-02:** authorized manager exports verified/opt-out contact cases and observes only qualifying rows.

**APIRequestContext:** use only the documented `GET /api/v1/export/{entity}` contract in 11.7; test page_size/token/filter/scope/errors/rate limit. Do not invent a report-renderer route or treat a generated file alone as proof of correct rows. Negative scope tests use another department/district actor.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-02/playwright.md -->
# RPT-02 Playwright plan

**RPT02-PRIV-01:** If the constituent account surface exposes account deletion, request deletion as that account owner; verify the documented confirmation/result, then attempt sign-in and inspect only permitted public profile/request history. The oracle is the data outcome in 9.7.5, not a particular privacy-request wizard.

**APIRequestContext/runtime:** No deletion endpoint is specified. Use the supported account/product operation; if none exists, record source gap rather than invent route. Verify authorized staff still see retained, de-identified request/audit references, and cannot edit immutable audit entries. Seven-year retention is checked via retained metadata/records, not by waiting seven years.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-03/playwright.md -->
# RPT-03 Playwright plan

**RPT03-UI-01:** As authorized staff, open report catalogue/builder (12.2.1), choose a required report, filter/group/sort, save and export. Verify rows and CSV contract; test role-limited sharing. As department manager, view/filter/export only own department audit; as platform admin, view all; neither can edit audit.

**RPT03-UI-02:** If account deletion is exposed through the constituent account surface, invoke it as account owner and verify 9.7.5; this is not evidence that a separate privacy client is required. If no operation exists, mark SOURCE GAP and do not invent a privacy request route. Use APIRequestContext only for 11.7 documented CRM export API.

## Runnable browser check

Run `node evaluation/run-ui-playwright.mjs` to build and start both candidates, open `/reports`, and write `artifacts/rpt-ui-playwright-results.json`. B must show that reports are unavailable at this stage. The ref-answer must render the catalogue and empty-state text, and clicking `Export CSV` must produce `service-requests.csv`. Set `PLAYWRIGHT_CHROMIUM_PATH` if the browser is outside the default Playwright cache.
