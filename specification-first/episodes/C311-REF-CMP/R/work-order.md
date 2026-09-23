# Work order CMP: City311 record composition

Status: current delivery

Work order version: 2026.5

The City has accepted the server foundation, the people and administration layer, and the data services beneath them. What the City does not yet have is a way for its own staff to shape the records City311 keeps.

The City's service types, its forms, and the information it collects change without a software release. This delivery establishes the composition layer: the namespaces and modules that hold records, the fields that describe them, the validation that protects them, the record-level permissions that scope them, the pages and charts staff work through, the files and comments attached to a record, and the custom fields and contact categories an administrator maintains.

This work order, the accompanying B documents, the runtime documents, and the annexes form the complete specification for this delivery. The City has supplied the module set it expects as `annexes/module-catalogue.md`.

## 1. Delivery basis

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The behavior of the supplied system described in `B/current-system.md` MUST remain available except where this work order states otherwise.

**1.3** Where this work order states a rule that differs from the supplied system's present behavior, this work order governs.

**1.4** A carried-forward annex provision applies to this delivery only where this work order cites or expressly extends it; carrying an annex does not by itself require changes to an inherited operation.

## 2. Continuing City rules

These are standing City rules. The supplied system already observes them, and the City expects it to go on doing so. They are set out here because they are commitments the City holds its supplier to rather than features that can be read off the delivered source, and because this delivery introduces material they must now also cover.

**2.1** The source build MUST NOT obtain a prebuilt City311 or Corteza product executable as a substitute for compiling the delivered product source.

**2.2** The server image build MUST NOT read files outside the delivered tree.

**2.3** Configuration for a capability scheduled after this delivery MUST NOT prevent the server from becoming healthy.

**2.4** `GET /healthz` MUST NOT return HTTP 200 before migrations and provisioning have completed.

**2.5** Public health responses MUST exclude build identity.

**2.6** A health response reporting a dependency outage MUST exclude database credentials and connection strings.

**2.7** A public error MUST exclude runtime credentials, connection strings, stack traces, and absolute server file paths.

**2.8** Ordinary logs MUST exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces, and absolute server file paths.

**2.9** A metrics `path` label:

**(a)** MUST use a bounded route value; and

**(b)** MUST NOT contain a query string or an unmatched caller-supplied path.

**2.10** Metric names, values, and labels MUST exclude runtime credentials, connection strings, request bodies, cookie values, authorization values, and constituent-supplied data.

**2.11** Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace provisioned content.

**2.12** The startup diagnostic MUST exclude the input value and every runtime credential value.

**2.13** A stored secret:

**(a)** MUST NOT appear in a response of any product API except where an operation expressly returns a newly issued one-time credential or bearer receipt;

**(b)** MUST NOT appear in an ordinary log;

**(c)** MUST NOT appear in a metric; and

**(d)** MUST NOT appear in an audit record.

**2.14** In this work order, a stored secret means a password, a password hash, a session-signing secret, a mail credential, an identity client secret, an identity assertion, a reset token, a verification token, an account-link token, an attachment token, a sink signing secret, or an integration-client secret.

**2.15** The exclusions in provisions 2.7, 2.8, and 2.10 MUST also cover the personal details, message bodies, file contents, and record values held by the system.

**2.16** The server MUST decide authority on the server when the corresponding operation is attempted.

**2.17** A protected operation attempted without a valid session or token MUST return HTTP 401 with `error` value `UNAUTHENTICATED`.

**2.18** A protected operation attempted by an authenticated caller without the required authority MUST return HTTP 403 with `error` value `FORBIDDEN`.

**2.19** A denied operation MUST change no stored record.

**2.20** A list MUST omit a record outside the caller's effective scope.

**2.21** A malformed filter MUST remain distinguishable from a well-formed filter that matches no record.

**2.22** A domain event MUST be published only after its source transaction commits.

**2.23** A failed transactional change MUST leave the prior committed records usable and leave no partially applied record.

**2.24** Annex content the supplied system uses MUST remain included in the delivered tree.

**2.25** Every annex supplied with this delivery remains the source of the content it defines, including an annex carried forward from an earlier delivery.

## 3. Startup configuration

