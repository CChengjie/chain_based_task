# OPS-03 Expected Results

- Clean and already-migrated baseline both reach ready state using the documented launch path.
- Existing seeded users can sign in and sign out; authorized staff can still find/open/create/update baseline constituent and request records. Existing clients retain the required authentication/permission behavior on unchanged baseline API endpoints.
- The before/after public record set and stable IDs are unchanged by migration replay; ownership, department membership, workflow definitions, attachment associations, history, and audit remain usable.
- Separate department- and district-boundary tests each show list/search omission and direct-access denial for out-of-scope actors, while in-scope controls remain allowed.
- Repeating migration makes no additional externally visible change.

Any changed/missing stable ID, broken association, lost file/history, authentication regression, or boundary leak fails. Exact SQL schema and migration table names are not scored.

Score migration repeatability/launch under OPS-03. CRUD, auth/API compatibility, workflow definitions, attachment/history, and access-boundary outcomes are inherited regression assertions attributed to their owning nodes; this node records their migrated-state results but does not add them again to the new-capability score.
