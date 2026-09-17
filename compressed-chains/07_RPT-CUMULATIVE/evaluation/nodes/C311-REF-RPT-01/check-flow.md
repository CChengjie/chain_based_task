# RPT-01 check flow

## RPT01-REPORT-01 — catalogue, builder, saved report and CSV
- **Source/status:** 7.12.1, 9.8.1-9.8.3, 9.8.6 DELTA; 4.2/4.3 INHERITED.
- **Actor/seed:** authorized staff with known in-scope/out-of-scope requests and follow-up events; one reusable report definition.
- **Actions:** select required report, filter by dates/vocabulary, sort multiple columns, group once, save, rerun, export. Test builder limits at 20 columns and three sort fields; no requirement for an unspecified limit error string.
- **Oracle:** required fields and computed result; saved report belongs to creator and is shareable only within equal/narrower record scope; CSV exact source format and only scoped rows.
- **Negative/side effects:** empty result reports zero and retains filters (8.2.4); out-of-scope row never leaks. Isolate and delete saved report via supported UI.
- **Final ref:** `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## RPT01-EXPORT-01 — contact and data API exports
- **Source/status:** 7.10.4, 9.8.4-9.8.5, 7.12.3, 11.7.1-11.7.4 DELTA.
- **Actor/seed:** manager/integration client; verified opted-in, opted-out, unverified, in/out-of-scope records.
- **Actions/oracle:** UI export includes only verified `opt_out=false`; API pages have stable ascending IDs, required shape and filters, default/limit behavior, prescribed 422/400/429 errors and Retry-After. Do not exceed rate limit in a shared run; isolate client.
- **Cleanup:** clear export files/test client counters. Final ref: `Reports, exports, audit and privacy`, `Authentication and role scope`.