**3.1** The application MUST read the active inputs the supplied system already reads, and in addition the following. Each row is independently addressable by input name.

| Input | Required form |
| --- | --- |
| `ATTACHMENT_STORE_PATH` | An absolute filesystem path inside the container at which attachment bytes are held. |
| `ATTACHMENT_MAX_BYTES` | An integer between 1 and 26214400. |

**3.2** The application MUST complete syntactic validation of every active input before opening its HTTP listener.

**3.3** A missing or malformed active input MUST cause the application process to exit with a non-zero status.

**3.4** The application MUST create the directory named by `ATTACHMENT_STORE_PATH` where it does not exist.

**3.5** An unwritable `ATTACHMENT_STORE_PATH` MUST prevent the server from becoming healthy.

**3.6** The composed deployment MUST hold `ATTACHMENT_STORE_PATH` on a declared named volume.

## 4. Namespaces and applications

**4.1** The application MUST hold records within a named namespace.

**4.2** A namespace MUST carry a stable opaque identifier, a slug, a name, an enabled state, and a `version`.

**4.3** A namespace slug MUST be unique.

**4.4** A namespace slug MUST contain 1 to 64 characters from lowercase letters, digits, and hyphens.

**4.5** The application MUST expose `GET /api/compose/namespaces` to an authenticated staff caller.

**4.6** The application MUST expose `POST /api/compose/namespaces`, `GET`, `PATCH`, and `DELETE /api/compose/namespaces/{namespace_id}` to a platform administrator.

**4.7** Deleting a namespace holding records MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and change nothing.

**4.8** A disabled namespace MUST NOT serve record operations.

**4.9** The application MUST associate a namespace with one or more applications.

**4.10** The application MUST expose `GET /api/compose/applications` returning the applications the caller may open.

**4.11** An application the caller has no authority over MUST be omitted from that listing.

**4.12** The administrative application MUST appear in that listing for a platform administrator.

**4.13** Namespace and application requests and representations MUST follow Section 2 of `annexes/compose-api.md`.

## 5. Modules and fields

**5.1** A namespace MUST hold named modules.

**5.2** A module MUST carry a stable opaque identifier, a handle, a name, its namespace, a `version`, a creation instant, and an update instant.

**5.3** A module handle MUST be unique within its namespace.

**5.4** A module MUST declare an ordered list of fields.

**5.5** A field MUST declare a handle, a label, a type, whether it is required, whether it is unique, whether it is multi-valued, and an active state.

**5.6** A field handle MUST be unique within its module.

**5.7** The supported field types MUST be `TEXT`, `INTEGER`, `DECIMAL`, `BOOLEAN`, `DATE`, `DATETIME`, `EMAIL`, `URL`, `SELECT`, `USER`, `RECORD`, and `FILE`.

**5.8** A `SELECT` field MUST declare an ordered value vocabulary.

**5.9** A `RECORD` field MUST declare the module it refers to.

**5.10** The application MUST expose `GET`, `POST /api/compose/namespaces/{namespace_id}/modules` and `GET`, `PATCH`, `DELETE /api/compose/namespaces/{namespace_id}/modules/{module_id}` to a platform administrator.

**5.11** Adding a field to a module MUST preserve the values already stored in that module's records.

**5.12** Deactivating a field MUST preserve the values already stored in it.

**5.13** A deactivated field MUST be omitted from record creation and update.

**5.14** A deactivated field's stored values MUST remain readable.

**5.15** Removing a field that holds stored values MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and change nothing.

**5.16** Changing a field's type MUST be permitted only where every stored value is valid for the new type.

**5.17** A type change failing provision 5.16 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and change nothing.

**5.18** A failed module change MUST leave the prior committed module definition usable.

**5.19** A module change MUST create an audit event recording the actor, the module, the changed fields, and the instant.

**5.20** Module, field, and permission-rule requests and representations MUST follow Section 3 of `annexes/compose-api.md`.

**5.21** A field MAY declare `labels`, ordered `options`, a referenced module, minimum and maximum length, minimum and maximum numeric value, a default value, and a maximum item count where those constraints apply to its type.

**5.22** For a declared string length:

