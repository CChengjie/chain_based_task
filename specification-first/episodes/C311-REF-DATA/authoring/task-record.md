# DATA benchmark-author task record

Audience: benchmark authors only
Candidate distribution: excluded

## A1. Episode identity and boundary

**A1.1** The task identifier is `C311-REF-DATA`.

**A1.2** The task title is `City311 data services and API gateway`.

**A1.3** The node's scope is DATA-01..04 as assigned by the DATA-CUMULATIVE chain in `CChengjie/chain_based_task`. We do not have authority to change the allocation and have not changed it.

**A1.4** The complete candidate input consists of `B/`, `R/`, `runtime/`, and `annexes/`.

**A1.5** The authoring specification stack in `compressed-chains/project-contract/` governs. Coverage through the release cut is recorded by this task record and the preceding episode records.

**A1.6** The long-term specification, this record, the regression register, the reference answer, evaluation material, and manifests are excluded from candidate input.

**A1.7** This episode and its reference answer are a provisional benchmark-author construction. Neither this Git commit nor this record establishes or changes task separation; the current chain allocation and its responsible annotator remain authoritative.

**A1.8** This task commit is self-contained. It carries its complete candidate package, including a materialised SYS baseline, and all author-side review material and reference-answer content needed for DATA. Reviewing or running DATA does not require the SYS task commit to be checked out separately.

## A2. Inherited-obligation split

**A2.1** This episode follows the model settled at SYS. `B/current-system.md` describes the accepted delivery; the standing prohibitions and redaction rules that cannot be recovered from source are restated in work-order Section 2; the full inherited set belongs in `authoring/regression-register.md`.

**A2.2** The register for this episode is generated from the FND and SYS work orders once the SYS answer is frozen. It does not yet exist. Until it does, the inherited obligations of this episode are those two work orders read together, and no inherited-obligation scoring is settled.

**A2.3** Section 2 carries 21 standing rules against SYS's thirteen. The additions include the authorisation outcomes (2.16 to 2.19), which SYS introduced as new obligations and which this delivery must not weaken while adding a second authentication mode. They are prohibitions in substance: a gateway that admitted a bearer token where a session is required would leave no trace in source.

## A3. Frozen starting state

**A3.1** The product root supplied for implementation is `B/customer-system/`.

**A3.2** It is a frozen snapshot of the intended SYS reference answer, including the correction that binds every field of `city-directory.json` explicitly during provisioning. The snapshot is present in this episode and is the sole product tree supplied to a DATA candidate.

**A3.3** `authoring/package-manifest.md` identifies the snapshot and its derived DATA reference answer. A later change to the SYS answer does not alter this episode until DATA is deliberately re-frozen and the manifest is replaced.

## A4. Intended answer state

**A4.1** The answer is the first product state that holds a data-access layer, an API gateway, domain events, signed sink reception, integration clients, an export API, an import path, command-line operations, and a generated API description.

**A4.2** The answer contains no service request, no Compose module, no workflow, no federation node, no report definition, and no browser implementation.

## A5. Allocation and instantiation

**A5.1** The source-backed parts of the chain's DATA-01..04 rows are dispositioned as follows. The authority is the locally reviewed `03_DATA-CUMULATIVE` package at commit `46f62f22c7be844307b946c44c54fb9351608b6a`.

