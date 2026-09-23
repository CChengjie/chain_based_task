# City of Rivermont — City311 Compose interface

Interface version: 2026.2

This annex fixes the public JSON form of the accepted composition resources carried into this delivery. It does not prescribe tables, packages, algorithms, or identifiers beyond the observable interface.

Numbered provisions are independently addressable.

## 1. Common form

**1.1** A request and response body in this annex MUST be UTF-8 JSON with media type `application/json`.

**1.2** A collection read in this annex that is not a record list MUST return an object whose `items` member is an array.

**1.3** A creation request MUST reject an unknown member with HTTP 422 and `error` value `VALIDATION_ERROR`.

**1.4** A partial-update request MUST reject an unknown member and MUST retain every omitted mutable member.

**1.5** A `PATCH` at a namespace, module, page, chart, record, custom-field, or module-permission resource path MUST carry the caller's expected current version in `If-Match` as a quoted decimal. A missing value MUST return HTTP 428 with `error` `EXPECTED_VERSION_REQUIRED`; a non-current value MUST return HTTP 409 with `error` `VERSION_CONFLICT` and `current_version`; a successful change MUST advance the resource version by one. A permission change MUST govern the next authorisation check, including in an existing session.

**1.6** A malformed `page_size` on a record list MUST return HTTP 422 with `error` value `VALIDATION_ERROR`, `parameter` value `?page_size`, and an `errors` entry whose `field` is the empty string.

**1.7** A malformed or unsupported `sort` on a record list MUST return HTTP 422 with `error` value `INVALID_FILTER` and `parameter` value `?sort`.

**1.8** A localised Compose read MUST select `EN`, `ES`, or `VI` first from a supported `language` query value, then from the `city311_language` cookie, and otherwise use `EN`.

**1.9** A localised label with no non-empty text in the selected language MUST use its English text.

**1.10** An instant returned by the Compose interface MUST be an RFC 3339 string normalised to the `Z` offset.

## 2. Applications and namespaces

**2.1** `GET /api/compose/applications` MUST return each visible item with `application_id`, `handle`, `name`, and `namespace_ids`.

**2.2** A namespace representation MUST contain `namespace_id`, `slug`, `name`, `enabled`, `version`, `application_ids`, `created_at`, and `updated_at`.

**2.3** Namespace creation MUST accept `slug` and `name`, and MAY accept `enabled` and `application_ids`; omitted `enabled` is `true`, and omitted `application_ids` is `["app_staff"]`.

**2.4** Namespace update MUST accept any of `slug`, `name`, `enabled`, and `application_ids`.

## 3. Modules, fields, and permission rules

**3.1** A module representation MUST contain `module_id`, `namespace_id`, `handle`, `name`, `labels`, `fields`, `version`, `created_at`, and `updated_at`.

**3.2** Module creation MUST accept `handle`, `name`, `labels`, `fields`, and `permissions`; `handle` and `name` are required.

**3.3** Module update MUST accept `name`, `labels`, and `fields`; changing `handle` or supplying `permissions` through the module update operation MUST be rejected.

**3.4** A field object MUST contain `handle`, `label`, `type`, `required`, `unique`, `multi`, and `active`.

**3.5** A field object MAY contain `labels`, `options`, `ref_module_id`, `min_length`, `max_length`, `min`, `max`, `default`, `max_items`, and `custom_field_key` where applicable.

**3.6** Each entry in `options` MUST contain `value` and `active`; an option supplied without `active` is active.

**3.7** The `permissions` member MUST be an object keyed by one of the staff role keys in `B/current-system.md`.

**3.8** Each permission-rule value MUST contain Boolean `create`, `read`, `update`, and `delete` members and MAY contain `condition`.

**3.9** A condition MUST be `{"kind":"creator"}` or `{"kind":"department","field":"<field_handle>"}` or `{"kind":"district","field":"<field_handle>"}`.

**3.10** A `department` condition matches when the named record field contains one of the caller's department codes; a `district` condition matches when it contains one of the caller's district codes; and a `creator` condition matches when the caller created the record.

**3.11** A module created without `permissions` MUST grant create, read, update, and delete to `platform_administrator` and grant no other role.

**3.12** `GET .../permissions` MUST return `module_id`, `version`, and `rules`.

**3.13** `PATCH .../permissions` MUST accept `rules`, merging each supplied role rule into the existing rules; a role whose value is `null` loses its rule.

## 4. Records, revisions, files, and comments

**4.1** Record creation and update bodies MUST have the form `{"values":{<field_handle>:<value>}}`.

**4.2** Validation pointers for record values MUST therefore begin `/values/` followed by the RFC 6901 encoding of the field handle.

**4.3** A record representation MUST contain `record_id`, `namespace_id`, `module_id`, `values`, `version`, `created_at`, `updated_at`, `created_by`, and `updated_by`.

**4.4** A scalar field value MUST be a JSON scalar of its declared type; a multi-valued field MUST be an array of such values.

**4.5** A new attachment in a `FILE` value MUST be an object with `filename`, `media_type`, `sensitivity`, and `content_base64`.

**4.6** An existing attachment retained by an update MUST be represented as `{"attachment_id":"<identifier>"}` in the `FILE` value.

**4.7** Omitted attachment `sensitivity` MUST be read as `INTERNAL`.

