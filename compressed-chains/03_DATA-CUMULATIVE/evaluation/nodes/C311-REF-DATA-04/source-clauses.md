# C311-REF-DATA-04 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups provisioning, Envoy import/export, YAML/CSV/JSON codecs, and CLI data operations. Generic Envoy operations and a CLI are not required by the supplied City311 specification. The source does directly require repeatable public seeding, ICS import/export, CSV export, and a paginated CRM data-export API.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 7.4.1-7.4.4 (PDF p. 15) | DELTA (node allocation author-derived) | Staff reminder calendars support ICS import/export; fields, timezone representation, repeated-UID update, and cancellation behavior are specified. | DATA04-BEH-01, DATA04-BEH-02 |
| 7.10.4, 9.8.4-9.8.5 (PDF pp. 19, 27) | DELTA (node allocation author-derived) | Authorized managers export eligible contact email addresses with required columns/filtering; CSV format is UTF-8, header, comma, RFC 4180 quoting, CRLF, and ISO 8601 timestamps. | DATA04-BEH-03 |
| 9.8.1-9.8.2 (PDF p. 27) | DELTA (node allocation author-derived) | Minimum report catalogue, filters/sort/grouping, saved definitions, and UTF-8 CSV export are required. | DATA04-BEH-04 |
| 8.2.4 (PDF p. 20) | INHERITED | An empty list/report states zero matching records and preserves active filters. | DATA04-BEH-04 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | Authenticated CRM export supports listed entities, authorized scope, pagination/filtering, stable order, required fields, and specified errors/rate limit. | DATA04-BEH-05 |
| 13.3.3(a)-(b) (PDF p. 41) | PREREQUISITE | Public seed process loads Appendix 15.2 exactly once on clean run and is idempotent on rerun. | DATA04-PR-01 |
| 14.1.1, Table 14.1.1-A; 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Import/export operations may be evaluated via visible/API/fixture/persisted state; each operation produces applicable results and side effects. | DATA04-PR-02 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Envoy, generic YAML/JSON codecs, a general-purpose provisioning tool, and CLI command names/flags are not customer requirements. | DATA04-AD-01 |
| SOURCE GAP | SOURCE GAP | 7.4.1 names a supplied calendar-exchange surface but neither the PDF nor draft DOCX gives its path/interaction protocol; do not invent one. | DATA04-GAP-01 |

## Attribution note

Mapping these source-backed behaviors to DATA-04 is an author-derived stage allocation. The specification does not assign its full-system reports, calendar exchange, or exports to the DATA chain. Preserve these obligations in the final suite regardless of node ownership.

## Final-suite membership

DATA04-BEH-01..05 join final calendar/export acceptance. DATA04-PR-01/02 are operational evidence lanes. DATA04-AD-01 is excluded from source coverage. Resolve DATA04-GAP-01 before freezing calendar-exchange automation.