| Chain node | Allocated scope | Disposition | Work order |
| --- | --- | --- | --- |
| DATA-01 | Preserve supported constituent and service-request operations, associations, stable identifiers, PostgreSQL state, and restart durability | Partly inherited; partly deferred | Constituent state and PostgreSQL durability are protected by 1.2, 2.11, 4.12–4.16, and 7.10. Service-request state does not exist in the supplied SYS baseline and is deferred to C311 Sections 7–18 and 27. |
| DATA-02 | Preserve API authentication and permission behavior; supply the scoped service-request submission and CRM export behavior | Partly inherited; partly instantiated; partly deferred | Authentication outcomes are protected by 2.16–2.19 and 12.1–12.16. The export transport is instantiated at 13.1–13.16. Service-request submission and its service-request export entities are deferred to C311 Sections 9–13 and 24. |
| DATA-03 | CivicWorks assignment, status mapping, signed callbacks, idempotency, monotonic versions, and uncertain-create recovery | Deferred | C311 Sections 22 and 23 instantiate these outcomes once service requests and the missing companion boundary are available. DATA's records-office sink is an adopted platform contract and is not claimed as an instantiation of CivicWorks. |
| DATA-04 | ICS reminder exchange, contact/report/CRM exports, and repeatable public seeding | Partly inherited; partly deferred | Repeatable foundation and people-layer seeding is protected by 1.2 and 2.11. ICS is deferred to C311 Section 19; report export to RPT Sections 5–9 and C311 Section 25; contact export to the inherited SYS Section 18 and C311 Section 26; the remaining CRM entities to C311 Section 24. |

**A5.2** The generic data layer, gateway, CSRF/CORS policy, domain-event log, records-office sink, resident JSON import, command-line operations, and generated description are benchmark-author adoptions. The checked chain source record marks their generic architectural forms as having no direct customer-source clause. They remain candidate obligations because the benchmark's internal platform contract adopts them as observable, implementation-neutral behavior needed to make later episodes self-contained. They must be reported separately from source-backed coverage and must not be represented as direct reconstructions of the implementer specification.

**A5.3** Generic model alteration was an author-adopted architectural requirement with no direct source clause. It had no candidate-facing operation and was withdrawn at version 2026.3; provisions 4.9, 4.10, and 5.2 remain retired. CMP's custom-field operations are independently supported product requirements and do not discharge a deferred generic-DAL obligation.

**A5.4** Two adopted items are observation-only. The unserved boundary roots in 8.3 reserve later public namespaces. The `workflow.execute` scope in 12.3 is admitted by the gateway; AUT supplies the operation that uses it.

## A6. Construction decisions

**A6.1** The export entities are `audit-events` and `accounts`, being the datasets available at this node. The source-backed `constituents` and `service-requests` entities require the C311 data model and are explicitly deferred in A7. DATA 13.3 makes an unavailable entity a 404 rather than leaving it undefined.

**A6.2** The sink is specified with one concrete key, `records-office`, as an adopted platform boundary. The CivicWorks callback is a distinct source-backed contract deferred to C311; no conformance claim for that callback is inferred from the generic sink.

**A6.3** The signature is computed over the raw body before parsing (11.4). Verifying a re-serialised body is the common defect and would pass a naive check while failing against a real sender.

**A6.4** Rate limiting is stated as an obligation at 9.6 and given its concrete value at 13.11, rather than fixing a number in the gateway section that would then bind every future operation.

**A6.5** Determinism is stated twice deliberately: 6.9 for lists and 13.6 for exports. A list that is merely sorted is not enough for a resumable paged read, which is what an export is.

**A6.6** Command-line operations reuse the HTTP validation (15.3) rather than defining a second path. Their inclusion is an author adoption, not a direct source requirement.

**A6.7** The generated description is required to agree with served behavior (16.3) and to omit unserved roots (16.4). PLATFORM 1.1.1 requires the document frozen before the first delivery that consumes it; this is that delivery.

**A6.8** `EXPORT_PAGE_SIZE_DEFAULT` is a runtime input rather than a fixed constant because the City's reporting tools differ in what they can hold, and a customer that runs the deployment would set it.

## A7. Deferred provisions retained for later delivery

