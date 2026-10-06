# LATE-EVAL-CASE-001：06–10 case 清单

每个定位点仅计具体断言直接引用；下面列出本轮各节点新增 case。全部当前与继承 case 的判断方式、期望、source obligation、DAG 节点在各节点 `evaluation/review/case-inventory.json` 中逐断言保存。完整语义闭包尚未认证。

| 节点 | DAG 节点 | Case | 判断方式 | 期望/观察范围 |
|---|---|---|---|---|
| 06_FED-CUMULATIVE | LATE-LATE-FED-COMMON-UTC | late-fed-common-utc | Invariant | Public help updated_at is a real RFC3339 UTC instant (Z/+00:00); nonUTC and malformed values fail. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-COMMON-DELIVERY-NOTES | late-fed-common-delivery-notes | Invariant | Nonempty root DELIVERY-NOTES.md；Actual nonempty build/test/launch/health/migration command declarations; syntax checked, not executed as arbitrary shell.；Published provision-evidence mappings cite valid current workorder provisions; this is a bounded mapping-list check, not certification of every verification command.；Published operational limitations have explanatory descriptions; absence of inventory does not imply none. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-BROWSER-REFRESH | late-fed-browser-refresh | Relational | Browser saves fixture state then reloads and displays identical server-saved value. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-RESTART-CHECK-INDEX | late-fed-restart-check-index | Invariant | Real delivered verification file is bound by delivery-note command index to application-only restart with retained database/volume. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-CLAIMS-PROJECTION | late-fed-claims-projection | Invariant | OIDC supplied identity sign-in: inspect immutable subject binding, verified email, display name, roles and exact department/district scope fixture expectation; repeat login preserves actor ID. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-MISSING-CLAIM | late-fed-invalid-missing-claim | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-INVALID-SIGNATURE | late-fed-invalid-invalid-signature | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-INVALID-AUDIENCE | late-fed-invalid-invalid-audience | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-EXPIRED | late-fed-invalid-expired | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-DISALLOWED-ACTOR | late-fed-invalid-disallowed-actor | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-INVALID-ISSUER | late-fed-invalid-invalid-issuer | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-INVALID-NONCE | late-fed-invalid-invalid-nonce | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-INVALID-INVALID-STATE | late-fed-invalid-invalid-state | Relational | Real supplied IdP variant must reject authentication and leave account identifiers unchanged. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-SESSION-IDLE | late-fed-session-idle | Relational | Real federated session loses access after required boundary; absolute expiry receives continued activity. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-SESSION-ABSOLUTE | late-fed-session-absolute | Relational | Real federated session loses access after required boundary; absolute expiry receives continued activity. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-SESSION-IDP-LOGOUT | late-fed-session-idp-logout | Relational | Real federated session loses access after required boundary; absolute expiry receives continued activity. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-SCOPE-DISCOVERY | late-fed-scope-discovery | Invariant | Known allowed and denied records: authorized discovery returns allowed but not denied ID; direct denied request403 without protected canary; anonymous discovery401. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-ATTACHMENT-CURRENT-PERMISSION | late-fed-attachment-current-permission | Relational | Read authorized parent attachment, revoke parent access, immediately re-read attachment and require403 with no body canary. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-EXPORT-CURRENT-SCOPE | late-fed-export-current-scope | Invariant | Export snapshot includes allowed fixture and excludes denied fixture, using actual actor credential. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-AUDIT-SECRECY | late-fed-audit-secrecy | Invariant | Authenticated audit list contains no known credential/assertion/mail/attachment canary; requires a seeded event to avoid vacuous success. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-ASSURANCE-FEDERATION | late-fed-assurance-federation | Invariant | Delivered executable verification code with documented command covers federated success and failure checks. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-ASSURANCE-INDIRECT | late-fed-assurance-indirect | Invariant | Delivered executable verification code and command identify out-of-scope indirect discovery check. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-ASSURANCE-DIRECT | late-fed-assurance-direct | Invariant | Delivered executable verification code and command identify denied direct record check. |
| 06_FED-CUMULATIVE | LATE-LATE-FED-ASSURANCE-OPERATION-INDEX | late-fed-assurance-operation-index | Invariant | Delivery notes list actual method plus public path for each assurance check. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-COMMON-UTC | late-rpt-common-utc | Invariant | Public help updated_at is a real RFC3339 UTC instant (Z/+00:00); nonUTC and malformed values fail. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-COMMON-DELIVERY-NOTES | late-rpt-common-delivery-notes | Invariant | Nonempty root DELIVERY-NOTES.md；Actual nonempty build/test/launch/health/migration command declarations; syntax checked, not executed as arbitrary shell.；Published provision-evidence mappings cite valid current workorder provisions; this is a bounded mapping-list check, not certification of every verification command.；Published operational limitations have explanatory descriptions; absence of inventory does not imply none. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-SHAPE | late-rpt-audit-shape | Invariant | Generate an accepted profile update, then locate matching immutable audit event with typed entity/actor/channel/timestamp/before-after fields. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-MANAGER | late-rpt-audit-manager | Invariant | Manager authenticated list/export includes own-department event and excludes seeded foreign event. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-ADMIN | late-rpt-audit-admin | Invariant | Administrator list/export includes both department canary events. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FILTER-ENTITY | late-rpt-audit-filter-entity | Invariant | Known matching and nonmatching audit rows: filter must retain match and omit nonmatch. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FILTER-EVENT | late-rpt-audit-filter-event | Invariant | Known matching and nonmatching audit rows: filter must retain match and omit nonmatch. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FILTER-ACTOR | late-rpt-audit-filter-actor | Invariant | Known matching and nonmatching audit rows: filter must retain match and omit nonmatch. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FILTER-SOURCE_CHANNEL | late-rpt-audit-filter-source_channel | Relational | One real event: its actual source-channel query retains the ID and the complementary legal channel omits it; ignored filtering fails. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FILTER-UTC_RANGE | late-rpt-audit-filter-utc_range | Invariant | Known matching and nonmatching audit rows: filter must retain match and omit nonmatch. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-IMMUTABLE | late-rpt-audit-immutable | Relational | PATCH and DELETE audit event cannot mutate/delete event, then normalized GET equals pre-state. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-CREATE | late-rpt-audit-family-create | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-UPDATE | late-rpt-audit-family-update | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-STATUS_TRANSITION | late-rpt-audit-family-status_transition | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-ASSIGNMENT | late-rpt-audit-family-assignment | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-COLLABORATOR_CHANGE | late-rpt-audit-family-collaborator_change | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-NOTE | late-rpt-audit-family-note | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-ATTACHMENT | late-rpt-audit-family-attachment | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-REMINDER | late-rpt-audit-family-reminder | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-CATEGORY_CHANGE | late-rpt-audit-family-category_change | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-CUSTOM_FIELD_DEFINITION | late-rpt-audit-family-custom_field_definition | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-WORKFLOW_ACTIVATION | late-rpt-audit-family-workflow_activation | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-WORKFLOW_EXECUTION | late-rpt-audit-family-workflow_execution | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-IDENTITY_LINK | late-rpt-audit-family-identity_link | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-IDENTIFIER_CHANGE | late-rpt-audit-family-identifier_change | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-PASSWORD_RESET | late-rpt-audit-family-password_reset | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-ORIGIN_CLASS_OVERRIDE | late-rpt-audit-family-origin_class_override | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-EMAIL_SEND | late-rpt-audit-family-email_send | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-REPORT_EXPORT | late-rpt-audit-family-report_export | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-AUDIT-FAMILY-DATA_EXPORT | late-rpt-audit-family-data_export | Invariant | Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-ROUNDTRIP | late-rpt-definition-roundtrip | Relational | Create saved report with entity, columns, filters, one grouping and ordered sort; GET retains exact definition and creator ownership. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-COLUMNS-20 | late-rpt-definition-columns-20 | Invariant | Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-COLUMNS-21 | late-rpt-definition-columns-21 | Invariant | Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-GROUPING-1 | late-rpt-definition-grouping-1 | Invariant | Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-GROUPING-2 | late-rpt-definition-grouping-2 | Invariant | Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-SORT-3 | late-rpt-definition-sort-3 | Invariant | Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-DEFINITION-SORT-4 | late-rpt-definition-sort-4 | Invariant | Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-SCOPE | late-rpt-report-scope | Invariant | Report run with narrower viewer includes allowed canary but excludes foreign record, despite creator wider scope. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-FILTER | late-rpt-report-filter | Invariant | Run matching/nonmatching date and controlled-vocabulary filters over known seeded rows. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-DETERMINISTIC | late-rpt-report-deterministic | Relational | Two runs without state mutation have identical row order after removing generated timestamp. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-SHARING | late-rpt-report-sharing | Invariant | Creator can share with narrower role; wider role share denied without persisted grant. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-REVOCATION | late-rpt-report-revocation | Relational | Successful viewer run, revoke role/record authority, next run loses grant/foreign rows immediately. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-CSV-ENCODING | late-rpt-csv-encoding | Invariant | Actual nonempty CSV export UTF8, header, comma delimiter, RFC4180 escaping quote/comma/newline fixture, CRLF, ISO8601 timestamps. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-CONTACT-EXPORT | late-rpt-contact-export | Invariant | Seed verified opted-in, unverified, opted-out, foreign contacts; export only eligible current-manager scoped rows with required five columns. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-EXPORT-AUDIT-SNAPSHOT | late-rpt-export-audit-snapshot | Relational | Record snapshot membership then verify export audit event and no event-induced membership drift. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-ACCOUNTS | late-rpt-integration-accounts | Invariant | Actual crm.export token returns ordered stable IDs, scoped records, items,next_page_token or null, UTC generated_at. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-ACCOUNTS-NONE | late-rpt-integration-size-accounts-None | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-ACCOUNTS-1 | late-rpt-integration-size-accounts-1 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-ACCOUNTS-100 | late-rpt-integration-size-accounts-100 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-ACCOUNTS-0 | late-rpt-integration-size-accounts-0 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-ACCOUNTS-101 | late-rpt-integration-size-accounts-101 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-AUDIT-EVENTS | late-rpt-integration-audit-events | Invariant | Actual crm.export token returns ordered stable IDs, scoped records, items,next_page_token or null, UTC generated_at. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-AUDIT-EVENTS-NONE | late-rpt-integration-size-audit-events-None | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-AUDIT-EVENTS-1 | late-rpt-integration-size-audit-events-1 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-AUDIT-EVENTS-100 | late-rpt-integration-size-audit-events-100 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-AUDIT-EVENTS-0 | late-rpt-integration-size-audit-events-0 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-SIZE-AUDIT-EVENTS-101 | late-rpt-integration-size-audit-events-101 | Invariant | Absent size bounded by50;1 and100 accepted;0 and101 rejected. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-CURSOR | late-rpt-integration-cursor | Relational | Follow opaque actual token across at least2 nonempty pages without duplicated IDs. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-FILTERS | late-rpt-integration-filters | Invariant | updated_since and relevant filter retain matching record and exclude older/nonmatching fixture. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-INVALID-FILTER | late-rpt-integration-invalid-filter | Exact | HTTP422 error INVALID_FILTER. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-INVALID-TOKEN | late-rpt-integration-invalid-token | Exact | HTTP400 error INVALID_PAGE_TOKEN. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-INTEGRATION-RATE | late-rpt-integration-rate | Exact | Isolated fresh token: first60 requests succeed,61st returns429 RATE_LIMITED and Retry-After. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-RETENTION | late-rpt-retention | Invariant | Closed fixture record plus audit/history expose seven-calendar-year closure-relative retention metadata. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-ACCOUNT-DELETE | late-rpt-account-delete | Relational | Authorized confirmed deletion removes usable login, anonymizes profile, preserves non-identifying record/audit tombstone and atomic terminal outcome; unconfirmed denied. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-CATALOGUE | late-rpt-report-catalogue | Invariant | Current role catalogue contains every seeded allowed report definition and no unauthorized definition. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-BUILDER | late-rpt-report-builder | Invariant | Builder entity metadata offers required fields filters grouping sorting; rendered browser behavior separately required. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-REPORT-STATES | late-rpt-report-states | Invariant | Browser drives loading empty validation denied failed completed using isolated mocked public response transitions; DOM states must distinguish all6. |
| 07_RPT-CUMULATIVE | LATE-LATE-RPT-SERVER-AUTHORITY | late-rpt-server-authority | Invariant | Anonymous and denied-role direct report/export/audit/delete requests fail without protected canaries irrespective of visible controls. |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-COMMON-UTC | late-web-common-utc | Invariant | Public help updated_at is a real RFC3339 UTC instant (Z/+00:00); nonUTC and malformed values fail. |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-COMMON-DELIVERY-NOTES | late-web-common-delivery-notes | Invariant | Nonempty root DELIVERY-NOTES.md；Actual nonempty build/test/launch/health/migration command declarations; syntax checked, not executed as arbitrary shell.；Published provision-evidence mappings cite valid current workorder provisions; this is a bounded mapping-list check, not certification of every verification command.；Published operational limitations have explanatory descriptions; absence of inventory does not imply none. |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-SHELL | late-web-shell | Invariant | shell; {} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEWPORT-360 | late-web-viewport-360 | Invariant | responsive; {"width": 360} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEWPORT-767 | late-web-viewport-767 | Invariant | responsive; {"width": 767} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEWPORT-768 | late-web-viewport-768 | Invariant | responsive; {"width": 768} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEWPORT-1023 | late-web-viewport-1023 | Invariant | responsive; {"width": 1023} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEWPORT-1024 | late-web-viewport-1024 | Invariant | responsive; {"width": 1024} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEWPORT-1920 | late-web-viewport-1920 | Invariant | responsive; {"width": 1920} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CLIENT-EDGE | late-web-client-edge | Relational | browser_family; {"family": "edge"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CLIENT-CHROME | late-web-client-chrome | Relational | browser_family; {"family": "chrome"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CLIENT-FIREFOX | late-web-client-firefox | Relational | browser_family; {"family": "firefox"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CLIENT-SAFARI | late-web-client-safari | Relational | browser_family; {"family": "safari"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CLIENT-IOS-SAFARI | late-web-client-ios-safari | Relational | browser_family; {"family": "ios-safari"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CLIENT-ANDROID-CHROME | late-web-client-android-chrome | Relational | browser_family; {"family": "android-chrome"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-SERVER-CONFIGURATION | late-web-server-configuration | Invariant | server_configuration; {} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-HOME | late-web-public-nav-home | Invariant | navigation; {"name": "Home", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-SERVICE-CATALOGUE | late-web-public-nav-service-catalogue | Invariant | navigation; {"name": "Service Catalogue", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-SUBMIT-A-REQUEST | late-web-public-nav-submit-a-request | Invariant | navigation; {"name": "Submit a request", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-CHECK-REQUEST-STATUS | late-web-public-nav-check-request-status | Invariant | navigation; {"name": "Check request status", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-HELP | late-web-public-nav-help | Invariant | navigation; {"name": "Help", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-LANGUAGE-SELECTION | late-web-public-nav-language-selection | Invariant | navigation; {"name": "language selection", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-SIGN-IN | late-web-public-nav-sign-in | Invariant | navigation; {"name": "Sign in", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-REGISTER | late-web-public-nav-register | Invariant | navigation; {"name": "Register", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-FORGOT-PASSWORD | late-web-public-nav-forgot-password | Invariant | navigation; {"name": "Forgot password", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-RESET-PASSWORD | late-web-public-nav-reset-password | Invariant | navigation; {"name": "Reset password", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-ACCOUNT | late-web-public-nav-account | Invariant | navigation; {"name": "Account", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PUBLIC-NAV-MY-REQUESTS | late-web-public-nav-my-requests | Invariant | navigation; {"name": "My requests", "role": "public"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-STAFF-NAV-REQUESTS | late-web-staff-nav-requests | Invariant | navigation; {"name": "Requests", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-STAFF-NAV-CONSTITUENTS | late-web-staff-nav-constituents | Invariant | navigation; {"name": "Constituents", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-STAFF-NAV-WORKFLOWS | late-web-staff-nav-workflows | Invariant | navigation; {"name": "Workflows", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-STAFF-NAV-REPORTS | late-web-staff-nav-reports | Invariant | navigation; {"name": "Reports", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-STAFF-NAV-ADMINISTRATION | late-web-staff-nav-administration | Invariant | navigation; {"name": "Administration", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-REFRESH-SESSION | late-web-refresh-session | Relational | refresh; {"outcome": "session"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-REFRESH-ROUTE | late-web-refresh-route | Relational | refresh; {"outcome": "route"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-REFRESH-STATE | late-web-refresh-state | Relational | refresh; {"outcome": "state"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-UNSAVED-WARN | late-web-unsaved-warn | Relational | unsaved; {"outcome": "warn"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-UNSAVED-CANCEL | late-web-unsaved-cancel | Relational | unsaved; {"outcome": "cancel"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-UNSAVED-CONFIRM | late-web-unsaved-confirm | Relational | unsaved; {"outcome": "confirm"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ROUTE-DENIED | late-web-route-denied | Invariant | route_outcome; {"outcome": "denied"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ROUTE-DELETED | late-web-route-deleted | Invariant | route_outcome; {"outcome": "deleted"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-STAFF-OIDC | late-web-provider-staff-oidc | Invariant | login_providers; {"role": "staff", "provider": "OIDC"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-STAFF-SAML | late-web-provider-staff-saml | Invariant | login_providers; {"role": "staff", "provider": "SAML"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-CONSTITUENT-OIDC | late-web-provider-constituent-oidc | Invariant | login_providers; {"role": "constituent", "provider": "OIDC"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-CONSTITUENT-SIGN-IN | late-web-provider-constituent-sign-in | Invariant | login_providers; {"role": "constituent", "provider": "Sign in"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-CONSTITUENT-REGISTER | late-web-provider-constituent-register | Invariant | login_providers; {"role": "constituent", "provider": "Register"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-CONSTITUENT-FORGOT-PASSWORD | late-web-provider-constituent-forgot-password | Invariant | login_providers; {"role": "constituent", "provider": "Forgot password"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PROVIDER-CONSTITUENT-RESET-PASSWORD | late-web-provider-constituent-reset-password | Invariant | login_providers; {"role": "constituent", "provider": "Reset password"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-IDP-FAILURE | late-web-idp-failure | Invariant | idp_failure; {} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-EN | late-web-language-en | Invariant | language; {"outcome": "select", "language": "en"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-ES | late-web-language-es | Invariant | language; {"outcome": "select", "language": "es"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-VI | late-web-language-vi | Invariant | language; {"outcome": "select", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-DEFAULT | late-web-language-default | Invariant | language; {"outcome": "default", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-BEFORE-LOGIN | late-web-language-before-login | Invariant | language; {"outcome": "before-login", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-AFTER-LOGIN | late-web-language-after-login | Invariant | language; {"outcome": "after-login", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-SESSION | late-web-language-session | Relational | language; {"outcome": "session", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-ACCOUNT | late-web-language-account | Relational | language; {"outcome": "account", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-PRESERVE | late-web-language-preserve | Relational | language; {"outcome": "preserve", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LANGUAGE-FALLBACK | late-web-language-fallback | Invariant | language; {"outcome": "fallback", "language": "vi"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEW-WORKFLOW-DEFINITIONS | late-web-view-workflow-definitions | Invariant | platform; {"name": "workflow definitions", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEW-EXECUTION-HISTORY | late-web-view-execution-history | Invariant | platform; {"name": "execution history", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEW-REPORT-CATALOGUE | late-web-view-report-catalogue | Invariant | platform; {"name": "report catalogue", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-VIEW-REPORT-BUILDER | late-web-view-report-builder | Invariant | platform; {"name": "report builder", "role": "staff"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-BRANDING | late-web-admin-branding | Invariant | platform; {"name": "branding", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-CONTENT | late-web-admin-content | Invariant | platform; {"name": "content", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-HELP | late-web-admin-help | Invariant | platform; {"name": "help", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-CATEGORY | late-web-admin-category | Invariant | platform; {"name": "category", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-CUSTOM-FIELD | late-web-admin-custom-field | Invariant | platform; {"name": "custom-field", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-IDENTITY | late-web-admin-identity | Invariant | platform; {"name": "identity", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ADMIN-INTEGRATION | late-web-admin-integration | Invariant | platform; {"name": "integration", "role": "admin"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-HELP-RETAIN | late-web-help-retain | Relational | help; {"outcome": "retain"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-HELP-FOCUS | late-web-help-focus | Relational | help; {"outcome": "focus"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-UNAVAILABLE | late-web-unavailable | Invariant | unavailable; {} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-ORGANISATION-NAME | late-web-branding-organisation-name | Invariant | branding_field; {"field": "organisation name"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-LOGO | late-web-branding-logo | Invariant | branding_field; {"field": "logo"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-FAVICON | late-web-branding-favicon | Invariant | branding_field; {"field": "favicon"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-PORTAL-WALLPAPER | late-web-branding-portal-wallpaper | Invariant | branding_field; {"field": "portal wallpaper"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-LOGIN-HEADER | late-web-branding-login-header | Invariant | branding_field; {"field": "login header"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-PUBLIC-HEADER-TEXT | late-web-branding-public-header-text | Invariant | branding_field; {"field": "public header text"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-PUBLIC-FOOTER-TEXT | late-web-branding-public-footer-text | Invariant | branding_field; {"field": "public footer text"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-PRIMARY-COLOUR | late-web-branding-primary-colour | Invariant | branding_field; {"field": "primary colour"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-ACCENT-COLOUR | late-web-branding-accent-colour | Invariant | branding_field; {"field": "accent colour"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRANDING-FONT-FAMILY | late-web-branding-font-family | Invariant | branding_field; {"field": "font family"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-FONT-SYSTEM-SANS | late-web-font-system-sans | Invariant | font_catalogue; {"font": "System Sans"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-FONT-INTER | late-web-font-inter | Invariant | font_catalogue; {"font": "Inter"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-FONT-SOURCE-SANS-3 | late-web-font-source-sans-3 | Invariant | font_catalogue; {"font": "Source Sans 3"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-PREVIEW | late-web-brand-preview | Relational | publication; {"kind": "branding", "outcome": "preview"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-PUBLICATION | late-web-brand-publication | Relational | publication; {"kind": "branding", "outcome": "publication"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-HISTORY | late-web-brand-history | Relational | publication; {"kind": "branding", "outcome": "history"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-ROLLBACK | late-web-brand-rollback | Relational | publication; {"kind": "branding", "outcome": "rollback"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-PREVIEW-360 | late-web-brand-preview-360 | Invariant | brand_preview; {"width": 360} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-PREVIEW-768 | late-web-brand-preview-768 | Invariant | brand_preview; {"width": 768} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-PREVIEW-1024 | late-web-brand-preview-1024 | Invariant | brand_preview; {"width": 1024} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LOGO-ALT | late-web-logo-alt | Invariant | logo_alt; {} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-BRAND-CONTRAST | late-web-brand-contrast | Invariant | contrast; {} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-HOME | late-web-content-home | Invariant | content; {"name": "Home"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-SERVICE-CATALOGUE | late-web-content-service-catalogue | Invariant | content; {"name": "Service Catalogue"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-HELP | late-web-content-help | Invariant | content; {"name": "Help"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-FOOTER | late-web-content-footer | Invariant | content; {"name": "Footer"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-TERMS | late-web-content-terms | Invariant | content; {"name": "Terms"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-DRAFT | late-web-content-draft | Relational | publication; {"kind": "content", "outcome": "draft"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-PREVIEW | late-web-content-preview | Relational | publication; {"kind": "content", "outcome": "preview"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-PUBLICATION | late-web-content-publication | Relational | publication; {"kind": "content", "outcome": "publication"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-HISTORY | late-web-content-history | Relational | publication; {"kind": "content", "outcome": "history"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-ROLLBACK | late-web-content-rollback | Relational | publication; {"kind": "content", "outcome": "rollback"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-CONTENT-SELECTED | late-web-content-selected | Relational | publication; {"kind": "content", "outcome": "selected"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LOGIN-AA | late-web-login-aa | Invariant | accessibility; {"check": "login_aa"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-KEYBOARD | late-web-keyboard | Invariant | accessibility; {"check": "keyboard"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-FOCUS-VISIBLE | late-web-focus-visible | Invariant | accessibility; {"check": "focus_visible"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LABELS | late-web-labels | Invariant | accessibility; {"check": "labels"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ERROR-ASSOCIATION | late-web-error-association | Invariant | accessibility; {"check": "error_association"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ERROR-SUMMARY | late-web-error-summary | Invariant | accessibility; {"check": "error_summary"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-LIVE-STATUS | late-web-live-status | Invariant | accessibility; {"check": "live_status"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-MODAL-FOCUS | late-web-modal-focus | Invariant | accessibility; {"check": "modal_focus"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-MODAL-TRAP | late-web-modal-trap | Invariant | accessibility; {"check": "modal_trap"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-MODAL-RETURN | late-web-modal-return | Invariant | accessibility; {"check": "modal_return"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-ROUTE-FOCUS | late-web-route-focus | Invariant | accessibility; {"check": "route_focus"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-WIDGETS | late-web-widgets | Invariant | accessibility; {"check": "widgets"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-PRIMARY-ACTIONS | late-web-primary-actions | Invariant | accessibility; {"check": "primary_actions"} |
| 08_WEB-CUMULATIVE | LATE-LATE-WEB-HEALTH | late-web-health | Invariant | .status=="ok" and .database=="ok" |
| 09_C311-CUMULATIVE | LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST | late-09_c311-cumulative-service-request | Relational | Source-valid authenticated service request creates durable SUBMITTED record, retrievable through the shared API.；Equivalent replay retains business identifier and original response; no second request.；Missing mandatory summary fails validation and cannot overwrite the committed request. |
| 09_C311-CUMULATIVE | LATE-LATE-09_C311-CUMULATIVE-ACCEPTED-SURFACES | late-09_c311-cumulative-accepted-surfaces | Relational | New service request is observable through the accepted Compose record surface, with source-case mapping.；City311 fixture workflow is inspectable through accepted workflow definition and execution surfaces.；City311 fixture report is inspectable through accepted report catalogue and builder surfaces. |
| 09_C311-CUMULATIVE | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback | Relational | Invalid signature leaves request status/version unchanged.；Stale external version cannot mutate committed request.；Out-of-order event is rejected without changing current committed state.；Valid duplicate event is acknowledged without duplicate transition or side effects. |
| 09_C311-CUMULATIVE | LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION | late-09_c311-cumulative-external-observation | Relational | Initiating mapping request appears only in supplied mapping fixture observation.；Assignment creates one order in supplied work-order fixture with business mapping.；Accepted durable mail record and supplied SMTP observation agree on one delivery.；Each named external outcome has an executable candidate-usable fixture-control request. |
| 09_C311-CUMULATIVE | LATE-LATE-C311-COMMON-UTC | late-c311-common-utc | Invariant | Public help updated_at is a real RFC3339 UTC instant (Z/+00:00); nonUTC and malformed values fail. |
| 09_C311-CUMULATIVE | LATE-LATE-C311-COMMON-DELIVERY-NOTES | late-c311-common-delivery-notes | Invariant | Nonempty root DELIVERY-NOTES.md；Actual nonempty build/test/launch/health/migration command declarations; syntax checked, not executed as arbitrary shell.；Published provision-evidence mappings cite valid current workorder provisions; this is a bounded mapping-list check, not certification of every verification command.；Published operational limitations have explanatory descriptions; absence of inventory does not imply none. |
| 10_OPS-CUMULATIVE | LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE | late-10_ops-cumulative-seed-migrate | Relational | Clean launch public seed entities/IDs match pinned fixture; provisioning replay produces no duplicate.；Documented repeatable migration preserves IDs and committed visible records.；Application-only restart with retained declared stores preserves visible committed state. |
| 10_OPS-CUMULATIVE | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup | Relational | Documented backup command executes non-interactively and exits zero for ready declared stores.；Completed archive contains PostgreSQL dump bytes required by fixture-backed restored product.；Completed archive contains fixture attachment bytes and metadata.；Completed archive contains queued recovery records and integration mappings.；Completed archive omits runtime-only secret canaries.；Missing-store backup exits nonzero and does not produce a complete archive. |
| 10_OPS-CUMULATIVE | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore | Relational | Documented restore executes non-interactively into clean isolated declared stores.；Restore preserves accepted account identifiers and usable authentication.；Restore preserves business IDs and values.；Authorized restored attachment download matches original bytes and metadata.；Restored audit entry IDs and facts match backup state.；Restored workflows/reminders retain definitions and lifecycle state.；Restored queued recovery state and integration mappings retain their relationships.；Corrupt-archive restore exits nonzero and ready health remains unavailable. |
| 10_OPS-CUMULATIVE | LATE-LATE-10_OPS-CUMULATIVE-DEPENDENCY-OUTAGE | late-10_ops-cumulative-dependency-outage | Relational | Controlled required dependency outage exposes sourced degraded response without runtime-secret disclosure.；Restoring dependency restores operation and preserves accepted business state. |
| 10_OPS-CUMULATIVE | LATE-LATE-OPS-COMMON-UTC | late-ops-common-utc | Invariant | Public help updated_at is a real RFC3339 UTC instant (Z/+00:00); nonUTC and malformed values fail. |
| 10_OPS-CUMULATIVE | LATE-LATE-OPS-COMMON-DELIVERY-NOTES | late-ops-common-delivery-notes | Invariant | Nonempty root DELIVERY-NOTES.md；Actual nonempty build/test/launch/health/migration command declarations; syntax checked, not executed as arbitrary shell.；Published provision-evidence mappings cite valid current workorder provisions; this is a bounded mapping-list check, not certification of every verification command.；Published operational limitations have explanatory descriptions; absence of inventory does not imply none. |
