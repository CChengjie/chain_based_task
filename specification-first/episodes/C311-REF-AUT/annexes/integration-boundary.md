# City of Rivermont — City311 integration boundary

Boundary version: 2026.5

The City's records office and its reporting tools read City311 through the export API. The City's other systems send City311 signed messages through a sink. The City's staff filter lists, and its records office loads residents migrated from the City's previous system. All of these are fixed here so that a change on either side is a change to an agreed boundary rather than a surprise.

Numbered provisions are independently addressable. Each field-table row is one atomic field contract and can be cited by its field name.

## 1. Scope

**1.1** This annex governs five boundaries City311 serves in the delivery that supplies it: the export entities, the sink keys and their signature, the form of list filters and sorts, the import document, and the register of integration clients.

**1.2** An entity or sink key the City has not yet received is not described here and is not expected.

**1.3** Where the work order and this annex both state a rule for the same boundary, this annex fixes the exact form and the work order fixes the obligation.

## 2. Export entity `audit-events`

**2.1** An item MUST contain exactly the following fields. Each row is independently addressable by its field name.

| Field | Type | Content |
| --- | --- | --- |
| `event_id` | string | Stable opaque audit-event identifier. |
| `entity_type` | string | Audited entity type. |
| `entity_id` | string | Audited entity identifier. |
| `event_type` | string | Audit event type. |
| `actor_type` | string | `constituent`, `staff`, `integration_client`, or `system`. |
| `actor_id` | string or null | Actor identifier, or null where no actor is identified. |
| `occurred_at` | string | RFC 3339 instant with a `Z` offset. |
| `source_channel` | string | Source channel of the operation. |
| `correlation_id` | string | Correlation identifier of the request that caused the event. |
| `before_values` | object | Changed fields before the operation, or `{}`. |
| `after_values` | object | Changed fields after the operation, or `{}`. |

**2.2** Items MUST be ordered by `event_id` ascending.

**2.3** `updated_since` MUST be compared against `occurred_at`.

## 3. Export entity `accounts`

**3.1** An item MUST contain exactly the following fields. Each row is independently addressable by its field name.

| Field | Type | Content |
| --- | --- | --- |
| `account_id` | string | Stable opaque account identifier. |
| `actor_type` | string | `staff` or `constituent`. |
| `login_identifier` | string or null | Local login identifier, or null for an account that signs in only through a federated provider. |
| `email` | string | Verified email address. |
| `display_name` | string | Display name. |
| `preferred_language` | string | `EN`, `ES`, or `VI`. |
| `active` | boolean | Whether the account may sign in. |
| `roles` | array of string | Application role keys held by the account. |
| `department_codes` | array of string | Department codes, empty for a resident. |
| `district_codes` | array of string | District codes, empty for a resident. |
| `contact_category` | string or null | Contact category, or null for staff. |
| `email_opt_out` | boolean or null | Opt-out value, or null for staff. |
| `created_at` | string | RFC 3339 instant with a `Z` offset. |
| `updated_at` | string | RFC 3339 instant with a `Z` offset. |

**3.2** Items MUST be ordered by `account_id` ascending.

**3.3** `updated_since` MUST be compared against `updated_at`.

**3.4** A password, a password hash, a session value, or a federated subject MUST NOT appear in this entity.

## 4. Sink keys

**4.1** The sink keys City311 serves MUST be exactly the following. Each row is independently addressable by its sink key.

| Sink key | Sender | Purpose |
| --- | --- | --- |
| `records-office` | City records office | Acknowledges receipt of an export the office has loaded. |

**4.2** A `records-office` message MUST contain `message_id`, `export_entity`, `generated_at`, and `row_count`.

**4.3** A message failing provision 4.2 MUST be rejected with HTTP 422 after its signature has been accepted.

**4.4** A message rejected under provision 4.3 MUST be retained under the work order's sink retention rule. Its receipt MUST have a stable `receipt_id`; its `message_id` is null where that required member was absent.

## 5. Signature

**5.1** The signature MUST be the hex-encoded HMAC-SHA256 of the `X-Sink-Timestamp` value, a single `.`, and the exact request body.

**5.2** The key MUST be the deployment's sink signing secret.

**5.3** The comparison MUST be made in constant time.

## 6. Worked example

This example is illustrative. Where an example and a provision disagree, the provision governs.

A `records-office` message with timestamp `1789012345` and body:

```json
{"message_id":"mo_7731","export_entity":"audit-events","generated_at":"2026-09-20T09:41:07Z","row_count":412}
```

is signed over the byte string `1789012345.{"message_id":"mo_7731","export_entity":"audit-events","generated_at":"2026-09-20T09:41:07Z","row_count":412}` and sent as:

```
POST /api/gateway/sink/records-office
X-Sink-Timestamp: 1789012345
X-Sink-Signature: <hex hmac-sha256>
Content-Type: application/json
```

## 7. List filters

Every list City311 serves below `/api/v1` and `/api/gateway` accepts filters in one form, so that a City tool written against one list works against the next.

**7.1** A filter MUST be supplied as a `filter` query parameter, which MAY be repeated.

**7.2** A filter value MUST have the form `field:op:value`, where `field` and `op` contain no colon and `value` is everything after the second colon.

**7.3** The operators MUST be exactly the following. Each row is independently addressable by its operator.