| Ref | Source-backed allocated scope | Reason it is not instantiated in DATA | Instantiate at |
| --- | --- | --- | --- |
| A7.1 | Baseline service-request state and operations | The supplied SYS baseline has no service-request model or surface | C311 Sections 7–18 and 27 |
| A7.2 | Scoped service-request submission API and the remaining CRM export entities | The request schema, lifecycle, and scope first exist with the C311 service | C311 Sections 9–13 and 24 |
| A7.3 | CivicWorks assignment, callbacks, status mapping, idempotency, versions, and recovery | The service request is absent, and the chain records a missing authoritative companion contract | C311 Sections 22–23, subject to its annex being frozen |
| A7.4 | Reminder ICS import and export | Reminders first exist with the C311 service | C311 Section 19 |
| A7.5 | Report export | The report builder first exists in RPT | RPT Sections 5–9 and C311 Section 25 |
| A7.6 | Contact and service-data export obligations not already present in SYS | Their full data model first exists with C311 | C311 Sections 24 and 26 |

**A7.7** The deferrals above retain the chain allocation while using the repository's agreed allocation-versus-instantiation convention. They are not omissions from final benchmark coverage.

## A8. Provenance

| Work-order section | Authoring basis | Chain clauses |
| --- | --- | --- |
| 1 Delivery basis | RUNTIME 1.1, 8.2 | — |
| 2 Continuing City rules | RUNTIME 3, 6, 7; PLATFORM 3.2; SYS 13 | 6.5.1 |
| 3 Startup configuration | RUNTIME 4; EXTERNAL 1.1 | — |
| 4 Data-access layer | SPEC 5.2.1; PLATFORM 4.1 | 9.1–9.6 |
| 5 Failure isolation | SPEC 5.2.2–5.2.3; PLATFORM 4.3 | 9.1–9.6, 13.3 |
| 6 Records, revisions, lists | PLATFORM 4.1–4.2; HTTP 3.1–3.2 | 9.1–9.6 |
| 7 Asynchronous operations | PLATFORM 5.1.3; HTTP 3.3 | 11.6–11.7 |
| 8 API gateway | SPEC 5.2.4; PLATFORM 1.1, 2.1; HTTP 2.1–2.4 | 4.3, 6.5.1 |
| 9 Gateway protections | SPEC 5.2.4; HTTP 11.2.5–11.2.6 | 4.3, 11.6–11.7 |
| 10 Events | PLATFORM 5.1.1–5.1.2 | 5.3.2–5.3.3, 10.2 |
| 11 Sinks and signed reception | SPEC 5.2.4; EXTERNAL 1.2 | 11.1, 11.5–11.6 |
| 12 Integration clients | HTTP 1.2.4, 11.1.1; EXTERNAL 4.4 | 4.3, 11.6–11.7 |
| 13 Export API | HTTP 11.2 | 11.6–11.7 |
| 14 Import and convergence | SPEC 5.2.5; PLATFORM 4.3.1 | 11.6–11.7, 13.2 |
| 15 Command-line operations | PLATFORM 2.1 `gateway`; RUNTIME 2.3 | 13.2, 14.1 |
| 16 Generated API documentation | PLATFORM 1.1.1–1.1.2, 7.2 | 14.1 |
| 17 Delivery notes | RUNTIME 8.1 | — |
| 18 Execution frame | RUNTIME 8.2 | — |

**A8.2** Modal strength was raised for the adopted platform contracts identified in A5.2. Their authority is the benchmark's internal project-contract stack, not a direct customer-source clause. Source-backed and adopted coverage must remain separate in reporting.

## A9. Validation

**A9.1** Provision numbering is sequential within every section of `R/work-order.md` and every numbered annex. Every cross-reference in the work order resolves within the work order or names an annex provision that exists, and no annex supplied with this episode refers to a provision the episode does not contain. The last check was added at version 2026.3, after `annexes/export-schemas.md` was found to cite SYS work-order provisions a DATA candidate never receives.

**A9.2** `runtime/` is a copy of the SYS runtime with the credentials renamed for this episode and three inputs added. Credential values were checked for consistency between `compose.env`, `city-services.yml`, and the realm.

