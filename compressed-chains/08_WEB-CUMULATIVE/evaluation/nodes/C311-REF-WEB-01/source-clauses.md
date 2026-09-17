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
