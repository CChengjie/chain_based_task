# C311-REF-FND-05 check flow

## FND05-VOC-01 — consistent controlled terms

- **Source/status:** 5.3.1, 15.1.1 and table 15.1.1-A — DELTA.
- **Actor/seed:** evaluator; deterministic records spanning the source-defined statuses, participant roles and origin/source channels that exist at this stage.
- **Setup:** start the actual candidate; identify available public UI/API surfaces for details, search, reports, exports and integrations. Do not assume a surface is present before its owning node.
- **Actions:** select/read the same record in each available surface; compare its status, dates, participant and source/origin vocabulary with the controlled values in the normative table.
- **External oracle:** terms and values agree across surfaces and match the table exactly where the table fixes values.
- **Negative/control:** a value mismatch between detail and export/search is failure; unavailable future surface is recorded as deferred, not passed.
- **Side effects:** read-only where possible; export creates only a local file.
- **Cleanup:** delete local export and reset disposable seed data.
- **Final suite:** `FIN-02-GENERATED-CONTRACTS`, `FIN-04-UI-REGRESSION`, `FIN-04-CROSS-SURFACE-VOCAB`, `Seed and vocabulary`, `Reports, exports, audit and privacy`, `Customer-system integrations`.

## FND05-LOC-01 — public language and safe fallback

- **Source/status:** 6.7.1-6.7.3 — DELTA.
- **Actor/seed:** anonymous public visitor, then authenticated member where that surface is available; English/Spanish/Vietnamese catalog with one deliberately missing translation in isolated test data.
- **Setup:** use a supported public portal. Fix locale and tenant/brand fixture; seed approved English fallback text.
- **Actions:** open in default language; select Spanish and Vietnamese; reload/navigate as specified by source; exercise missing translation and an unsupported locale only if the user-visible language control permits it.
- **External oracle:** English is default and fallback; required languages can be selected; missing translation displays approved English, never raw key or text from another tenant/environment. Session/account retention is verified only according to 6.7.2 and authenticated state.
- **Negative/control:** missing key and absent locale must not leak another environment's value. Verify effective rendered text and language choice, not compile artifact alone.
- **Side effects:** language preference may update session/member setting per source; use disposable member and compare via supported UI/API.
- **Cleanup:** restore locale/preference, remove test catalog entry and isolated data.
- **Final suite:** `FIN-04-UI-REGRESSION`, `FIN-02-GENERATED-CONTRACTS`.

## FND05-LOC-02 — contextual help localization

- **Source/status:** 7.13.2, 15.4.1 and table 15.4.1-A — DELTA.
- **Actor/seed:** public visitor or staff role appropriate to the listed help key; admin for management behavior introduced later.
- **Setup:** load required initial English content and the supplied catalog; published version only.
- **Actions:** open each available listed help surface from its related form/step; verify key, surface and initial English text. When localization is available, select a supported locale and verify localized content; use fallback when that translation is intentionally absent.
- **External oracle:** stable key resolves on the required surface to published approved text in the selected locale or English fallback. Help opens without losing current form/workflow input, and closing returns to the triggering context where 12.4.3 applies.
- **Negative/control:** unknown key or missing translation cannot expose another tenant's content or raw key. Admin version/publish/rollback behavior is deferred to its owning node if not present.
- **Side effects/cleanup:** view-only; restore catalog fixture after test.
- **Final suite:** `FIN-04-UI-REGRESSION`, `FIN-02-GENERATED-CONTRACTS`.

## FND05-ASSET-01 — required font availability

- **Source/status:** 7.1.2 — PREREQUISITE for later brand UI.
- **Actor/seed:** browser evaluator; real rendered public/admin surface.
- **Actions:** open the relevant interface and inspect computed font/rendered resource behavior for System Sans, Inter and Source Sans 3 when selectable; verify listed font resources load without external network.
- **External oracle:** required public font catalog entries are available. Do not prescribe bundling or a specific CSS architecture beyond observable availability.
- **Negative/control:** block public egress; a required font must not depend on an undeclared public CDN if the runtime contract requires local declared dependencies.
- **Side effects/cleanup:** read-only.
- **Final suite:** `FIN-04-UI-REGRESSION`; font behavior remains a prerequisite, not a separate City311 workflow score.

## FND05-REG-01 — locale/help regression

- **Source/status:** 6.7.3 and 7.13.2 — INHERITED after their first introduction.
- **Actor/seed/actions/oracle:** repeat the same real portal/help rendered-text and fallback checks after later UI/config changes.
- **Negative/control:** ensure later changes do not regress English fallback or cross-tenant isolation.
- **Cleanup/final suite:** restore preference/fixture; `FIN-04-UI-REGRESSION`.
