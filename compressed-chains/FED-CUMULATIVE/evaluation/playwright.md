<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-01/playwright.md -->
# FED-01 Playwright plan

**UI/API: N/A for the node delta.** The source specification names OIDC and SAML identity providers but does not name Corteza federation-node registration or a user-facing setup surface for it. Do not create a synthetic federation page or invent a node-registration API.

If this increment also exposes the separately required City311 sign-in behavior, test it only under stable scenarios owned by the C311 identity node: real provider redirect, returned user-visible outcome, and account/session result per 7.5/11.3. Do not award FED-01 source coverage for that adjacent feature.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-02/playwright.md -->
# FED-02 Playwright plan

**UI/API: N/A for this node's federation-sync delta.** There is no source-defined user workflow or HTTP route for cross-node data sync, conflict resolution, or resumable jobs. Do not invent a peer setup wizard, sync endpoint, or conflict UI.

City311 persistence can be verified through public product operations after creating a request/draft and restarting the application (3.4.2/13.3.2), but that is not evidence of federation sync. Keep this check with C311-02/OPS-02 and include it once in the final suite.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-03/playwright.md -->
# FED-03 Playwright plan

**UI/API: N/A for generic discovery/feed/index delta.** No City311 clause defines a discovery feed, index API, or peer mapping surface, so no route or search syntax may be invented.

The customer-facing request queue filters (12.2.2) and public request history/status (7.9.3-7.9.4) should be tested at C311-05/C311-11 through their named surfaces. The mapping fixture geocode contract (11.2/15.3) is an API/fixture scenario owned by C311-07. Do not duplicate or relabel those as FED-03 coverage.

