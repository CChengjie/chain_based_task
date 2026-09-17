# C311-REF-DATA-04 check flow

## DATA04-BEH-01/02 — ICS repeat import and cancellation

- **Source/status:** 7.4.1-7.4.4 — DELTA allocation; exact surface is a source gap.
- **Actor/fixture:** staff member with reminder-calendar access; deterministic clock/timezone; one existing reminder UID and one unknown UID.
- **Setup:** resolve the supplied calendar-exchange surface and fixture protocol before release (DATA04-GAP-01). Prepare ICS containing required UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, STATUS, RRULE when recurring, and LAST-MODIFIED.
- **Actions:** import one event; import the same UID with changed supported fields; export; import a STATUS:CANCELLED version for the existing UID and a cancelled unknown UID; inspect summary and re-export.
- **Oracle:** repeated UID updates one existing event in place; timestamps preserve UTC `Z` or America/New_York as applicable; existing cancelled UID marks its reminder cancelled; unknown UID is ignored and reported in import summary.
- **Negative/control:** repeated import must not create a duplicate; malformed/unsupported input outcomes are not scored unless another source clause defines them.
- **Cleanup/evidence:** remove test reminders via supported surface; retain sanitized ICS and reminder/export state.
- **Final suite:** `FIN-04-ICS-ROUNDTRIP`.

## DATA04-BEH-03 — contact-email CSV export

- **Source/status:** 7.10.4, 9.8.4-9.8.5 — DELTA allocation.
- **Actor/seed:** authorized manager; fixture constituents include verified opted-in, unverified, opted-out, and out-of-scope contacts.
- **Actions:** open the staff export surface, select supported filters, export contact emails, and inspect the downloaded file.
- **Oracle:** only verified emails with `email_opt_out=false` and within manager scope are included; columns include email, display name, primary category, preferred language, and opt-out; file meets CSV encoding/quoting/line-ending/timestamp rules where applicable.
- **Negative/control:** unverified, opted-out, and out-of-scope contacts must be absent. Do not test or require undocumented export buttons or query routes.
- **Cleanup/evidence:** delete the unique export artifact after validation; retain redacted row IDs, parsed headers and byte-format checks.
- **Final suite:** `FIN-04-CONTACT-EXPORT`.

## DATA04-BEH-04 — minimum report CSV

- **Source/status:** 9.8.1-9.8.2, 9.8.5-9.8.6 — DELTA allocation.
- **Actor/seed:** authorized report user; deterministic requests/constituents/follow-up actions across scopes and known dates.
- **Actions:** select each minimum report in the catalogue, apply a date/vocabulary filter, grouping and sort, save the definition if supported, export UTF-8 CSV, reopen the saved report.
- **Oracle:** catalogue contains the five source-defined report types/fields; filters/group/sort affect the result; CSV uses the required byte format and is limited to actor scope.
- **Negative/control:** empty result states zero matches and retains filters (8.2.4); a role cannot read/share broader scope than allowed under 9.8.3.
- **Cleanup/evidence:** remove only test-owned saved definitions; retain report criteria, exported headers/rows, and redacted download.
- **Final suite:** `FIN-04-REPORT-EXPORT`.

## DATA04-BEH-05 — paginated authenticated data export

- **Source/status:** 11.7.1-11.7.4 — DELTA allocation.
- **Actor/seed:** integration client with `crm.export`; records spanning two departments and active custom fields.
- **Actions:** request one entity with page size 1, follow `next_page_token`, apply `updated_since` and an entity-relevant filter, then submit invalid filter/token and controlled rate-limit sequence using an isolated client.
- **Oracle:** response fields and per-page stable ascending identifier order match 11.7.2-11.7.3; items contain Chapter 9 fields and active custom fields; scope enforced; specified 422/400/429 outcomes match 11.7.4.
- **Negative/control:** do not assert global sort across pages beyond the explicit per-page order; unauthorized scope cannot retrieve records.
- **Cleanup/evidence:** reset fixture/counters and preserve redacted response envelopes and page identifiers.
- **Final suite:** `FIN-04-EXPORT-API`.

## DATA04-PR-01/02 — deterministic public seed and evidence

- **Source/status:** 13.3.3, 14.1.1, 14.2.3-14.2.4 — PREREQUISITE/operational acceptance.
- **Setup/actions:** start empty isolated runtime; run the documented public seed process; observe Appendix 15.2 fixture records through supported surfaces; rerun the same seed process; compare externally visible record identities and counts.
- **Oracle:** dataset is seeded exactly once; rerun does not duplicate or alter stable identifiers. Preserve operation transcript and redacted visible state.
- **Source gap:** method/command for invoking the seed process is not fixed by these clauses; source does not mandate a CLI. Freeze the delivered documented operation as evaluation setup, not as a customer feature.
- **Final suite:** `FIN-03-CLEAN-SEED`, `FIN-04-REPEAT-SEED`.
