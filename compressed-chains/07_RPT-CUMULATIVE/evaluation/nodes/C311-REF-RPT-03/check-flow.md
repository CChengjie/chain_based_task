# RPT-03 check flow

## RPT03-REPORT-01 — report UI and audit export
- **Source/status:** 12.2.1, 7.12.1, 9.8.1-9.8.6, 7.10.1, 9.7.1-9.7.3 DELTA for browser views.
- **Actor/seed:** staff roles in two departments/districts; known report rows and audit events; disposable saved report.
- **Actions/oracle:** execute reports, apply supported filters/group/sorts, save and export; filter/export audits under manager/admin roles; attempt audit edit.
- **Oracle:** reports match required catalog/fields; CSV exact 9.8.5; manager sees only department scope, admin all, audit immutable.
- **Side effects/cleanup:** saved report and exports isolated; don't modify seed audit. Final ref `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## RPT03-PRIV-01 — account deletion owner check
- **Source/status:** 9.7.5 DELTA if account surface exists.
- **Actor/seed:** disposable constituent with request and audit history.
- **Actions/oracle:** use named Account view/available supported operation, then verify de-identification and retained non-identifying request/audit through authorized public application surface.
- **Gap/negative:** if product offers no operation, report SOURCE GAP; never invent a privacy app or endpoint. Unauthorized actor cannot delete. Final ref `Reports, exports, audit and privacy`.
