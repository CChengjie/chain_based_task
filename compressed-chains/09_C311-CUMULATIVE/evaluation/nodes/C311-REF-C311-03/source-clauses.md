# C311-03 source clauses

Node increment: staged attachment receipts, atomic submit, object-store cleanup and authorized download.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.7.1, 9.4.1-9.4.4 | DELTA | Public/staff/API submit supports max five attachments, ≤10 MiB each, allowed MIME set, filename length after path stripping; validate before request creation; failed validation leaves count unchanged; downloads follow request-view permission. |
| 11.6.2, 11.6.5(c), 14.1.1 upload row | DELTA API/acceptance | API attachment uses filename/media_type/content_base64; invalid validation precedes request creation, successful authorized download. |
| 13.3.1-13.3.2 | INHERITED once attachment feature exists | Uploaded bytes and metadata persist through app-only restart with volumes retained. |
| Staged receipt protocol, expiry, cleanup policy | AUTHOR-DERIVED / SOURCE GAP | Source specifies no receipt endpoint, receipt lifetime, orphan cleanup timing, object-key scheme or garbage-collection rule. |

Final-ref: `Resident request lifecycle`, `Runtime and preservation`, `Authentication and role scope`.
