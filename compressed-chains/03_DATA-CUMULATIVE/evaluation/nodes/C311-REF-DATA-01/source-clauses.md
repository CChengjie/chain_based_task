# C311-REF-DATA-01 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups DAL connections, drivers, models, schema alteration, and record-value semantics here. The implementer specification requires externally observable state and compatibility, but does not require a DAL, driver abstraction, model layer, or a particular schema-alteration architecture. Those are not customer requirements.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.3 (PDF p. 6) | INHERITED | Authorized staff can still find, open, create, and update baseline constituent and service-request records. | DATA01-BEH-01 |
| 3.3.4 (PDF p. 6) | INHERITED | Existing attachments, history, ownership, department membership, and stable record identifiers remain associated with their records. | DATA01-BEH-02 |
| 6.1.2(a) (PDF p. 10) | INHERITED | Application state resides in the supplied PostgreSQL database and declared persistent storage. | DATA01-BEH-03 |
| 13.3.1-13.3.2 (PDF p. 41) | INHERITED | PostgreSQL data and uploaded attachment bytes use declared persistent volumes; restarting only the app preserves the listed server state. | DATA01-BEH-03, DATA01-BEH-04 |
| 14.2.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Evaluation may run clean/existing-data startup and app restart, and may observe public surfaces, supported persisted state, and declared logs; operations must produce the applicable domain state. | DATA01-PR-01 |
| SOURCE GAP | SOURCE GAP | The source does not identify the baseline route/control used to find, open, create, or update these records; bind the checks to the supplied product's supported surface before freezing automation. | DATA01-BEH-01, DATA01-BEH-02 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | DAL connection/driver/model abstractions, generic schema alteration, storage engine internals, and a generic record-value API are not independently specified. | DATA01-AD-01 |

## Source gaps

The source requires preservation and authorized record operations, but does not name the baseline UI route, API path, or control labels. The evaluator must bind DATA01-BEH-01/02 to the actual supported baseline surface supplied with the candidate and record that surface before freezing the test. Do not invent a `/dal/*` route or inspect tables as the primary product oracle.

## Final-suite membership

- DATA01-BEH-01..04: final regression suite for baseline records and state preservation; do not score DAL architecture.
- DATA01-PR-01: clean/existing-data runtime evidence only.
- DATA01-AD-01: report as author-derived scope, excluded from source requirement coverage and score.
