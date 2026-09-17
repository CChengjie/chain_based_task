# C311-01 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31101-API-01 | Public request endpoint matches 11.6 contract; exactly one durable request under equivalent replay and no request under invalid/unauthorized call. | Wrong status/body, duplicate request, body-changing replay accepted, or error leaks sensitive data. |
| C31101-VOC-01 | Only fixed vocabulary values appear in exposed domain/API values; exact spelling/case preserved. | Invented alias/value is accepted or source-fixed value altered. |
| C31101-PREREQ-01 | Codegen/OpenAPI/mock are labeled derived, no customer score. | Presence of generated file/mock alone is counted as requirement satisfaction. |

No generator route, DTO name, OpenAPI document path, language, or mock topology is source-specified. API scoring is behavioral, not schema-file inspection. `11.6.4(d)` oddly mentions stale-update conflict in POST contract; mark that context as SOURCE GAP until task owner clarifies, do not manufacture stale POST scenario. Final ref: `Resident request lifecycle`, `Seed and vocabulary`, `Resident request lifecycle`.