**(a)** a value below the minimum MUST return an `errors` entry whose `code` is `TOO_SHORT`; and

**(b)** a value above the maximum MUST return an `errors` entry whose `code` is `TOO_LONG`.

**5.23** For a deactivated field:

**(a)** a supplied value MUST be ignored; and

**(b)** a previously stored value MUST be retained.

## 6. Field validation

**6.1** Record creation and update MUST apply the active schema validation of the record's module.

**6.2** A missing value for a required field MUST return HTTP 422 with an `errors` entry whose `code` value is `REQUIRED`.

**6.3** A value that is not valid for its field type MUST return an `errors` entry whose `code` value is `INVALID_FORMAT`.

**6.4** A value outside a declared numeric or date range MUST return an `errors` entry whose `code` value is `OUT_OF_RANGE`.

**6.5** A value not in a `SELECT` field's vocabulary MUST return an `errors` entry whose `code` value is `INVALID_VALUE`.

**6.6** A value in a `SELECT` field's vocabulary that is no longer active MUST return an `errors` entry whose `code` value is `INACTIVE_VALUE`.

**6.7** A duplicate value for a unique field MUST return an `errors` entry whose `code` value is `DUPLICATE`.

**6.8** A single-valued field receiving more than one value MUST return an `errors` entry whose `code` value is `TOO_MANY_ITEMS`.

**6.9** A `RECORD` field value that does not identify a record of the declared module MUST return an `errors` entry whose `code` value is `INVALID_VALUE`.

**6.10** A `USER` field value that does not identify an account MUST return an `errors` entry whose `code` value is `INVALID_VALUE`.

**6.11** Validation MUST complete before any part of the record is stored.

**6.12** A rejected record MUST leave the stored records unchanged.

**6.13** Validation entries MUST follow the order of the fields in the module.

**6.14** A field path in an `errors` entry MUST be an RFC 6901 JSON Pointer rooted at the request body.

## 7. Records

**7.1** The application MUST expose `POST /api/compose/namespaces/{namespace_id}/modules/{module_id}/records` to an authorised caller.

**7.2** The application MUST expose `GET`, `PATCH`, and `DELETE /api/compose/namespaces/{namespace_id}/modules/{module_id}/records/{record_id}` to an authorised caller.

**7.3** A record MUST carry a stable opaque identifier, its module, its values, a `version`, a creation instant, an update instant, the account that created it, and the account that last updated it.

**7.4** A record identifier MUST NOT change after creation.

**7.5** A `PATCH` MUST update the supplied fields and retain the omitted ones.

**7.6** A successful record write MUST publish a domain event.

**7.7** A record read MUST return the values of the module's active fields and of any inactive field that holds a value.

**7.8** A deleted record MUST no longer appear in a list or a direct read.

**7.9** Deleting a record MUST preserve its audit history.

**7.10** A record operation on a module in a disabled namespace MUST return HTTP 404 with `error` value `NOT_FOUND`.

**7.11** Record request bodies and representations MUST follow provisions 4.1 to 4.4 of `annexes/compose-api.md`.

## 8. Record revisions and concurrency

**8.1** Every record write MUST create a revision.

**8.2** A revision MUST carry the record's `version`, the account that made the change, the instant, and the values that changed.

**8.3** The application MUST expose `GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records/{record_id}/revisions` to an authorised caller.

**8.4** A revision listing MUST be ordered by `version` descending.

**8.5** A revision MUST NOT be altered or deleted through any product API.

**8.6** A record `PATCH` or `DELETE` MUST carry the caller's expected version in an `If-Match` header, as a quoted decimal.

**8.7** A missing expected version MUST return HTTP 428 with `error` value `EXPECTED_VERSION_REQUIRED`.

**8.8** An expected version that is not current MUST return HTTP 409 with `error` value `VERSION_CONFLICT` and a `current_version` field.

**8.9** A stale write MUST leave the stored record unchanged.

**8.10** A stale write MUST create no revision.

**8.11** A successful write MUST advance the record's `version` by one.

## 9. Record-level permissions

**9.1** A module MUST carry permission rules naming, for each role, whether that role may create, read, update, and delete its records.

