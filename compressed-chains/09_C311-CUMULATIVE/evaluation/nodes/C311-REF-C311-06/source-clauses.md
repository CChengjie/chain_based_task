# C311-06 source clauses

Node increment: department/district/customer scope, constituents, origin classes and scope-override audit.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 4.1.1/Table 4.1.1-A, 4.2.1-4.2.4, 4.3.1-4.3.3 | DELTA | Staff role and membership determine record access; submitted request has owning department/optional district; cross-scope omitted and direct access denied; admin override requires reason and audit. |
| 3.3.6 | INHERITED | New feature preserves baseline department/district boundaries. |
| 7.8.1, 9.1.1-9.1.3, 9.2.1-9.2.4, 9.3.1-9.3.4 | DELTA | Constituent/profile and relationship fields, historical address/phone snapshots, origin class defaults/override audit, relationships/view grants/notifications. |
| 9.7.1-9.7.3 | DELTA | Events are immutable, actor/time/source/changed values captured; access/export is role-scoped. |
| Internal permission data model | PREREQUISITE | Do not score table/schema/layout; assert public list/detail/API outcome. |

Final-ref: `Authentication and role scope`, `Staff request lifecycle`, `Reports, exports, audit and privacy`.
