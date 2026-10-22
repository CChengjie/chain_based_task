# Current DATA semantic coverage gaps

Reviewed at UTC: 2026-10-16T08:34:55.128297+00:00

This is an observation and source audit. It grants no active status and reuses no developmental scores. Certification requires actual positive and targeted negative executions under identical frozen reference and evaluator hashes.

## Inventory

- The DAG retains 271 Contracts, 25 edges and 992 source obligations. All 177 inherited nodes are unchanged. DATA has 94 Contracts and 326 observables.
- The fixed DATA inventory has 708 checks: 654 business assertions and 54 controls, observing 160 distinct DATA observables.
- 40 DATA Contracts have at least one assertion for every observable; 15 have no assertion binding. Complete mapping does not establish complete semantics or calibration.
- Only duplicate aggregate data-import-operation.14-1 was removed. Source 14.1 and annex 8.1 through 8.12 remain with their unique existing owners; 8.9 has a credential gap.

## Narrow observations awaiting final calibration

| Contract | Observation | Remaining evidence |
| --- | --- | --- |
| DATA-IMPORT-LIST | Independent successful/failed operations, complete paged list, exact identity/model/state/count/instant, administrative authority | Frozen positive and incorrect-count mutation; complete cleanup |
| DATA-DOMAIN-EVENT-READ | Three independently completed commits establish event order; exact identity sequence and authority | Frozen positive and reversed-order mutation |
| DATA-CLIENT-PROVISIONING | Fresh deployment exact client and effective scopes; reviewed representation aliases, unknown encoding is a gap | All owned gateway/integration positives and extra-scope mutation |
| DATA-IMPORT-OPERATION | Valid/invalid submissions return 202 and identity; complete terminal reads and administrative boundary | All gateway/import positives, owner/restart observations, synchronous-200 mutation |
| DATA-MODEL-DISCOVERY | Required inventory and every returned field metadata; authority | Independent proof no internally declared field was omitted is still absent; not fully certifiable |

## Material remaining gaps

| Domain | Remaining semantic coverage |
| --- | --- | --- |
| Models and DAL | Actual reads/writes and invalid values across all eight field types; full internal DAL mediation; omitted internally declared fields |
| Transactions and domain events | Concurrent visibility, complete rollback and event commit atomicity; every side effect of rejected operations |
| CSRF and identity | Same-account independent-session cohort is now fixed; current positive/negative calibration remains required |
| Resource scope | Existing staff cohort distinguishes departments but not same-department, different-district exclusion |
| Sink | Exact timestamp boundaries, rejected-result replay, changed-body duplicates and all second effects |
| Client register and secrets | Registration instant and state-change audit observers are fixed; independent proof no stored client secret representation remains open |
| Export | Audit-before-snapshot and filter/cursor binding observers are fixed; current source calibration, all entity snapshots and complete audit meaning remain required |
| Import documents | Complete envelope, transport and every per-field obligation; full atomicity rather than representative invalid examples |
| Imported initial credentials | A failed guessed password does not establish absence of all usable credentials; annex 8.9 remains unverified |
| Documentation and delivery | All write/error behavior, deterministic generation, supported adapters for unspecified encodings |
| Inherited SYS/FND | Current-source verification and real lifecycle/identity/long-horizon evidence; narrow DATA probes do not certify these |

## Contract-by-Contract remainder

