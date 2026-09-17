# RPT-02 check flow

## RPT02-PRIV-01 — user-requested account deletion
- **Source/status:** 9.7.5 DELTA; 9.7.4(a)-(b) / 9.7.1-9.7.3 INHERITED.
- **Actor/seed:** seeded constituent with non-sensitive profile values, linked request, and audit history; use disposable run.
- **Actions:** invoke the supported account deletion operation as owner; read account through supported surface, attempt prior login, then read request/audit through an authorized staff surface.
- **Oracle:** credentials/current profile values are anonymized; request/audit/legal-retention reference remains in non-identifying soft-deleted form; protected audit remains immutable. Do not require physical deletion of the request.
- **Negative/atomicity:** another constituent cannot delete this account; failed/unauthorized request leaves account unchanged. Side effect is limited to disposable identity.
- **Gap/cleanup:** no deletion route/confirmation workflow is specified; if no supported public operation exists, report SOURCE GAP. Reset isolated seed after capturing redacted evidence.
- **Final ref:** `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## RPT02-RET-01 — retention metadata
- **Source/status:** 9.7.4 DELTA. Check close time + seven-year retention metadata/record visibility through supported application surface. No wall-clock wait.
