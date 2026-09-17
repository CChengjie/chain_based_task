# C311-06 Playwright plan

**C31106-SCOPE-01:** Sign in as seeded staff from different departments/districts. Search/list then directly open the same in/out-of-scope request; test attempted read/write/comment and platform-admin override with and without reason. Assert user-readable denial, 403 for authenticated unauthorized API, and override audit.

**C31106-CONST-01:** Authorized constituent updates profile allowed fields, verifies new email before it replaces old, links/unlinks supported request relationships, and changes origin class only as department manager/admin with reason. Verify historical request snapshot remains unchanged, linked-view permissions and notifications match relation type/flags, and audit records old/new/reason/actor/time. No internal RBAC API/schema is an oracle.
