# C311-01 source clauses

Node increment: API contract projection, DTO/vocabulary and deterministic mocks.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 15.1.1 and Table 15.1.1-A | DELTA | Controlled status, source-channel, origin-class, relationship, reminder, language and custom-field vocabularies use exact listed values. |
| 9.2.1-9.2.4, 9.1.1, 9.3.1-9.3.7 | DELTA as public fields are exposed | Public record/profile field rules, request number format, source/origin defaults and relationship/note/reminder contracts. |
| 6.6.3(a)-(b) | DELTA for public API timestamps | API/event/export timestamps use ISO 8601 with an explicit UTC offset; the `Z` suffix is SHOULD, not MUST. |
| 7.10.2 | DELTA across request creation/projection | Every service request carries source channel and origin class; defaults and permitted overrides are governed by Chapter 9. |
| 11.6.1-11.6.6 | DELTA | `POST /api/v1/service-requests` exact auth/header/body/success/replay/error contract. |
| 11.7.1-11.7.4 | DELTA if export projection introduced here | Authorized export entities, pagination/order/shape/errors/rate limit. |
| OpenAPI generation, DTOs, mock implementation | AUTHOR-DERIVED / PREREQUISITE | The spec requires external API outcomes, not an OpenAPI artifact, generator, DTO type names, or mocks. |

No route other than one explicitly named in §§11.6-11.7 is an oracle. Final-ref: `Resident request lifecycle`, `Seed and vocabulary`.
