# City311 record composition delivery notes

The declaration below is the machine-readable delivery record for work order CMP. It replaces the data
services and API gateway delivery's declaration.

This delivery adds the compose boundary root: namespaces and applications, modules and fields, field
validation, records with revisions and optimistic concurrency, record-level permissions, record lists
in the City's filter form, pages and navigation, charts, record attachments, record comments,
custom-field definitions, contact categories, record events, and namespace export and import. It
provisions the City's starting module catalogue.

```yaml
launch_command: docker compose --env-file ../../runtime/compose.env up --build -d
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - APP_BASE_URL
  - HTTP_ADDR
  - DATABASE_URL
  - LOG_LEVEL
  - HTTP_METRICS
  - HTTP_METRICS_NAME
  - HTTP_METRICS_USERNAME
  - HTTP_METRICS_PASSWORD
  - SESSION_SECRET
  - SEED_STAFF_PASSWORD
  - MAIL_SMTP_ADDR
  - MAIL_SMTP_USERNAME
  - MAIL_SMTP_PASSWORD
  - MAIL_SENDER
  - OIDC_ISSUER_URL
  - OIDC_CLIENT_ID
  - OIDC_CLIENT_SECRET
  - SAML_METADATA_URL
  - SAML_ENTITY_ID
  - GATEWAY_SINK_SECRET
  - OAUTH_AUDIENCE
  - EXPORT_PAGE_SIZE_DEFAULT
  - ATTACHMENT_STORE_PATH
  - ATTACHMENT_MAX_BYTES
test_command: make test
served_roots:
  - city311
  - gateway
  - documentation
  - compose
provisioned_modules:
  - department_contact
  - service_area
provision_evidence:
  - provisions: ["1.1", "1.2", "1.3", "1.4"]
    evidence: The delivered tree; server/app/routes.go keeps every accepted operation registered.
  - provisions: ["2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.11"]
    evidence: Dockerfile; docker-compose.yml; server/app/server.go (prepareStore); server/app/compose_store.go (Prepare)
  - provisions: ["2.7", "2.8", "2.9", "2.10", "2.12", "2.13", "2.14", "2.15"]
    evidence: server/app/gateway.go (errorBoundary); server/app/compose_http.go (composeAudit keeps record values and comment bodies out of audit values)
  - provisions: ["2.16", "2.17", "2.18", "2.19", "2.20", "2.21", "2.22", "2.23"]
    evidence: server/app/compose_http.go (mayAtAll, mayOn, cmpRecordList, stageRecordEvent)
  - provisions: ["2.24", "2.25"]
    evidence: server/app/composedata/translation-catalogue.json (unmodified copy of the supplied annex)
  - provisions: ["3.1", "3.2", "3.3", "3.4", "3.5", "3.6"]
    evidence: server/app/config.go; server/app/compose_store.go (Prepare); Dockerfile; docker-compose.yml (attachment_data)
  - provisions: ["4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "4.7", "4.8", "4.9", "4.10", "4.11", "4.12", "4.13"]
    evidence: server/app/compose_http.go (cmpNamespace*, cmpApplicationList)
  - provisions: ["5.1", "5.2", "5.3", "5.4", "5.5", "5.6", "5.7", "5.8", "5.9", "5.10", "5.11", "5.12", "5.13", "5.14", "5.15", "5.16", "5.17", "5.18", "5.19", "5.20", "5.21", "5.22", "5.23"]
    evidence: server/app/compose_http.go (buildFields, cmpModule*)
  - provisions: ["6.1", "6.2", "6.3", "6.4", "6.5", "6.6", "6.7", "6.8", "6.9", "6.10", "6.11", "6.12", "6.13", "6.14"]
    evidence: server/app/compose_values.go (validate, checkField, checkScalar)
  - provisions: ["7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "7.7", "7.8", "7.9", "7.10", "7.11"]
    evidence: server/app/compose_http.go (cmpRecord*)
  - provisions: ["8.1", "8.2", "8.3", "8.4", "8.5", "8.6", "8.7", "8.8", "8.9", "8.10", "8.11"]
    evidence: server/app/compose_http.go (writeRevision, cmpRevisionList, requireIfMatch)
  - provisions: ["9.1", "9.2", "9.3", "9.4", "9.5", "9.6", "9.7", "9.8", "9.9", "9.10", "9.11"]
    evidence: server/app/compose_http.go (RoleRule, mayOn, cmpPermissions*)
  - provisions: ["10.1", "10.2", "10.3", "10.4", "10.5", "10.6", "10.7", "10.8", "10.9", "10.10", "10.11", "10.12", "10.13", "10.14", "10.15", "10.16", "10.17", "10.18", "10.19"]
    evidence: server/app/compose_values.go (parseRecordFilters, parseRecordSort, sortRecords); server/app/compose_http.go (cmpRecordList); server/app/compose_test.go
  - provisions: ["11.1", "11.2", "11.3", "11.4", "11.5", "11.6", "11.7", "11.8", "11.9", "11.10", "11.11", "11.12", "11.13", "11.14", "11.15", "11.16"]
    evidence: server/app/compose_pages.go (cmpPage*, pageOpenable, cmpNavigation)
  - provisions: ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7", "12.8", "12.9", "12.10", "12.11", "12.12", "12.13"]
    evidence: server/app/compose_pages.go (validateChart, cmpChart*, cmpChartReport)
  - provisions: ["13.1", "13.2", "13.3", "13.4", "13.5", "13.6", "13.7", "13.8", "13.9", "13.10", "13.11", "13.12", "13.13", "13.14", "13.15", "13.16", "13.17", "13.18"]
    evidence: server/app/compose_values.go (checkFiles); server/app/compose_http.go (persistAttachments, cmpAttachmentRead)
  - provisions: ["14.1", "14.2", "14.3", "14.4", "14.5", "14.6", "14.7", "14.8", "14.9", "14.10"]
    evidence: server/app/compose_http.go (cmpComment*)
  - provisions: ["15.1", "15.2", "15.3", "15.4", "15.5", "15.6", "15.7", "15.8", "15.9", "15.10", "15.11", "15.12", "15.13", "15.14"]
    evidence: server/app/compose_pages.go (cmpCustomField*); server/app/compose_store.go (EffectiveFields)
  - provisions: ["16.1", "16.2", "16.3", "16.4", "16.5", "16.6", "16.7", "16.8", "16.9", "16.10"]
    evidence: server/app/compose_pages.go (cmpCategory*); server/app/city_http.go (profileUpdate); server/app/importer.go
  - provisions: ["17.1", "17.2", "17.3", "17.4", "17.5", "17.6"]
    evidence: server/app/compose_http.go (stageRecordEvent); server/app/events.go; server/app/data_http.go (eventList)
  - provisions: ["18.1", "18.2", "18.3", "18.4", "18.5", "18.6", "18.7", "18.8", "18.9", "18.10", "18.11", "18.12", "18.13"]
    evidence: server/app/gateway.go (servedRoots); server/app/compose_http.go (registerComposeRoutes); server/app/compose_pages.go (buildNamespaceDocument, cmpNamespaceImport)
  - provisions: ["19.1", "19.2", "19.3", "19.4", "19.5", "19.6", "19.7", "19.8", "19.9", "19.10", "19.11"]
    evidence: DELIVERY-NOTES.md
  - provisions: ["20.1", "20.2", "20.3", "20.4", "20.5", "20.6"]
    evidence: server/app/compose_store.go (provisionCatalogue, claimProvision)
  - provisions: ["21.1", "21.2", "21.3", "21.4", "21.5", "21.6", "21.7", "21.8", "21.9", "21.10"]
    evidence: docker-compose.yml; mail-trust.crt; runtime/compose.env
```

`launch_command` runs from the delivered `B/customer-system/` directory, beside the supplied `runtime/`
directory, after the City's own services have been started from `runtime/city-services.yml`.

## Composition interface summary

The normative request and response shapes are fixed by `annexes/compose-api.md`. The principal forms are:

- A record write carries `{"values": {...}}`; validation pointers are `/values/<field handle>`.
- A `FILE` field value is an array. A new attachment is `{"filename", "media_type", "sensitivity",
  "content_base64"}`; an attachment the record already carries is kept with `{"attachment_id"}`.
- A permission rule is `{"create", "read", "update", "delete", "condition"}`, where `condition` is
  `{"kind": "department" | "district", "field": <handle>}` or `{"kind": "creator"}`.
- A chart's metric `count` is the record count; its dimension `created_at` is the creation instant,
  bucketed by UTC day.
- A namespace document is read at `GET /api/compose/namespaces/{namespace_id}/export` and loaded at
  `POST /api/compose/namespaces/{namespace_id}/import`.
- Labels are returned in the language chosen by `?language=`, then the language cookie, then `EN`.