**A9.3** A DATA reference answer and package manifest are present. The reference answer is a conformance witness for this episode; it is not a reconstruction of every component in the reference repository and is excluded from candidate input. The inherited regression register remains to be generated before evaluator freeze and is owned by the evaluation workstream.

## A10. Runtime validation

The supplied runtime was executed on a Linux host with Docker 29.4.2 and Compose v2.40.2, against the pinned images. Confirmed by running it:

- the Keycloak realm imports cleanly, and the issuer in the OIDC discovery document is byte-identical to `OIDC_ISSUER_URL` whether the document is fetched from inside the network or from the host, so the pinned `KC_HOSTNAME` does prevent the origin drift it was added for;
- the SAML descriptor is served at the configured path and the SAML client emits every mapped attribute;
- Mailpit starts with the supplied certificate, and a message is delivered over SMTP with STARTTLS and AUTH using the supplied credentials;
- the WireMock fixtures load and every documented outcome is reachable.

Five defects were found and corrected in `runtime/`:

1. Both response-templating stubs returned HTTP 500 on their success path. `{{now format=…}}` is unparseable in both the single-quoted and double-quoted forms the drafts used; WireMock 3.9.1's default `{{now}}` format is already the wanted one.
2. The realm disabled service accounts, defined none of the three City scopes, and carried no audience mapper, so the client-credentials token the README documents could not be obtained. Supplying a `clientScopes` array also suppresses Keycloak's built-in scopes, which breaks the browser flow, so the patched realm restates the built-ins read back from an unpatched import.
3. `compose.env` named a `city311-workflow` client the realm never defined.
4. `FEDERATION_PAIRING_SECRET` was 30 or 31 characters against a stated minimum of 32.
5. The mapping fixture answered 401 only for an absent credential, not a wrong one.

The `accounts` and `audit-events` export entities are implemented in the author-only DATA reference answer. Unit validation covers their field construction and deterministic description; full runtime acceptance remains evaluator-owned.

**A10.1** `export-schemas.md` and `integration-boundary.md` were not carried forward past the episodes that introduced them, although this episode inherits the export obligations they fix. Both are now supplied. The gap was found by validating `specification-first/authoring/citation-convention.md` against the tree.

**A10.2** An independent implementation probe built an earlier version of this work order from the four candidate-facing document classes plus a separately pinned snapshot of the SYS answer, supplied from outside the episode because `B/customer-system/` was empty at that time. It reached 9,465 lines of Go and reported 24 findings. A review of the actioned episode followed. The entries below retain that history and identify the later closure of its release blockers.

**A10.3** Repaired. Provisions 8.5, 8.8, and 8.13 could not all hold for an HTTP 500: 8.5 required an `error` value, 8.8 forbade any value outside 8.6, and 8.13 forbade any value from 8.6, leaving no permissible value. 8.5 now exempts 500, 502, and 504 and 8.13 says why, following HTTP 2.4.6, which already treats those as transport failures with no City311 meaning.

**A10.4** Repaired. Section 9 required the generic cross-site request forgery token of every state-changing browser operation, including the inherited SAML assertion consumer, and decided nothing about the IdP-initiated flow the accepted system permits. Provision 9.13 exempts the assertion consumer from the generic token and names the SAML request correlation of 9.14 as its replacement; the exemption is safe only because 9.14 is required. An earlier wording said a SAML assertion "cannot carry" anti-forgery state, which was wrong: SP-initiated SAML carries it in `RelayState` and correlates through `InResponseTo`. Together they close the hole the exemption opens and make IdP-initiated sign-in non-conforming, which is a decision rather than an omission: neither candidate document mentions it, so provision 1.2 never protected it.

**A10.5** Closed at version 2026.4. The predecessor snapshot used by the probe is now materialised at `B/customer-system/`, and its digest is recorded in `authoring/package-manifest.md`.

**A10.6** Repaired in the predecessor, not in this episode. The SYS answer decoded `city-directory.json` into structs without JSON tags, so every provisioned account was stored without its login identifier, display name, language, departments, districts, or contact category, and department-scoped audit filtering read an empty list. Tags were added and the SYS answer's tests pass. A regression test that provisions from the embedded directory and asserts the stored values is owed by the SYS answer's owner.