**4.8** A `FILE` value returned in a record MUST be an array of metadata objects containing `attachment_id`, `filename`, `media_type`, `size`, `uploaded_by`, `uploaded_at`, and `sensitivity`.

**4.9** An attachment's byte-store identifier is internal; `attachment_id` is the stable product identifier for its metadata and download operation.

**4.10** An attachment sensitivity value is retained and returned in this delivery. Access is determined by the current permission on the parent record for all three sensitivity values.

**4.11** A revision-list response MUST contain `record_id` and `items`; each item MUST contain `version`, `change_kind`, `changed_by`, `changed_at`, and `changes`.

**4.12** `changes` MUST be an object keyed by changed field handle, with `before` and `after` members for each changed value.

**4.13** A comment creation body MUST contain `body` and `visibility`.

**4.14** A comment representation MUST contain `comment_id`, `record_id`, `author_id`, `body`, `visibility`, and `created_at`.

**4.15** A staff caller with read authority on the parent record MAY read and add either comment visibility in this delivery.

**4.16** `INTERNAL` and `SHARED` are retained classifications; a later resident-facing delivery may give `SHARED` an additional audience.

## 5. Pages, navigation, and charts

**5.1** A page representation MUST contain `page_id`, `namespace_id`, `handle`, `title`, `labels`, `module_id`, `visible`, `blocks`, `navigation_position`, `navigation_parent_id`, `version`, `created_at`, and `updated_at`.

**5.2** A page creation body MUST accept those mutable members and require `handle` and `title`; a page update MUST reject `handle`.

**5.3** A block MUST contain `kind`, `title`, `config`, and MAY contain `module_id`.

**5.4** A `CHART` block MUST name its chart as `chart_id` inside `config`.

**5.5** The navigation response MUST contain `namespace_id` and `items`; each navigation item MUST contain `page_id`, `handle`, `title`, `position`, and recursive `children`.

**5.6** A chart representation MUST contain `chart_id`, `namespace_id`, `handle`, `name`, `labels`, `module_id`, `version`, `report_definition`, `created_at`, and `updated_at`.

**5.7** `report_definition` MUST contain `dimension`, `metric`, and `aggregation`.

**5.8** The reserved dimension spelling for the record creation instant MUST be `created_at`, and the reserved metric spelling for record count MUST be `count`.

**5.9** A chart report MUST contain `chart_id`, `module_id`, `dimension`, `metric`, `aggregation`, and `rows`.

**5.10** Each report row MUST contain `dimension`, `value`, and `record_count`; rows MUST be ordered by the text form of `dimension`, with an absent dimension represented by `null`.

**5.11** A staff caller authorised to read at least one record of the chart's module is authorised to request its report; record-level conditions still determine which records contribute.

## 6. Custom fields and contact categories

**6.1** A custom-field representation MUST contain `field_key`, `module_id`, `labels`, `label`, `type`, `required`, `default`, `active`, `options`, `min_length`, `max_length`, `min`, `max`, `version`, `created_at`, and `updated_at`.

**6.2** A custom-field creation body MUST require `field_key`, `module_id`, `labels`, and `type`, and MAY contain the remaining mutable definition members.

**6.3** A custom-field update MUST reject `field_key` and `module_id` and MUST use `If-Match`.

**6.4** A custom field is projected after the module's declared fields, using `field_key` as its record-value handle; the key MUST be globally unique and MUST NOT equal a declared field handle of its module.

**6.5** `SINGLE_CHOICE` projects as a single-valued `SELECT`; `MULTI_CHOICE` projects as a multi-valued `SELECT`; the other custom-field types retain their names.

**6.6** A projected custom field MUST appear in a module read with `custom_field_key` equal to its key and MUST participate in the record `values` object.

**6.7** A contact-category representation MUST contain `code`, `labels`, `label`, `active`, and `updated_at`.

**6.8** Contact-category creation MUST require `code` and `labels` and MAY contain `active`; omitted `active` is `true`.

**6.9** Contact-category update MUST accept `labels` and `active`.

## 7. Namespace definition document

**7.1** `GET /api/compose/namespaces/{namespace_id}/export` MUST return the namespace definition document.

**7.2** `POST /api/compose/namespaces/{namespace_id}/import` MUST accept the namespace definition document.

**7.3** The document MUST contain exactly `format`, `modules`, `pages`, and `charts`, with `format` value `city311-compose-namespace/1`.

**7.4** A document module MUST contain `handle`, `name`, `fields`, and `permissions`, and MAY contain `labels`.

**7.5** A document field MUST use the field members in Section 3, replacing `ref_module_id` with `ref_module_handle` for a `RECORD` field.

**7.6** A document page MUST contain `handle`, `title`, `visible`, `blocks`, and `navigation_position`, and MAY contain `labels`, `module_handle`, and `navigation_parent_handle`.

**7.7** A document block MUST contain `kind`, `title`, and `config`, and MAY contain `module_handle`.

**7.8** A document chart MUST contain `handle`, `name`, `module_handle`, `dimension`, `metric`, and `aggregation`, and MAY contain `labels`.

**7.9** References in the document MUST use handles so that importing may allocate new opaque identifiers.

**7.10** The first import into a namespace that has no modules, pages, or charts MUST return `status` value `imported`.

**7.11** Repeating an equivalent document against the namespace it populated MUST return `status` value `unchanged` and MUST change nothing.

**7.12** Importing a non-equivalent document into a namespace that already has a module, page, or chart MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and change nothing.
