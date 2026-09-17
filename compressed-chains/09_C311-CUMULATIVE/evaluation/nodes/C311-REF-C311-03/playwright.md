# C311-03 Playwright plan

**C31103-UI-01:** Resident adds permitted attachments, submits, then opens/downloads them as an authorized viewer; another role outside request scope cannot download. Exercise count/size/MIME/name limits through the real form. Invalid uploads must be rejected before request creation and leave other valid form input intact.

**APIRequestContext:** Use only the documented service-request POST body (11.6.5) for API attachment tests; there is no source-defined staging/receipt route. If the browser uses a staging step, assert only source outcomes: eventual atomic request creation, no orphan causing user-visible wrong state, permitted download, and byte/metadata persistence after app-only restart. Staging receipt IDs/expiry are not customer oracles.
