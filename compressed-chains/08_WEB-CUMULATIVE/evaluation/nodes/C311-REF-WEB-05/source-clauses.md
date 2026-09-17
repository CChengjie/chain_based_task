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
