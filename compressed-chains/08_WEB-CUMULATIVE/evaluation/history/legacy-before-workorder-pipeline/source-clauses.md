<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-01/source-clauses.md -->
# WEB-01 source clauses

Node increment: web shell, shared API client, routing/session, localization and accessibility primitives.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 8.1.1-8.1.2, 12.1.1, 12.2.1 | DELTA as browser surfaces first appear | Public and staff app provide named navigation/surfaces; access remains role-based. |
| 7.2.1-7.2.3 | DELTA as route/refresh behavior first appears | Authorized refresh preserves session/route/server state; unsaved changes warn with cancel/confirm semantics; forbidden/deleted route shows corresponding state. |
| 6.7.1-6.7.3, 8.4.1 | DELTA as locale UI first appears | English/Spanish/Vietnamese, English default/fallback; language chooser pre/post login, session/account persistence, language switch preserves page/state/valid input. |
| 6.4.1-6.4.4, 12.5.1-12.5.3 | DELTA as named browser journeys first appear | Keyboard/focus/labels/errors/announcements and route-change focus meet specified journey behavior. |
| Shared shell, API client implementation, generic route architecture | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No prescribed framework, route structure, or shared-client design. |

Final-ref: `Browser compatibility`, `Browser compatibility`, `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-02/source-clauses.md -->
# WEB-02 source clauses

Node increment: One/Admin apps for system, identity, roles, settings and API-gateway administration.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 2.1.4, 7.1.1-7.1.6, 12.4.1-12.4.2 | DELTA for named configuration surfaces | Authorized City/platform administrator configures branding and public content; preview/publication/version/rollback and public visibility follow source. |
| 7.5.1-7.5.4, 11.3.2-11.3.9 | DELTA for City311 identity surfaces only | OIDC/SAML login, claim validation/mapping, explicit verified-email linking confirmation, safe failure/account preservation, session expiry/logout. Generic identity-provider administration features are not independently specified. |
| 4.1.1, 4.3.3, 6.5.1 | INHERITED | Role and scope govern both routes and service operations; server authorization is independent of UI. |
| 7.13.1-7.13.2, 15.4.1 | DELTA for admin-help surface | Help keys/content are managed/versioned/localized and addressed by stable keys. |
| Generic One/Admin apps, API-gateway settings beyond named City311 configuration surfaces | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No required Corteza application names, API gateway admin form, or generic system settings list. |

Final-ref: `Configuration and administration`, `Authentication and role scope`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-03/source-clauses.md -->
# WEB-03 source clauses

Node increment: Compose builder, records, pages, charts, attachments and permission UX.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.6.1-7.6.6, 7.7.1-7.7.3, 7.8.1-7.8.5, 7.9.1-7.9.5 | DELTA for browser-facing request/record journeys; domain outcomes inherited if introduced earlier | Public submit, employee-assisted flow, attachments/geolocation, constituent links/notes/reminders, assignment/drafts/status/duplicates behave as specified. |
| 9.1-9.6, 9.2.1-9.2.4, 9.3, 9.4, 9.5 | DELTA for corresponding record forms | Required fields/validation, relationships, append-only notes, attachment rules, WGS84 coordinates, service-type location requirements and custom fields. |
| 4.2.3, 4.3.1-4.3.3, 6.5.1 | INHERITED | UI and corresponding service operations enforce role and record scope. |
| Compose builder/chart/page mechanism as Corteza internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Source does not require a particular generic builder or charting library. |

Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-04/source-clauses.md -->
# WEB-04 source clauses

Node increment: Workflow and Discovery web applications.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.1, 7.3.3-7.3.5, 12.2.1, 12.4.3 | DELTA for required workflow browser views | Workflow definitions/executions are available; activation/deactivation/history/log behavior and authenticated HTTP action outcome are inspectable by authorized designer; contextual help preserves work/focus. |
| 11.4.1-11.4.5 | DELTA for public workflow OAuth-target interaction | Target fixture token/actions/errors and administrator revocation/replacement/masked secret have specified outcomes. |
| 4.3.3, 6.5.1 | INHERITED | UI and service authorization both apply. |
| Generic Discovery application/feed/search | NO DIRECT SOURCE CLAUSE | City311 request queue/status search does not imply a generic Corteza discovery application. |

Final-ref: `Customer-system integrations`, `Authentication and role scope`; generic discovery UI excluded.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-05/source-clauses.md -->
# WEB-05 source clauses

Node increment: web console/static delivery, branding, translations and client production builds.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.1.1-7.1.6, 12.4.1-12.4.2 | INHERITED config/domain; DELTA if this is first public browser delivery | Admin branding/content preview, publish, version, rollback and published visitor view remain correct. |
| 6.7.1-6.7.3, 8.4.1, 15.1.1 | INHERITED locale; DELTA only for first client rendering | English/Spanish/Vietnamese, exact controlled display/API vocabulary, fallback/persistence/continuity. |
| 6.2.1-6.2.5, 6.3.1-6.3.2, 6.4.1-6.4.4, 8.4.2-8.4.3, 12.5 | INHERITED requirements; DELTA browser realization | Supported widths/clients complete equivalent user journeys; no overflow; responsive and keyboard behavior. |
| 13.1.2 | INHERITED runtime output | App is reachable at APP_BASE_URL. |
| Web console product, static asset topology, production build pipeline | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No specific console, bundler, generated asset scheme or build command beyond source-defined Compose startup. |

Final-ref: `Browser compatibility`, `Configuration and administration`, `Browser compatibility`.

