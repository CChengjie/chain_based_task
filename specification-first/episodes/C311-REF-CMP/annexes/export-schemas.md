# City311 export schemas

Schema version: 2026.2

This annex fixes the CSV exports the accepted system already produces: the audit-event export and the contact export described in `B/current-system.md`. It is an accepted boundary carried forward unchanged in substance, and the obligation to keep producing these exports comes from the work order's delivery-basis provision.

Numbered provisions are independently addressable. Each column-table row is one atomic column contract and can be cited by its header name. The order shown is the emitted column order, and each name shown is the exact header value.

## 1. Column schemas

**1.1** The `audit-events` export MUST emit exactly the following columns, in the order shown. Each row is independently addressable by its header name.

| Position | Header | Value |
| ---: | --- | --- |
| 1 | `event_id` | Stable opaque audit-event identifier. |
| 2 | `entity_type` | Audited entity type. |
| 3 | `entity_id` | Audited entity identifier. |
| 4 | `event_type` | Audit event type. |
| 5 | `actor_type` | `constituent`, `staff`, `integration_client`, or `system`. |
| 6 | `actor_id` | Actor identifier, or the empty field where no actor is identified. |
| 7 | `occurred_at` | UTC RFC 3339 timestamp. |
| 8 | `source_channel` | Source channel of the operation. |
| 9 | `before_values` | Compact JSON object of changed fields before the operation, or `{}`. |
| 10 | `after_values` | Compact JSON object of changed fields after the operation, or `{}`. |
| 11 | `correlation_id` | Correlation identifier of the request that caused the event. |

**1.2** The `contact-emails` export MUST emit exactly the following columns, in the order shown. Each row is independently addressable by its header name.

| Position | Header | Value |
| ---: | --- | --- |
| 1 | `email` | Constituent verified email address. |
| 2 | `display_name` | Constituent display name. |
| 3 | `contact_category` | Constituent contact-category value. |
| 4 | `preferred_language` | `EN`, `ES`, or `VI`. |

**1.3** A value the work order excludes from an audit record MUST NOT appear in `before_values` or `after_values`.

## 2. CSV representation

**2.1** The byte stream MUST be UTF-8 without a byte-order mark.

**2.2** The delimiter MUST be a comma.

**2.3** The first record MUST be the applicable header row in Section 1.

**2.4** Every record MUST end with CRLF, including the final record.

**2.5** Fields MUST be quoted and escaped according to RFC 4180.

**2.6** A timestamp MUST use RFC 3339 with a `Z` offset when it is in UTC.

**2.7** A JSON-valued field MUST be compact JSON.

**2.8** Object member names in a JSON-valued field MUST be ordered lexicographically, so that the same value has one representation.

**2.9** An export with no rows MUST be the header row alone.

## 3. Row order

**3.1** `audit-events` rows MUST be ordered by `occurred_at` ascending, then by `event_id` ascending.

**3.2** `contact-emails` rows MUST be ordered by `email` ascending, compared as lower case.
