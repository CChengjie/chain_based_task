# C311-REF-FND-05 Playwright plan

## UI Playwright

For this platform pipeline increment, **N/A for generation/compiler mechanics**. If the actual public or staff UI already renders a source-backed localized surface, use the real browser for that visible behavior:

- `FND05-LOC-01`: select each supported language and observe the same source-backed page content; unsupported/missing translation must fall back to approved English, not an untranslated key or content from another tenant/environment.
- `FND05-LOC-02`: open each contextual help surface introduced by the product UI and verify stable key's published localized content when present, English initial content/fallback otherwise.
- `FND05-VOC-01`: compare status/participant/source terms as displayed in available product surfaces; repeat coverage as search/report/export/integration surfaces are introduced.

If no real product screen for a behavior exists at this stage, mark it deferred to its owning UI node and final suite. Do not invent a demo page.

## Playwright APIRequestContext

Use only documented public product endpoints if the pinned candidate actually declares such an API contract. No route is named by clauses 5.3.1, 6.7, 7.13.2 or 15.4; therefore do not treat adapter-only `/api/v1/locale/message` or test bundle markers as evidence. API checks can supplement rendered behavior by comparing documented translation/help/catalog outcomes.

## Runtime harness

`FND05-ASSET-01` verifies the visible font catalog/usable font resource through the product's delivered page and browser computed rendering, supplemented by build/asset availability. `FND05-AD-01` codegen determinism/static pipeline checks are author-derived engineering evidence and excluded from customer behavior scoring.