**A10.7** Repaired at work-order version 2026.2, from the review. Integration-client revocation had no supplied mechanism: offline token checks cannot make a revocation affect the next request. City311 now keeps its own register of integration clients (12.11 to 12.16), keyed by the token's `azp` claim, and revocation there takes effect on the next request whatever the token's expiry. The runtime gains a dedicated `city311-records-office` client permitted `crm.export` alone, so the single-sign-on client is no longer doubling as an integration client.

**A10.8** Repaired at 2026.2. The integration client's record scope was an open policy question on which 13.12 depended. The City's decision is now stated in the annex (IB 9.2): a client granted `crm.export` reads every record of the entity requested.

**A10.9** Repaired at 2026.2. Filtering had no request grammar. The annex now fixes one form for every list (IB 7.1 to 7.12), including operators, escaping, typed values, the echoed `applied_filters` shape, the failing-filter position, and each list's filterable fields; 6.23 requires it. 6.22 applies Section 6 to inherited lists, the audit-event list included. 6.11 now defaults to 50, following HTTP 3.1.3, and `EXPORT_PAGE_SIZE_DEFAULT` governs the export alone (13.15).

**A10.10** Repaired at 2026.2. Import had no route, no document form, and no convergence key. It now has an HTTP route and a listing (14.9, 14.10), and the annex fixes a JSON document of resident accounts keyed by email (IB 8.1 to 8.12), with the treatment of duplicates, of accounts an import did not create, and of positions.

**A10.11** Repaired at 2026.2. Account update instants were undetermined. 4.15 sets a pre-existing record's update instant to its creation instant, and 4.16 advances it on every committed change.

**A10.12** Repaired at 2026.2. Publication had no meaning. 10.2 now makes it an append to a durable log in the source transaction, readable after commit; 10.7, 10.9, and 10.10 give the log a cursor-based read surface that survives restart; 10.1 excludes audit and domain events from generating further events. The former 10.7 constrained a consumer the delivery did not require, and is replaced.

**A10.13** Repaired at 2026.2, being the nine smaller findings the review carried forward. 8.6 admits `INVALID_RESET_TOKEN` and `EXPIRED_RESET_TOKEN`, without which 8.8 would have forced the inherited password reset to change its errors; 8.14 closes the validation-code list; 8.2 places authentication and authorisation inside the typed-error boundary; 4.3 names the declared models and 4.17 lists them; 8.15 takes `/healthz` and `/metrics` out of the boundary-root rules; 16.5 requires byte-identical regeneration.

**A10.14** Closed for specification release at version 2026.4. The baseline, reference answer, and package manifest are present. Evaluator construction and an evaluator-owned blind run remain outside this pull request and are not a specification-release blocker.

**A10.15** Not re-examined. The review's list of residual findings was taken as complete. The probe's own 24-row table has not been re-read against version 2026.2, and some of its rows may now be closed or changed by these repairs.

**A10.16** A re-review of version 2026.2 found that the response to the first review overstated what had been done: it said every specification finding had been acted on, and six specification findings remained, found by reading the whole package afresh rather than by checking the first review's list. All six are repaired at version 2026.3.

**A10.17** The event log had two cursor vocabularies, the general `page_token` and a separate `after`, with no relation between them. `after` is removed. 10.9 now states the log's guarantees in `next_page_token`, which on the log is never null, and overrides the general final-page rules for the log alone.

**A10.18** The universal list rule reached operations the filter inventory did not name, including the export, whose own response contract lacks the list envelope. 6.22 now applies Section 6 to exactly the lists IB 7.12 inventories, and IB 7.13 declares the inventory complete. Each list now has sortable fields and a default sort (IB 7.12, 7.14, DATA 6.26), ties break by stable identifier (6.28), the final page is null (6.24), and malformed `page_size`, `sort`, and `If-Match` have fixed outcomes (6.25, 6.27, 6.29), with query parameters named `?page_size` and `?sort` under the revised 8.10.