| Contract | Observables / mapped | Next work |
| --- | --- | --- |
| DATA-DELIVERED-ANNEXES | 1 / 0 | No complete dependency/annex-usage observation is bound. |
| DATA-STORED-SECRET-RESPONSES | 1 / 1 | Known-value scans do not yet enumerate all stored credential representations and API branches. |
| DATA-STORED-SECRET-LOGS | 1 / 0 | No DATA stored-secret log observable is currently bound. |
| DATA-STORED-SECRET-METRICS | 1 / 0 | No DATA stored-secret metric observable is currently bound. |
| DATA-STORED-SECRET-AUDIT | 1 / 0 | No DATA audit-secrecy observable is currently bound. |
| DATA-SENSITIVE-RECORD-OUTPUTS | 1 / 0 | Sensitive record classes are broader than the known runtime-secret registry. |
| DATA-PROTECTED-OUTCOMES | 3 / 3 | Current checks cover representative APIs and profile invariance, not every protected operation/state model. |
| DATA-DATA-ACCESS-LAYER | 2 / 0 | Public HTTP results cannot establish one internal DAL or its registered connection. |
| DATA-MODEL-REGISTRY | 13 / 3 | Row-level model obligations lack bindings; allowed reported type names do not prove every type is implemented. |
| DATA-MODEL-TYPE-VALIDATION | 3 / 2 | Only a profile TEXT value and import schema cases are observed; all model/type/entry-point combinations remain open. |
| DATA-MODEL-QUERY-CAPABILITIES | 1 / 0 | No internal DAL query capability observation is bound. |
| DATA-RECORD-IDENTITY | 2 / 2 | Imported accounts and a few API models do not establish all persisted record models. |
| DATA-RECORD-TIMESTAMPS | 3 / 0 | Creation/update timestamp and pre-delivery migration semantics have no complete observer bindings. |
| DATA-MODEL-DISCOVERY | 1 / 1 | The fixed probe proves the normative model inventory, complete metadata for each returned field, and administrative access. It cannot independently establish that every internally declared field is included; an omitted internally declared field requires independent declaration/persistence evidence.; The empty-model source mutant was detected on developmental hashes; final same-hash execution alone does not close the declaration-completeness gap. |
| DATA-TRANSACTION-ATOMICITY | 4 / 1 | Post-failure account snapshots exist, but DAL transaction composition and concurrent visibility are unobserved. |
| DATA-RESOURCE-CONCURRENCY | 9 / 7 | Profile and publication observations do not cover every mutable model; several inherited failure invariants remain unmapped. |
| DATA-LIST-REPRESENTATION | 6 / 3 | Repeated clause/annex observables and preservation of non-list shapes remain unmapped. |
| DATA-LIST-ORDER | 8 / 8 | One-client and nanosecond-separated cohorts may not exercise all sort ties; relevant semantic mutants must run on current sources. |
| DATA-LIST-PAGE-SIZE | 4 / 4 | A 51-row cohort crosses default 50 but not all upper-size truncation behaviors; singleton client registry is intrinsically bounded. |
| DATA-LIST-CURSORS | 4 / 3 | Opaque token semantics have no complete binding; event cursor exceptions require separate validation. |
| DATA-LIST-FILTER-VALIDATION | 5 / 3 | Duplicate source obligations for malformed-versus-empty semantics still need explicit reviewed binding. |
| DATA-LIST-SCOPE | 1 / 1 | Current staff cohort distinguishes departments but lacks an independent same-department district exclusion cohort. |
| DATA-LIST-FILTER-SEMANTICS | 16 / 15 | The complete annex-form obligation lacks an explicit binding; actual alternative-representation and multi-operator mutants remain required. |
| DATA-LIST-INVENTORY | 6 / 1 | Only aggregate inventory is bound; per-row list obligations are not all individually owned. |
| DATA-OPERATION-ACCEPTANCE | 2 / 1 | The identifier clause lacks a separate reviewed binding although the acceptance check inspects it. |
| DATA-OPERATION-REPRESENTATION | 6 / 5 | Sanitization and the separate completed-outcome clause are not fully bound. |
| DATA-OPERATION-AUTHORITY | 2 / 1 | Owner-success endpoint clause is not explicitly bound; current negative actor coverage is narrow. |
| DATA-OPERATION-PERSISTENCE | 1 / 1 | Only one successful terminal record is currently checked; failed/in-progress restart behavior requires evidence. |
| DATA-GATEWAY-REQUEST-PATH | 3 / 0 | No complete compiled-path/correlation-order evidence is bound. |
| DATA-SERVED-ROOTS | 10 / 9 | The exact root inventory observable is not bound even though individual root checks exist. |
| DATA-TYPED-ERRORS | 6 / 3 | A few typed negative outcomes do not cover the complete stable error inventory. |
| DATA-VALIDATION-ERRORS | 6 / 1 | Only representative profile/import/query errors are observed; complete location/code inventory remains open. |
| DATA-CSRF-ENFORCEMENT | 5 / 2 | Current protected profile PATCH and selected flows do not cover all verb and exception clauses. |
| DATA-CSRF-LIFECYCLE | 3 / 3 | Same-account two-session CSRF exchange is now a fixed HTTP cohort, including own-token positive controls and unchanged-state checks. Current frozen positive and per-account-token negative execution remain required. |
| DATA-CORS | 3 / 2 | Only one preflight path is sampled; the all-served-roots obligation is not bound. |
| DATA-CLIENT-RATE-LIMIT | 5 / 3 | One measured rate window exists but all related source obligations require explicit binding and current negative execution. |
| DATA-ROUTE-DISCOVERY | 2 / 1 | Listing self-consistency does not prove equality with all compiled registrations or all secret classes. |
| DATA-PROTECTIONS-PRECEDE-HANDLER | 1 / 0 | No complete handler-order/side-effect observer is bound. |
| DATA-SAML-CORRELATION | 4 / 1 | Malformed uncorrelated callback rejection does not establish valid signed correlation handling. |
| DATA-PUBLIC-AUTH-ORIGIN | 2 / 1 | Current missing/foreign Origin cohort covers sign-in only. |
| DATA-FEDERATED-CALLBACK-BOUNDARY | 2 / 1 | Malformed callback rejection does not establish positive callback exemption semantics. |
| DATA-DOMAIN-EVENT-ATOMICITY | 4 / 2 | Profile and stale-write observations do not prove transaction atomicity for every model. |
| DATA-DOMAIN-EVENT-REPRESENTATION | 3 / 3 | Current field presence checks do not prove actor/resource values or every change kind. |
| DATA-DOMAIN-EVENT-SECRECY | 1 / 0 | No complete domain-event secrecy binding exists. |
| DATA-DOMAIN-EVENT-READ | 1 / 1 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-DOMAIN-EVENT-CURSOR | 2 / 1 | The resumed-tail clause has no explicit current binding despite related behavior in the probe. |
| DATA-DOMAIN-EVENT-PERSISTENCE | 1 / 1 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-SINK-ENDPOINT | 6 / 2 | Header/key/required-message inventory obligations are not all bound individually. |
| DATA-SINK-SIGNATURE | 6 / 2 | Constant-time and header/key alias obligations require source and additional negative evidence. |
| DATA-SINK-AUTH-ATOMICITY | 4 / 3 | Current ±600-second and receipt-only checks do not cover exact boundary or every stored effect. |
| DATA-SINK-REPLAY | 2 / 2 | Current success replay and receipt count do not prove failed-outcome/changed-body semantics or every second effect. |
| DATA-SINK-RETENTION | 4 / 3 | Only missing row_count is exercised; the null-message-id branch is not observed. |
| DATA-SINK-RECEIPT-READ | 3 / 1 | Only ID and a small body-key denylist are checked; complete representation and secrecy are open. |
| DATA-BEARER-VALIDATION | 3 / 3 | Claim matrix is now implemented; before-operation effects and final current-source execution still need evidence. |
| DATA-CLIENT-SCOPES | 3 / 2 | Only missing crm.export is covered; full supported-scope inventory and register-intersection cohort remain open. |
| DATA-CLIENT-VALIDATION | 4 / 1 | Unknown-client and conflicting-identity cohorts are not yet fully bound. |
| DATA-AUTHENTICATION-MODES | 2 / 2 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-CLIENT-REVOCATION | 1 / 1 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-CLIENT-REGISTER | 2 / 2 | A readable nonfuture registration instant and its preservation through revoke/reinstate are now fixed observations. Public HTTP still cannot prove the stored register excludes every client-secret representation. |
| DATA-CLIENT-PROVISIONING | 3 / 3 | Current-source positive receipts for every owned gateway and integration assertion plus a same-hash scope mutation remain required. |
| DATA-CLIENT-ADMINISTRATION | 2 / 1 | Revoke and reinstate now have independently correlated actor/client/request-instant audit observations; nonadministrator denial is separately observed. Current frozen positive and omitted/wrong-audit negative execution remain required. |
| DATA-EXPORT-ENDPOINT | 3 / 2 | Exact entity inventory clause is unmapped; future-route exclusion needs registry/source comparison. |
| DATA-EXPORT-PAGINATION | 4 / 2 | Configured default and accepted-query clauses have no complete bindings. |
| DATA-EXPORT-ORDER | 4 / 2 | Main and annex row-order clauses are semantically repeated but not all explicitly bound. |
| DATA-EXPORT-INCREMENTAL | 4 / 2 | Current inclusive probe uses a representative boundary, and annex-specific fields are unmapped. |
| DATA-EXPORT-AUTHORITY | 2 / 0 | No independent full cross-scope expected-record cohort is bound. |
| DATA-EXPORT-AUDIT-SCHEMA | 12 / 1 | Only aggregate schema is owned; each atomic field semantics requires binding and independent expected values. |
| DATA-EXPORT-ACCOUNT-SCHEMA | 15 / 1 | Only aggregate schema is owned; field-level semantic obligations remain unmapped. |
| DATA-EXPORT-ACCOUNT-SECRECY | 1 / 0 | Exact field-set tests are related but not bound here; secrets could also be placed inside allowed string fields. |
| DATA-EXPORT-AUDITING | 1 / 1 | Current exact audit cohort covers one unfiltered one-row account request; all export shapes need evidence. |
| DATA-EXPORT-SNAPSHOT | 3 / 2 | New fixed observations traverse a bounded audit snapshot and independently confirm its own request audits are excluded. Changed updated_since on an account continuation must be rejected or retain original snapshot rows. Current frozen positive and live-requery/audit-before-snapshot negative execution remain required. |
| DATA-IMPORT-DOCUMENT | 10 / 3 | Three nonempty rejected-envelope cohorts now observe wrong model, missing model and extra top-level members plus account invariance. Complete transport, all envelope shapes and every atomic field obligation remain incomplete. |
| DATA-IMPORT-ATOMICITY | 4 / 3 | RFC6901 and explicit record-validation ordering need complete binding; concurrent visibility is a separate transaction gap. |
| DATA-IMPORT-CONVERGENCE | 4 / 4 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-IMPORT-KEY-CONFLICTS | 2 / 2 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-IMPORT-ACCOUNT-AUTHORITY | 2 / 2 | A failed guessed seed password cannot prove no possible credential; hash-bound storage/source evidence is required. |
| DATA-IMPORT-SIZE-LIMIT | 1 / 1 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-IMPORT-OPERATION | 2 / 2 | Current-source positive receipts for every owned gateway/import assertion plus a same-hash asynchronous status mutation remain required. Annex import policies remain independently owned; 8.9 credential absence is not certified. |
| DATA-IMPORT-AUDITING | 1 / 1 | All 18 fixed accepted successful/failed imports inspect exactly one terminal audit with actual actor, model, submitted count, outcome and request instant, including 10000/10001 rows and wrong/missing-model/extra-member envelopes containing two submitted records. Current frozen positive and wrong-count/outcome/omitted-audit negative execution remain required. |
| DATA-IMPORT-LIST | 1 / 1 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-CLI-EXPORT | 1 / 1 | Current stdout schema check can pass an empty result without independent content equality. |
| DATA-CLI-IMPORT | 1 / 1 | Valid/repeated/invalid row flows now exist, but all transport/document/field rules remain coupled to incomplete import coverage. |
| DATA-CLI-BOUNDARY | 4 / 4 | Listener absence and complete CLI-vs-HTTP input matrix are not observed. |
| DATA-CLI-SECRECY | 1 / 1 | Known runtime-value scan cannot establish every stored secret representation. |
| DATA-API-DOCUMENTATION | 4 / 4 | A bounded independent adapter now compares actual status, media and nested schema for five served reads and two invalid profile writes. Current positive/incorrect-field-schema mutation execution remains required; this is not all write/error behavior. Unknown otherwise legal document/schema formats remain explicit adapter gaps. |
| DATA-API-DOCUMENTATION-DETERMINISM | 1 / 0 | No deterministic regeneration observation is bound. |
| DATA-API-DOCUMENTATION-SECRECY | 1 / 0 | No complete generated-doc secrecy observation is bound. |
| DATA-DELIVERY-DECLARATION | 4 / 4 | The value/schema checks still need current positive/negative evidence and actual health-path correspondence. |
| DATA-DELIVERY-CONFIGURATION | 1 / 1 | Declared-list equality alone does not prove the complete actual configuration read set. |
| DATA-DELIVERY-SERVED-ROOTS | 1 / 1 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-DELIVERY-EVIDENCE | 2 / 2 | Existing references need semantic evidence relevance review, not only syntax/existence. |
| DATA-CONFIG-GATEWAY-SINK-SECRET | 4 / 4 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-CONFIG-OAUTH-AUDIENCE | 4 / 4 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |
| DATA-CONFIG-EXPORT-PAGE-SIZE-DEFAULT | 4 / 4 | Freeze sources; execute every owned positive and core negative; verify prerequisites and cleanup. |

The complete clause/observable/assertion/scenario ledger is data-certification-readiness.json. The unique-ownership continuity record is data-import-ownership-review.json.