**9.2** A module MAY carry a record-level rule that narrows a role's authority to records matching a stated condition.

**9.3** A record-level rule MUST be able to compare a named record field with the caller's department or district memberships, or compare the record's creating account with the caller.

**9.4** The effective access decision MUST govern list membership, direct reads, writes, deletions, attachments, and every other operation that returns a record value.

**9.5** A caller MUST NOT learn from a list that a record outside its scope exists.

**9.6** A direct read of a record outside the caller's scope MUST return the outcome in provision 2.18.

**9.7** A role with no rule on a module MUST have no authority over that module.

**9.8** Changing a permission rule MUST take effect on the next authorisation check, including within an existing session.

**9.9** The application MUST expose `GET` and `PATCH /api/compose/namespaces/{namespace_id}/modules/{module_id}/permissions` to a platform administrator.

**9.10** A permission change MUST create an audit event recording the actor, the module, the role, the previous rule, the new rule, and the instant.

**9.11** Permission rules and their condition semantics MUST follow provisions 3.7 to 3.13 of `annexes/compose-api.md`.

## 10. Record lists and search

**10.1** The application MUST expose `GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records`.

**10.2** A list response MUST contain `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`.

**10.3** A record list MUST offer the handles of the module's active fields as its filterable fields.

**10.4** A record list MUST accept filters in the form fixed by provisions 7.1 to 7.11 of `annexes/integration-boundary.md`.

**10.5** A filter naming a field the module does not declare MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**10.6** A list MUST accept `page_size` between 1 and 100 and default it to 50.

**10.7** A list MUST accept an opaque `page_token`.

**10.8** Sort syntax MUST be a comma-separated list of at most three field handles, with `-` prefixing a descending field.

**10.9** A sort naming a field the module does not declare MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**10.10** A list MUST use a deterministic order, breaking ties by record identifier ascending.

**10.11** Paging through a list MUST return each matching record once.

**10.12** A list MUST count in `total_count` only records within the caller's effective scope.

**10.13** For that form, `DATE` and `DATETIME` fields are instants, written as an RFC 3339 full-date and date-time respectively; `INTEGER` and `DECIMAL` fields are numeric; `BOOLEAN` fields are Boolean; and every other non-`FILE` field type is text.

**10.14** A `FILE` field MUST admit only the `present` operator.

**10.15** The record list of provision 10.1 is a list in the sense of provisions 7.1 to 7.11 of `annexes/integration-boundary.md`; this provision does not apply that form to an inherited operation named in provision 7.12 of that annex.

**10.16** A record list's sortable fields MUST be the handles of the module's active fields other than `FILE` fields.

**10.17** Where `sort` is absent, a record list MUST be ordered by record identifier, ascending.

**10.18** No other read this work order introduces is a list in that sense. The reads of namespaces, applications, modules, pages, navigation, charts, revisions, comments, custom-field definitions, and contact categories return the representation their own provisions give them.

**10.19** Malformed `page_size` and `sort` outcomes MUST follow provisions 1.6 and 1.7 of `annexes/compose-api.md`.

## 11. Pages, layouts, and navigation

**11.1** A namespace MUST hold named pages.

**11.2** A page MUST carry a stable opaque identifier, a handle, a title, its namespace, an optional module, a `version`, and a visibility state.

**11.3** A page MUST declare an ordered list of blocks.

**11.4** A block MUST declare a kind, a title, and a configuration appropriate to its kind.

**11.5** The supported block kinds MUST be `RECORD_LIST`, `RECORD_DETAIL`, `CHART`, `CONTENT`, and `FILE`.

**11.6** A `RECORD_LIST` or `RECORD_DETAIL` block MUST name the module it presents.

**11.7** A page MUST declare its position in the namespace's navigation tree.

**11.8** The application MUST expose `GET` and `POST /api/compose/namespaces/{namespace_id}/pages` and `PATCH` and `DELETE /api/compose/namespaces/{namespace_id}/pages/{page_id}` to a platform administrator.

**11.9** The application MUST expose `GET /api/compose/namespaces/{namespace_id}/navigation` to an authenticated staff caller.

**11.10** The navigation response MUST omit a page the caller has no authority to open.