| Operator | Meaning | Value |
| --- | --- | --- |
| `eq` | equal to | one value |
| `ne` | not equal to | one value |
| `lt` | less than | one value |
| `le` | less than or equal to | one value |
| `gt` | greater than | one value |
| `ge` | greater than or equal to | one value |
| `in` | equal to any of | one or more values separated by `,` |
| `present` | has a value, or has none | `true` or `false` |

**7.4** Within a value, a literal `,` MUST be written `\,` and a literal `\` MUST be written `\\`. No other escape exists.

**7.5** A value MUST be read according to the type of its field: an instant as RFC 3339, a Boolean as `true` or `false`, a number in decimal, and anything else as text.

**7.6** Every filter supplied MUST hold for a record to be listed. Two filters on the same field MUST both hold.

**7.7** `lt`, `le`, `gt` and `ge` MUST apply only to a numeric field or an instant.

**7.8** A filter naming a field the list does not offer, naming an operator not in provision 7.3, applying an operator to a field it does not apply to, or carrying a value that cannot be read as the field's type MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**7.9** That response MUST carry `failing_filter`, the zero-based position of the first failing `filter` parameter in the order the request supplied them.

**7.10** `applied_filters` MUST be an array holding one object per filter, in the order the request supplied them, each with `field`, `op`, and `value`.

**7.11** In `applied_filters`, `value` MUST be a JSON value of the field's type; for `in` it MUST be an array of such values, and for `present` a Boolean.

**7.12** The lists City311 serves, and the fields each offers, MUST be exactly the following. Each row is independently addressable by its list.

| List | Filterable fields | Sortable fields | Default sort |
| --- | --- | --- | --- |
| `GET /api/v1/staff/audit-events` | `entity_type`, `entity_id`, `event_type`, `actor_type`, `actor_id`, `occurred_at` | `occurred_at`, `entity_type`, `event_type` | `-occurred_at` |
| `GET /api/v1/admin/integration-clients` | `client_id`, `active` | `client_id`, `registered_at` | `client_id` |
| `GET /api/v1/admin/imports` | `model`, `status`, `created_at` | `created_at`, `status` | `-created_at` |
| `GET /api/gateway/sink/{sink_key}/messages` | `message_id`, `outcome`, `received_at` | `received_at` | `-received_at` |
| `GET /api/gateway/events` | `resource_type`, `resource_id`, `change_kind`, `occurred_at` | none | `occurred_at` descending, then `event_id` descending |

**7.13** Provision 7.12 is the complete inventory of lists in the delivery that supplies this annex. Every other read, including a read of a fixed set of records, a version history, the gateway's route and model listings, and the export, is not a list in this sense.

**7.14** A list whose sortable fields are `none` MUST reject every `sort`, and keeps the order given in its default-sort column.

A list introduced by a later delivery names its own filterable fields.

## 8. Import document

The City is retiring its previous resident system. Its records office exports residents from that system and loads them into City311.

**8.1** An import document MUST be UTF-8 JSON, sent with media type `application/json`.

**8.2** An import document MUST be an object with exactly the members `model` and `records`.

**8.3** `model` MUST be `resident_account`, the only model the City imports.

**8.4** `records` MUST be an array of objects, each holding exactly the following fields. Each row is independently addressable by its field name.

| Field | Required | Content |
| --- | --- | --- |
| `email` | Yes | Verified email address; the import key |
| `login_identifier` | Yes | Local login identifier under the accepted system's existing format and uniqueness rules |
| `display_name` | Yes | Display name |
| `contact_category` | Yes | An active contact category |
| `preferred_language` | No | `EN`, `ES`, or `VI`; `EN` where absent |
| `email_opt_out` | No | Boolean; `false` where absent |

**8.5** `email` MUST be the import key, compared case-insensitively.

**8.6** A record whose key matches an account an earlier import created MUST update that account to the record's values.

**8.7** A record whose key matches an account an import did not create MUST be rejected with `code` value `DUPLICATE` at that record's `email`.

**8.8** Two records in one document with the same key MUST be rejected with `code` value `DUPLICATE` at the second record's `email`.

**8.9** An account created by an import MUST hold no usable credential. The resident obtains one through the password-reset operation the accepted system already serves and then signs in with the imported `login_identifier`.

**8.10** An imported account MUST be a resident account holding no staff role.

**8.11** A position in an import document MUST be reported as an RFC 6901 JSON Pointer rooted at the document, such as `/records/12/email`.

**8.12** An import document MUST NOT exceed 10,000 records. A larger document MUST be rejected with `code` value `TOO_MANY_ITEMS` at `/records`.

## 9. Integration clients

The City's integration clients are City systems, operated by City departments under the City's own data-handling rules. City311 keeps its own record of which of them may call it.

**9.1** The integration clients registered on a clean deployment MUST be exactly the following. Each row is independently addressable by its client identifier.

| Client identifier | Operator | Granted scopes |
| --- | --- | --- |
| `city311-crm` | City311 configured client | `service_requests.write`, `crm.export`, `workflow.execute` |

**9.1.1** The identity provider's `city311-records-office` client is not entered in the product register, and the accepted system supplies no operation for adding it. Its token MUST receive `INVALID_CLIENT` in this delivery.

**9.2** A client granted `crm.export` MUST read every record of the entity it requests. The City does not narrow an integration client to a department, a district, or a class of account.

**9.3** A client's identifier MUST be taken from the `azp` claim of its token.
