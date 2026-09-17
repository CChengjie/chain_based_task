# C311-09 check flow

## C31109-CONFIG-01 — brand and public content versioning
- **Source/status:** 7.1.1-7.1.6, 12.4.1-12.4.2 DELTA; platform-admin auth inherited.
- **Actor/seed:** platform admin and visitor; currently published version; disposable branding/content values.
- **Actions/oracle:** draft/edit, preview at three widths, inspect live before publish, publish, history, rollback.
- **Oracle:** preview differs while live remains unchanged; publish makes selected version public; rollback restores immediately previous published version; required font choices, logo alt, contrast and named content lifecycle hold.
- **Negative/side effects:** non-admin denied; unpublished content never public. Cleanup restore seed version.
- **Final ref:** `Configuration and administration`.

## C31109-CFG-02 — category/custom field
- **Source/status:** 7.8.5, 7.12.2, 9.1.1, 9.6.1-9.6.5, 15.1.1 DELTA.
- **Actor/seed:** admin; two contacts (one assigned to category/field value); authorized staff and report/export access.
- **Actions/oracle:** add/rename category; attempt deactivate while in-use; add custom field, enter value, search/report/export, edit/deactivate field.
- **Oracle:** exactly one active primary category; in-use category remains active until reassignment; field appears across every named surface and old values/audit survive changes.
- **Cleanup:** delete isolated definition only if supported; otherwise reset isolated seed. Final ref `Configuration and administration`.

## C31109-HELP-01 — contextual help
- **Source/status:** 7.13.1-7.13.2, 12.4.3, 15.4.1 DELTA.
- **Actions/oracle:** open each of the eight fixed help keys at its named surface; compare initial English exactly; verify content can be localized/versioned, work retained, and focus returns on close. See the exact key/surface/text oracle in `expected-results.md`.
- **Final ref:** `Configuration and administration`, `Browser compatibility`.