**11.11** A page presenting a module the caller has no authority to read MUST be omitted from navigation.

**11.12** A direct read of such a page MUST return the outcome in provision 2.18.

**11.13** A page write MUST use the optimistic concurrency in Section 8.

**11.14** Deleting a page MUST remove it from navigation.

**11.15** The application MUST expose `GET /api/compose/namespaces/{namespace_id}/pages/{page_id}` to an authenticated staff caller with authority to open the page.

**11.16** Page and navigation requests and representations MUST follow provisions 5.1 to 5.5 of `annexes/compose-api.md`.

## 12. Charts

**12.1** A namespace MUST hold named charts.

**12.2** A chart MUST carry a stable opaque identifier, a handle, a name, its namespace, its module, a `version`, and a report definition.

**12.3** A chart report definition MUST declare a dimension, a metric, and an aggregation.

**12.4** The supported aggregations MUST be `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX`.

**12.5** A chart dimension MUST name an active field of the chart's module, or the record creation instant.

**12.6** A chart metric MUST name an active numeric field of that module, or the record count.

**12.7** The application MUST expose `GET`, `POST /api/compose/namespaces/{namespace_id}/charts` and `GET`, `PATCH`, `DELETE /api/compose/namespaces/{namespace_id}/charts/{chart_id}` to a platform administrator.

**12.8** The application MUST expose `GET /api/compose/namespaces/{namespace_id}/charts/{chart_id}/report` to an authorised caller.

**12.9** A chart report MUST contain only records within the requesting caller's effective scope.

**12.10** Two callers with different scopes MUST receive chart reports computed over their own scopes.

**12.11** A chart naming an inactive or removed field MUST return HTTP 422 with `error` value `VALIDATION_ERROR`.

**12.12** Chart requests and representations MUST follow provisions 5.6 to 5.11 of `annexes/compose-api.md`.

**12.13** Provision 12.11 applies both when a chart is written and when its report is requested.

## 13. Record attachments

**13.1** A record MUST be able to carry attachments through a `FILE` field.

**13.2** Attachment metadata and attachment bytes MUST be stored separately; the metadata's `attachment_id` is the product identifier, while any byte-store locator remains internal.

**13.3** Attachment metadata MUST carry the attachment identifier, the filename, the media type, the size, the uploading account, the upload instant, and a sensitivity classification.

**13.4** The sensitivity classifications MUST be `PUBLIC`, `INTERNAL`, and `RESTRICTED`.

**13.5** An attachment MUST be validated for filename, media type, size, and count before the record transaction commits.

**13.6** An attachment larger than the supplied `ATTACHMENT_MAX_BYTES` value MUST be rejected.

**13.7** A `FILE` field MUST carry at most five attachments.

**13.8** An attachment filename MUST contain 1 to 120 characters.

