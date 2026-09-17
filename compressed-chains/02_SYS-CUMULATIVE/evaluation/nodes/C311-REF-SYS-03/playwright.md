# C311-REF-SYS-03 Playwright Specification

## Scope and modes

Brand management, public content, language selection, and language-preserving journeys require true Playwright against the actual City311 public/admin applications. Use `APIRequestContext` only for source-defined concurrency/error contracts and direct authorization negatives. Generic Corteza settings endpoints or staged adapter APIs are not evidence that the customer-facing behavior exists.

## Fixture

Use public seed and synthetic platform-admin, department-manager, and constituent actors; an isolated tenant/runtime; an English/Spanish/Vietnamese catalog fixture with at least one deliberately missing translation; one published brand/content version and an older version to roll back to; and frozen version tokens for concurrent update tests. No real logo/customer brand unless present in the authorized public fixture.

## True UI Playwright scenarios

### SYS03-PW-UI-01: privileged branding edit, preview, publish and rollback

Sources `4.1.1`, Table `4.1.1-A`, `7.1.1`-`7.1.4`; behaviors `BE-SYS03-01..04`. As platform admin, open actual branding configuration; set supported organization name/logo/icon/wallpaper/header/footer/colors/font; preview and verify preview-only change is not public; explicitly publish and verify public portal reflects it; inspect version history and rollback to prior published version. Assert font options include System Sans, Inter, Source Sans 3. Repeat as unauthorized department manager; save/publish must be denied and public result unchanged.

### SYS03-PW-UI-02: public content version lifecycle

Sources `7.1.5`-`7.1.6`; behavior `BE-SYS03-05/06`. Admin creates/edits a draft for a source-defined content object (home, service catalog, help, footer, terms), previews, publishes, sees version history, and rolls back. Public portal displays selected published content only; draft/preview must not leak to ordinary visitor.

### SYS03-PW-UI-03: locale choice before/after login

Sources `6.7.1`-`6.7.3`; behaviors `BE-SYS03-07..09`. Verify English default; select Spanish before login, navigate/login, verify selection persists; repeat Vietnamese after login; reload and verify account/session retention as applicable. On a fixture key lacking translation, assert the corresponding English string appears. Do not assert untranslated implementation-specific Corteza labels.

### SYS03-PW-UI-04: changing language preserves work

Sources `8.4.1`, `6.7.2`; behavior `BE-SYS03-10`. On a supported form with valid unsaved field values and a server-saved record/draft, change language. Verify same page, valid values, and server-saved state remain while display language changes. Source says valid form values; do not require invalid/unsaved non-form state preservation beyond clause.

## APIRequestContext scenarios

- `SYS03-PW-API-01`: department manager direct-call attempt to publish a brand/content object denied; public view remains unchanged (`4.3.3`, `6.5.1`).
- `SYS03-PW-API-02`: submit two updates using same prior brand/content version; first succeeds, stale second returns HTTP 409 / `VERSION_CONFLICT`, and current published/draft value remains (`10.7.1`-`10.7.2`).
- `SYS03-PW-API-03`: fetch public page/catalog after publish and rollback and compare externally visible content/version selection. Do not inspect private settings tables.

## Final suite IDs

`FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, `FS-BASELINE-CONTINUITY`.
