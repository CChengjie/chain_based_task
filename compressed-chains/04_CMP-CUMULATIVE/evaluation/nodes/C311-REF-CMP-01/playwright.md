# C311-REF-CMP-01 Playwright plan

## UI Playwright

The source requires staff administration views for custom fields/categories (12.2.1) and an administrator ability to add them (7.12.2, 7.8.5). Exercise those through the actual browser UI as a platform administrator. Use role/name locators for the fields and controls exposed by the candidate. Do not score a specific menu label, page URL, component framework, or builder layout unless the source fixes it.

Recommended browser cases:

- `CMP01-BEH-03`: add/rename a category, use it on a contact, and attempt to retire it while in use.
- `CMP01-BEH-04`: add one representative TEXT field with required/default/validation/localized label, then exercise the administrator-visible saved definition.
- `CMP01-BEH-05/06`: create/update a record through the authorized customer form and verify the active custom field in form, detail, search, report/export surfaces; edit/deactivate the definition and verify historic value/audit remain.
- `CMP01-BEH-07`: repeat the field operation with a role lacking permission and with an out-of-scope actor.

## Playwright APIRequestContext

Use `APIRequestContext` for public API reads/writes when the supplied API contract defines the operation. Do not invent a custom-field endpoint. Where the source does not give an operation path, browser behavior is primary and the exposed integration/export APIs in Chapter 11 are used only as their own specified operations.

## Limits

A single representative browser field test does not cover every field type/projection. Final acceptance needs a parameterized matrix over all eight types and all 9.6.4 surfaces, using public interfaces. Automated accessibility is supplemental; no DOM/source inspection may stand in for user-observable behavior.