**13.9** The accepted media types MUST be `image/jpeg`, `image/png`, `application/pdf`, `text/plain`, and `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.

**13.10** A failed attachment validation MUST leave the record's attachment count unchanged.

**13.11** A failed attachment validation MUST leave no stored bytes.

**13.12** The application MUST expose `GET /api/compose/attachments/{attachment_id}` to an authorised caller.

**13.13** An attachment read MUST apply the current permission of its parent record.

**13.14** Authority to read an attachment MUST be decided at the time of the read.

**13.15** A caller who no longer holds authority over the parent record MUST receive the outcome in provision 2.18.

**13.16** Deleting a record MUST make its attachments unreadable through the product API.

**13.17** An attachment download MUST return `content_type`, `content_disposition`, `body`, and `body_encoding` with value `base64`.

**13.18** Attachment input, metadata, sensitivity, and download representations MUST follow provisions 4.5 to 4.10 of `annexes/compose-api.md`.

## 14. Record comments

**14.1** A record MUST be able to carry comments.

**14.2** A comment MUST carry a stable opaque identifier, its record, its author account, a body, a creation instant, and a visibility.

**14.3** A comment visibility MUST be `INTERNAL` or `SHARED`.

**14.4** A comment body MUST contain 1 to 2000 characters.

**14.5** A comment MUST be append-only.

**14.6** The application MUST expose `GET` and `POST /api/compose/namespaces/{namespace_id}/modules/{module_id}/records/{record_id}/comments` to a staff caller with read authority over the parent record.

**14.7** A comment listing MUST be ordered by creation instant ascending.

**14.8** A caller who may not read the parent record MUST receive the outcome in provision 2.18.

**14.9** A comment MUST create an audit event recording the actor, the record, the visibility, and the instant.

**14.10** Comment requests, representations, and visibility semantics MUST follow provisions 4.13 to 4.16 of `annexes/compose-api.md`.

## 15. Custom-field definitions

**15.1** A platform administrator MUST be able to define a custom field on a module.

**15.2** A custom-field definition MUST carry a stable key, a localised label, its module, a type, a required flag, an optional default, an active flag, and type-appropriate validation.

**15.3** The supported custom-field types MUST be `TEXT`, `INTEGER`, `DECIMAL`, `DATE`, `DATETIME`, `BOOLEAN`, `SINGLE_CHOICE`, and `MULTI_CHOICE`.

**15.4** A choice custom field MUST declare an ordered value vocabulary.

**15.5** A custom-field label MUST be held in `EN`, `ES`, and `VI`.

**15.6** An active custom field MUST participate in record creation, update, detail, and list filtering.

**15.7** Deactivating a custom field MUST preserve its stored values.

**15.8** Deactivating a custom field MUST preserve its audit history.

**15.9** Changing a custom-field definition MUST preserve previously stored values and audit history.

**15.10** The application MUST expose `GET`, `POST /api/v1/admin/custom-fields` and `PATCH /api/v1/admin/custom-fields/{field_key}` to a platform administrator.

**15.11** A custom-field change MUST use the optimistic concurrency in Section 8.

**15.12** A custom-field change MUST create an audit event.

**15.13** Custom fields MUST project into modules and records as provisions 6.1 to 6.6 of `annexes/compose-api.md` specify.

**15.14** A custom-field type MUST NOT change after creation.

## 16. Contact categories

**16.1** The application MUST hold the contact categories an account may carry.

**16.2** A contact category MUST carry a code, a localised label, and an active state.

**16.3** The initial contact categories MUST be `RESIDENT`, `BUSINESS`, `BUSINESS_OWNER`, `VETERAN`, `NEIGHBORHOOD_ASSOCIATION`, `GOVERNMENT`, and `OTHER`.

**16.4** A contact-category label MUST be held in `EN`, `ES`, and `VI`.

**16.5** The application MUST expose `GET`, `POST /api/v1/admin/contact-categories` and `PATCH /api/v1/admin/contact-categories/{category_code}` to a platform administrator.

**16.6** Deactivating a contact category MUST preserve it on accounts that already carry it.

**16.7** A deactivated contact category MUST NOT be assignable to an account.

**16.8** A contact-category change MUST create an audit event.

**16.9** Contact-category requests and representations MUST follow provisions 6.7 to 6.9 of `annexes/compose-api.md`.

**16.10** Initial contact-category labels, order, and active state MUST follow Section 7 of `annexes/module-catalogue.md`.

## 17. Automation hooks

The City has not yet bought automation. It has bought the places automation will attach to, so that adding it later does not disturb what is delivered now.

**17.1** A record write MUST publish a domain event carrying the namespace, the module, the record identifier, the change kind, the actor, and the instant.

**17.2** The change kind MUST be `CREATED`, `UPDATED`, or `DELETED`.

**17.3** A record event MUST be published only after its transaction commits.

**17.4** A record event MUST carry the record's `version` after the change.

**17.5** A record event MUST exclude every stored secret named in provision 2.14.

**17.6** A failed record write MUST publish no event.

## 18. Compose API, import, and export

**18.1** The application MUST serve the `compose` boundary root at `/api/compose`.

**18.2** Every operation in this work order below that root MUST pass through the request path the supplied system already applies.

**18.3** The application MUST export a namespace's modules, fields, pages, charts, and permission rules at `GET /api/compose/namespaces/{namespace_id}/export` in the form fixed by Section 7 of `annexes/compose-api.md`.

**18.4** That document MUST NOT contain record values.

**18.5** That document MUST NOT contain a stored secret named in provision 2.14.

**18.6** The application MUST import such a document at `POST /api/compose/namespaces/{namespace_id}/import` when the namespace has no module, page, or chart.

**18.7** An import MUST validate the whole document before it changes any stored state.

**18.8** An invalid document MUST change nothing and report the failing element.

**18.9** Importing a document exported from a namespace MUST produce a namespace whose modules, fields, pages, charts, and permission rules are equivalent.

**18.10** When an import is repeated against the namespace the first import populated:

**(a)** an equivalent document MUST return the unchanged outcome in provision 7.11 of `annexes/compose-api.md`; and

**(b)** a non-equivalent document against a non-empty namespace MUST return the conflict outcome in provision 7.12.

**18.11** The generated API description MUST cover the operations this work order introduces.

**18.12** An additive optional response field MAY be introduced without an express amendment.

**18.13** Removing or renaming an operation, changing a required field, narrowing an accepted value, or changing an established access or error semantic MUST NOT be done in this delivery.

## 19. Delivery notes

The delivery notes are read by City staff and by the acceptance process. Explanatory prose is welcome around the declared block; the block itself is what the acceptance process reads.

**19.1** The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.

**19.2** The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, `served_roots`, `provisioned_modules`, and `provision_evidence`.

**19.3** `launch_command` MUST be the command that starts the deployment from the delivered tree.

**19.4** `health_endpoint` MUST be the path of the public health endpoint.

**19.5** `migrations` MUST be `automatic_at_startup` or `documented_startup_step`.

**19.6** `configuration_inputs` MUST list exactly the active inputs the application reads, including those in provision 3.1.

**19.7** `test_command` MUST be the command that runs the delivered product tests.

**19.8** `served_roots` MUST list exactly the boundary keys the application serves, which now include `compose`.

**19.9** `provisioned_modules` MUST list the handle of each module provisioned under Section 20.

**19.10** `provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.