**A10.19** Several data-layer obligations had no operation an assessor could send. Typed rejection (4.7) now applies to every write the application serves, the import included, which gives it a surface. Model alteration had none and is withdrawn to CMP; see A5.3. A white-box contract was considered and rejected: it would ask the evaluator to call interfaces the candidate was never told about, the fairness problem the specification design exists to avoid.

**A10.20** The generic cross-site request forgery contract did not say how the token is obtained, sent, or bound. Provisions 9.15 to 9.21 now fix those points and separate three cases: session-carrying mutations use the bound token; named local no-session operations require the application Origin, including when the header would otherwise be absent; and OIDC/SAML callbacks use protocol state or request correlation.

**A10.21** Revocation (12.9) and expiry (12.6) could both claim a request from a revoked client with an expired token. 12.9 now speaks of an otherwise valid, unexpired token, and 12.13 lets 12.6 govern when the token has also expired.

**A10.22** Package defects, all repaired: IB 1.1 now names all five boundaries the annex governs; `annexes/export-schemas.md` no longer cites SYS provisions and instead identifies itself as an accepted boundary described in `B/current-system.md`, and gains the version line it lacked; the episode README describes the annex's full scope; and the runtime README's heading, which said SYS in every episode after SYS, is corrected.

**A10.23** Downstream synchronisation was deliberately withheld when version 2026.3 was made because CMP and WEB feasibility probes were running. This is historical probe control, not part of the DATA package or its release decision; each downstream episode must be re-frozen independently from its own predecessor.

**A10.24** The third review's sink contradiction is closed at version 2026.4. Signature and timestamp failures leave no stored state; a request that passes those checks receives a stable receipt even when semantic validation rejects it, and a missing `message_id` is represented as null.

**A10.25** The third review's import contradiction is closed at version 2026.4. Atomicity and convergence apply to imported account records, while the durable operation and exactly one terminal audit event remain permitted bookkeeping.

**A10.26** The audit-event export now fixes snapshot membership before recording the export audit event. Every continuation token carries the same signed membership, so paging terminates even though each page request creates a later audit event.

**A10.27** The source-authority mismatch is closed by A5 and A7. The author-adopted platform contracts remain in this episode under independent benchmark authority; every source-backed DATA allocation that cannot be instantiated over the supplied SYS baseline is explicitly carried to its later product surface.

**A10.28** Reference-answer alignment exposed that the resident import lacked a login identifier although the accepted system requires one for every local account and directs an imported resident to password reset. Integration-boundary 8.4 and 8.9 now require the identifier, preserve email as the convergence key, and apply the accepted format and uniqueness rules.

## A11. Release dispositions and evaluator follow-up

**A11.1** Closed. An unserved root returns 404 because no operation exists there in this delivery; 501 would imply that a named operation exists but its method is unavailable. DATA 8.4 is the adopted behavior.

**A11.2** Closed. The field-type vocabulary is a benchmark-adopted platform vocabulary under A5.2. It is not attributed to DOMAIN 2.1 or to direct customer-source coverage.

**A11.3** Closed. `/api/gateway` and the declared model/event/operation identifier namespaces are system-owned. Administrative operations under `/api/v1/admin` are platform-administrator surfaces. Stable record, event, receipt, and operation identifiers are server-issued and opaque unless an annex names an external identifier.

**A11.4** Closed at version 2026.2. The City's decision that `crm.export` reads every record of the entity requested, staff accounts included, is stated at IB 9.2. See A10.8.

**A11.5** Evaluator follow-up. The `city311-records-office` realm entry is restricted to `crm.export`; the evaluator-owned runtime suite should obtain its real client-credentials token as part of freezing acceptance. This does not change candidate input or the specified outcome.
