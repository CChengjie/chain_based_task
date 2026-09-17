# C311-REF-SYS-05 Check Flow

## Deterministic setup

1. Pin candidate SHA, browser/API/runtime versions, seed, object-storage fixture and mail fixture. Reset isolated tenant to public seed (`3.4.1`, Appendix `15.2`); preserve a fixture baseline attachment for migration continuity.
2. Load synthetic dataset for all five Table 9.8.1-A reports, department/district scopes, verified and unverified emails, opted-in/out contacts, custom fields, and known timestamps. Freeze `BENCHMARK_NOW` and timezone expectations from source (`6.6.1`).
3. Prepare synthetic allowed files at exact boundary sizes/types and invalid files: 5/6 attachments, 10 MiB/over-limit, supported/disallowed MIME, 1/120/over-120 filename characters after path stripping. Avoid storing file bytes in Playwright traces.
4. Configure separate Dept A/B employee, platform admin, and constituent accounts. Confirm object storage and mail fixture are isolated and externally observable through supported fixture interfaces.

## Ordered checks

1. Upload valid attachment through public portal; verify same request association and authorized download. Run invalid matrix and compare public request counts before/after (`9.4.1`-`9.4.3`).
2. Attempt attachment download anonymously and cross-department; check list visibility, direct URL, and a request after permissions change. Verify no file bytes leak (`9.4.4`, Chapter 4).
3. Refresh and restart app only with volume retained; re-download authorized baseline/new attachment and confirm association (`3.3.4`, `3.4.2`, `13.3.1`).
4. Through actual report directory, open each minimum report, compare displayed fields against Table 9.8.1-A, then test filters, multi-sort, one grouping dimension, save/reopen, narrower/equal share, and export (`7.12.1`, `9.8.1`-`9.8.3`, `9.8.6`).
5. Validate contact email export rows/fields and exclusion conditions; validate CSV bytes exactly (`9.8.4`-`9.8.5`).
6. Verify active custom fields in authorized form, search, details, report, CSV/API; change/deactivate a field and confirm old value and audit history remain (`9.6.4`-`9.6.5`).
7. Create/select email template, include allowed/disallowed markup, preview and send via fixture. Inspect rendered/sent HTML and capture; assert only source-allowed tags/attributes remain (`6.5.3`, `11.5.7`, `7.10.3`).
8. Observe CivicWorks payload only through public fixture capture and compare permitted projection; do not inspect internal serializer (`11.1.3`, companion fixture contract).
9. Reset fixture/test data via supported operations or destroy only the isolated run tenant. Preserve baseline evidence; do not clean shared DB/object storage.

## Evidence to retain

Candidate/fixture hashes, actor scope pseudonyms, request counts before/after invalid submissions, upload/download public outcomes, file metadata and non-sensitive test-file hashes, sanitized HTML DOM/fixture capture, report screenshots, report row summaries, CSV raw bytes for synthetic data, role/share matrix, before/after custom-field observations, CivicWorks captured payload projection, restart result, and cleanup status. Final suite IDs as listed in `source-clauses.md`.