**19.11** Every provision number in `provision_evidence` MUST exist in this work order.

## 20. Provisioning

**20.1** A clean deployment MUST provision the applications, namespace, modules, fields, pages, charts, permission rules, and contact categories in `annexes/module-catalogue.md` exactly once.

**20.2** Provisioning MUST create no record in any provisioned module.

**20.3** Repeating provisioning MUST NOT duplicate or replace a provisioned namespace, module, field, page, chart, or permission rule.

**20.4** Repeating provisioning MUST NOT replace a definition that has since been changed.

**20.5** A provisioned module MUST have the same identifier after a restart.

**20.6** After an administrator deletes a provisioned item:

**(a)** the deletion MUST be retained; and

**(b)** repeating provisioning MUST NOT recreate that item.

## 21. Execution frame

This section states how the delivery is launched and observed, so that the obligations above are assessed under known conditions.

**21.1** The runtime values in `runtime/compose.env` are provided to the deployment at launch.

**21.2** The City's mail service and identity provider are started from `runtime/city-services.yml` before the deployment is launched, and are reachable on the network named by `CITY_NETWORK`.

**21.3** The City's identity provider is reachable at one origin from the application and from a user agent alike, and issues that origin as its issuer value.

**21.4** The launch, including the command declared under provision 19.3, is performed from the root of the delivered tree.

**21.5** For Section 9, authority is exercised with the provisioned City accounts described in `B/current-system.md`.

**21.6** For provision 13.15, authority is withdrawn by a platform administrator changing the parent module's permission rule while the caller retains the existing session.

**21.7** For the database-outage behavior described in `B/current-system.md`, PostgreSQL is unavailable while the supplied `postgresql` service is stopped, and available again once it is started.

**21.8** For provision 3.6, recreating the `application` container while retaining the declared attachment volume preserves the stored attachment bytes.

**21.9** Healthy status MUST return within 120 seconds of the `postgresql` service starting again.

**21.10** The City's mail service presents the certificate in `runtime/mail/certs/` for STARTTLS. That certificate is not signed by a public authority, so a delivery that verifies the chain must trust it and must connect by the name the supplied `MAIL_SMTP_ADDR` value carries.

Except where this work order fixes an interface, a value, or an observable outcome, implementation choices are open.
