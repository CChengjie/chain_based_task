# RPT-02 source clauses

Node increment: privacy requests, export/deletion, legal hold and retained audit semantics.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 9.7.5 | DELTA | User-requested account deletion anonymizes login credentials and current profile values, while requests/audits/legal-retention references remain through non-identifying soft deletion. |
| 9.7.4(a)-(b) | DELTA only for retention outcome | Requests, audit and related history remain seven years after closure; benchmark run retains retention metadata/records. |
| 9.7.1-9.7.3 | INHERITED audit obligations | Enumerated events are immutable through app/API; role-scoped read/export; managers/admins cannot edit. |
| Generic privacy request/export portal, legal-hold workflow | NO DIRECT SOURCE CLAUSE | The spec does not prescribe a DSAR request process, export bundle, legal-hold UI, or hold transitions. |

Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`; no score for unsourced privacy-application features.
