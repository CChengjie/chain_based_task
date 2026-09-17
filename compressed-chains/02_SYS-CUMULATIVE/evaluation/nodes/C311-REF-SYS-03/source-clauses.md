# C311-REF-SYS-03 Source Clauses

## Node boundary

The plan adds organizations, applications, settings, labels/locales, and system-permissions APIs. The source directly requires City311 branding/content administration, multilingual public journeys, role-protected administration, and settings/content persistence/concurrency where explicitly named. It does not require Corteza's generic organization/application/settings API shape.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1(a)-(c), Table 4.1.1-A | Public roles/scopes/capabilities are defined; Platform Administrator manages roles, branding, content, fields, workflows, identity, and vocabulary; permissions accrue only as specified. | INHERITED role model; DELTA for actual permitted system-admin outcomes. | BE-SYS03-01; FS-ADMIN-ROLE-GATES |
| 4.3.3, 6.5.1 | Role/scope model governs UI and corresponding services; each server operation independently enforces authorization. | INHERITED from SYS-01, regression at admin endpoints. | BE-SYS03-01; FS-ADMIN-ROLE-GATES |
| 7.1.1 | Platform administrator can configure organization name, logo, icon, portal wallpaper, login/public headers and footer text, primary/accent colors, font family. | DELTA for actual branded City311 admin surface; generic settings CRUD is not sufficient. | BE-SYS03-02; FS-BRANDING-CONTENT |
| 7.1.2 | Public font catalog contains System Sans, Inter, Source Sans 3. | DELTA | BE-SYS03-03; FS-BRANDING-CONTENT |
| 7.1.3(a)-(d) | Brand change supports preview, explicit publish, version history, and rollback to prior published version. | DELTA | BE-SYS03-04; FS-BRANDING-CONTENT |
| 7.1.4 | Preview/save operations available through configured admin interface using platform-admin credentials. | DELTA | BE-SYS03-02, BE-SYS03-04; FS-BRANDING-CONTENT |
| 7.1.5 | Admin manages home, service catalog, help, footer, terms public content through baseline content/page tools. | DELTA | BE-SYS03-05; FS-BRANDING-CONTENT |
| 7.1.6(a)-(f) | Each content object supports draft, preview, publish, version history, rollback, and selected published version visible in portal. | DELTA | BE-SYS03-06; FS-BRANDING-CONTENT |
| 6.7.1(a)-(b) | Public portal supports English, Spanish, Vietnamese; English default and fallback. | DELTA | BE-SYS03-07; FS-PORTAL-LOCALIZATION |
| 6.7.2(a)-(c) | Language selector available before/after login; choice retained in browser session and constituent account. | DELTA | BE-SYS03-08; FS-PORTAL-LOCALIZATION |
| 6.7.3(a)-(b) | Translation catalog covers labels, validation/status text, static content, contextual help; missing translations fall back to corresponding English text. | DELTA | BE-SYS03-09; FS-PORTAL-LOCALIZATION |
| 8.4.1 | Language change updates display language while preserving current page, server-saved state, and valid form values. | DELTA | BE-SYS03-10; FS-PORTAL-LOCALIZATION |
| 10.7.1-10.7.2(a)-(b) | Brand/content resources expose version/updated_at; stale update returns 409 `VERSION_CONFLICT` and preserves current value/version. | DELTA for brand/content only. | BE-SYS03-11; FS-BRAND-CONTENT-CONCURRENCY |
| 3.4.2 | Server-saved changes persist across browser refresh and app-container restart when DB/volumes retained. | INHERITED runtime; verify brand/content writes at final composition. | FS-BRAND-CONTENT-PERSISTENCE |
| 3.2.2-3.3.5 | Preserve baseline records, auth/permission model, API behavior and seeded data through extension. | INHERITED regression. | FS-BASELINE-CONTINUITY |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: standalone organization/application/settings REST CRUD, generic label/locale administrative APIs, a particular tenant model, and optimistic concurrency for arbitrary settings. Do not score these as City311 behavior without a source clause.
- `SOURCE GAP`: which precise static content catalog keys and translation strings constitute the complete supplied catalog must be frozen from Appendix 15.4/seed fixtures. The reference UI routes/selectors and publication labels must be taken from actual pinned candidate behavior, not invented here.
- Brand preview/publish visibility and locale fallback are observable. Internal settings rows, version schema, or locale storage are not product assertions.

## Behavior contracts

- **BE-SYS03-01** (`4.1.1`, Table 4.1.1-A, `4.3.3`, `6.5.1`): only an authorized platform admin may perform system-level branding/content administration; direct service calls enforce same role boundary.
- **BE-SYS03-02..06** (`7.1.1`-`7.1.6`): actual admin can configure/preview/publish branding and public objects, inspect versions, rollback, and public portal reflects only selected published version.
- **BE-SYS03-07..10** (`6.7.1`-`6.7.3`, `8.4.1`): language support/selection/fallback/preservation outcomes match cited clauses.
- **BE-SYS03-11** (`10.7.1`-`10.7.2`): stale brand/content write receives 409/`VERSION_CONFLICT` and does not overwrite current value.

## Final suite membership

`FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, and `FS-BASELINE-CONTINUITY`.
