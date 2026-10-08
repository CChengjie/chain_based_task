# SYS benchmark-author task record

Audience: benchmark authors only
Candidate distribution: excluded

This record defines the construction and evaluation boundary for the adjacent self-contained episode. It documents the consolidation of the SYS scope into one node and the first use of an inherited baseline in the consolidated sequence.

## A1. Episode identity and boundary

**A1.1** The task identifier is `C311-REF-SYS`.

**A1.2** The task title is `City311 people, access, and administration`.

**A1.3** The construction method is intentional architectural reconstruction (approach A), continuing the method used for `C311-REF-FND`.

**A1.4** The episode is the second node of the consolidated sequence and the first that begins from an accepted delivery.

**A1.5** The complete candidate input consists of `B/`, `R/`, `runtime/`, and `annexes/` in the parent directory.

**A1.6** The node's scope is SYS-01..05 as assigned by the SYS-CUMULATIVE chain in `CChengjie/chain_based_task` (`compressed-chains/02_SYS-CUMULATIVE/authoring/requirements-detail-table.md`).

**A1.7** The authoring specification stack in `compressed-chains/project-contract/` governs. The implementer specification draft is a cross-checked source; its mapping is `compressed-chains/project-contract/implementer-specification-crosscheck.md`.

**A1.8** The long-term authoring specification, this record, the regression register, the reference answer, evaluation material, manifests, and future episode material are excluded from candidate input.

**A1.9** This episode and its reference answer are a provisional benchmark-author construction. Neither this Git commit nor this record establishes or changes task separation; the current chain allocation and its responsible annotator remain authoritative.

**A1.10** This task commit is self-contained. It carries its complete candidate package, including a materialised FND baseline, and all author-side review material and reference-answer content needed for SYS. Reviewing or running SYS does not require the FND task commit to be checked out separately.

## A2. The inherited-obligation split

**A2.1** This episode changes what B contains. In the superseded three-stage exemplars, B held a normative `effective-requirements.md` listing every inherited provision, and the candidate read it. That document is withdrawn from candidate input.

**A2.2** The decision was raised by the evaluator author and agreed jointly. It rests on two grounds. A consolidated schedule of already-accepted requirements is not an artefact any customer produces, so it fails the naturalness rule the work orders are held to. More importantly, inferring the implicit contract of an existing system is a substantial part of the work being measured; supplying that contract as a checklist turns regression avoidance into reading comprehension and empties the accumulated-obligations dimension of the chain's own scoring.

**A2.3** The inherited obligations are split three ways.

| Destination | Contents | Candidate sees it |
| --- | --- | --- |
| `B/current-system.md` | Every discoverable positive behavior of the accepted delivery, as description | Yes |
| `R/work-order.md` Section 2 | The City's standing prohibitions and redaction rules | Yes |
| `authoring/regression-register.md` | All 103 inherited provisions, numbered, with the four changed ones marked | No |

**A2.4** The carve-out in Section 2 is not a convenience. Twelve of the 103 inherited provisions are prohibitions or exclusions, and a prohibition cannot be recovered from source. Reading the accepted delivery end to end does not reveal that omitting cookie values from logs was required rather than incidental; absence of a thing is not evidence of a rule against it. Scoring a candidate against an undiscoverable rule it was never given would be an authoring defect, not a candidate failure.

**A2.5** The mapping from the register's prohibitions to Section 2 is:

| Register | Work order | Note |
| --- | --- | --- |
| 1.3 prebuilt executable | 2.1 | Verbatim |
| 1.6 build reads outside the tree | 2.2 | Verbatim |
| 5.6 later-capability configuration | 2.3 | "the current delivery" reads "this delivery" |
| 11.8 health before provisioning | 2.4 | Verbatim |
| 2.6 build identity in health | 2.5 | Verbatim |
| 10.2 credentials in outage health | 2.6 | Reworded from "the unavailable-health response" |
| 6.4 public error redaction | 2.7 | Verbatim |
| 7.6 log redaction | 2.8 | Verbatim |
| 8.8 bounded metric path label | 2.9 | Verbatim |
| 8.9 metric redaction | 2.10 | Verbatim |
| 11.7 repeated provisioning | 2.11 | Verbatim |
| 4.5 diagnostic redaction | 2.12 | Separated from the diagnostic's shape, which is stated at work-order 4.4 |
| — | 2.13 | New: extends 2.7, 2.8, and 2.10 to the personal details, message bodies, and file contents this delivery introduces |

**A2.6** Descriptive prose in `B/current-system.md` carries no provision numbers and states no obligation. Where the work order needs an inherited behavior to be binding, it states that behavior itself rather than citing the description. `R/work-order.md` contains no reference to any document the candidate does not hold.

**A2.7** The evaluator scores inherited obligations from the register, not from the work order. The register marks the four provisions the current delivery changes, so a change required by `R` is not mistaken for a regression.

## A3. Frozen starting state

**A3.1** The product root supplied for implementation is `B/customer-system/`.

**A3.2** It is a byte-identical copy of the canonical FND answer at `../../C311-REF-FND/ref-answer/customer-system/`. The frozen manifest records the copy; no branch commit is used as a substitute for that content identity.

**A3.3** The copy retains the previous delivery's `DELIVERY-NOTES.md`. The current work order requires that file to be replaced by notes for this delivery, so its presence is deliberate and is described in `B/current-system.md`.

**A3.4** The starting state is expected to satisfy every provision of the regression register and to fail every provision of `R/work-order.md` other than those the foundation already satisfies by construction.

**A3.5** Runtime values and the annexes are candidate input outside the product root and are excluded from the product delta.

**A3.6** The compressed cumulative package at `compressed-chains/02_SYS-CUMULATIVE/` carries its own `B`, already containing the SYS-01..04 product state. That package belongs to the older cumulative acceptance packaging and does not determine the specification-first baseline. For this sequence the accepted FND answer is the canonical B product tree, and nothing else is.

**A3.7** `authoring/B-product-manifest.tsv` freezes the candidate's product baseline, `authoring/reference-answer-manifest.tsv` freezes the canonical answer, and `authoring/B-to-reference-answer-delta.tsv` records their product delta. They exclude evaluator material and the unrelated historical staging files at repository root.

## A4. Intended answer state

**A4.1** The answer is the first product state that holds people, credentials, sessions, roles, scopes, administered public surfaces, audit records, outbound mail, and attachments.

**A4.2** The answer contains no service request, constituent relationship, note, reminder, workflow, custom field, report definition, CivicWorks or mapping integration, or browser implementation.

**A4.3** The canonical answer is `../ref-answer/customer-system/`. It is a compact, purpose-built implementation of the episode specification. Conformance to the supplied B, R, runtime, and annexes is required; reconstruction of unrelated capabilities from the development reference repository is not.

**A4.4** The answer preserves the canonical FND behavior and adds only the product surfaces instantiated by this episode. Deferred surfaces in A7 are absent by design.

## A5. Register construction and baseline changes

**A5.1** `authoring/regression-register.md` is the set of FND provisions that remain in force, renumbered into its own scheme.

**A5.2** The mapping from the FND work order to the register is:

| FND work order | Register | Disposition |
| --- | --- | --- |
| 1.1 | — | Delivery instruction; restated as work-order 1.1 |
| 1.2–1.9 | 1.1–1.8 | Carried, shifted by one |
| 2.1–2.6 | 2.1–2.6 | Carried unchanged |
| 3.1 | 3.1 | Carried; the reference to the FND execution frame is replaced by "the supplied runtime values" |
| 3.2–3.13 | 3.2–3.13 | Carried unchanged |
| 4.1–4.7 | 4.1–4.7 | Carried; 4.1's `HTTP_METRICS` row drops "in this delivery" |
| 5.1–5.12 | 5.1–5.12 | Carried; 5.6 reads "the current delivery" |
| 6.1–6.4 | 6.1–6.4 | Carried unchanged |
| 7.1–7.6 | 7.1–7.6 | Carried unchanged |
| 8.1–8.9 | 8.1–8.9 | Carried unchanged |
| 9.1–9.3 | 9.1–9.3 | Carried unchanged |
| 10.1–10.3 | 10.1–10.3 | Carried unchanged |
| 11.1–11.9 | 11.1–11.9 | Carried; 11.7 reads "provisioned content" rather than "provisioned help content" |
| 12.1–12.23 | 12.1–12.23 | Carried unchanged |
| 13.1–13.9 | — | Delivery notes are settled per delivery; restated as work-order Section 20 |
| 14.1–14.6 | — | Execution frame is settled per delivery; restated as work-order Section 21 |

**A5.3** Only Section 1 shifts. Every other register number equals its FND work-order number, so an evaluator holding the accepted FND delivery can cite either document without a translation table.

**A5.4** Four registered provisions are changed by this delivery. Each is a genuine change of obligation, and each is marked at its entry in the register.

| Register provision | Changed by | Reason |
| --- | --- | --- |
| 4.1 active inputs | Work-order Section 4 | Eleven inputs are added for sessions, seed credentials, mail, and identity |
| 10.3 sole network connection | Work-order Section 5 | The application must now reach the City's mail service and identity provider |
| 12.1 catalogue is the source of help content | Work-order Section 13 | An administered published state becomes the source once help is published |
| 12.16, 12.19, 12.20, 12.21 language preference | Work-order Section 14 | An authenticated caller's account preference joins the selection order |

**A5.5** Register 3.4 is unchanged. The City's mail service and identity provider are supplied in `runtime/city-services.yml` and are started separately, so the delivered deployment still starts with only `postgresql` and `application` active. Work-order 3.3 makes that boundary explicit.

**A5.6** An earlier draft carried an express supersession of register 3.4 that restated it identically. It was removed; a supersession that changes nothing misleads a reader about what the delivery alters.

**A5.7** Because the register is not candidate input, the work order no longer names superseded provisions. Work-order 1.2 and 1.3 state the general rule, and each changed obligation is stated positively in its own section. This is also the more natural form: a customer says what it now wants, not which clause of a previous contract it is amending.

## A6. Allocation and instantiation

**A6.1** Allocation and instantiation are separate, following the convention provisionally agreed for `chain_based_task` PR #2. The chain's requirements tables allocate a provision to a chain. A provision is instantiated in an episode when the product surface it depends on exists in that episode. Contract ownership says where a provision is defined, not which task must instantiate it. We do not have authority to change the allocation, and have not changed it.

**A6.2** Every allocated provision carries one of five dispositions.

| Disposition | Meaning |
| --- | --- |
| Instantiated | Specified in this work order and exercisable in this episode |
| Partly instantiated | Some of the allocated scope is specified here; the remainder is deferred and tracked in A7 |
| Observation-only | Present in this episode as a stated fact, but not independently exercisable until a later surface exists |
| Deferred | Not specified here because its dependent surface does not exist; retained in A7 for the delivery that introduces that surface |
| Excluded as author-derived | Not traceable to a governing contract; excluded unless a contract subsequently adopts it |

**A6.3** The chain's SYS-01..05 rows are dispositioned as follows.

| Chain node | Allocated scope | Disposition | Work order |
| --- | --- | --- | --- |
| SYS-01 | Roles, permissions, department and district scope control | Instantiated | 7.1–7.13, 8.1–8.10 |
| SYS-01 | 403 `FORBIDDEN` for the unauthorised, 401 `UNAUTHENTICATED` for the unauthenticated | Instantiated | 8.2, 8.3 |
| SYS-01 | Generic user, role, and membership administration | Excluded as author-derived | See A6.5 |
| SYS-02 | Local sign-in and sign-out | Instantiated | 9.1–9.14 |
| SYS-02 | OIDC and SAML | Instantiated | 11.1–11.16 |
| SYS-02 | Account linking | Instantiated | 11.17–11.32 |
| SYS-02 | Sessions | Instantiated | 9.5–9.14 |
| SYS-02 | Password lifecycle | Instantiated | 10.1–10.27 |
| SYS-02 | Secret protection | Instantiated | 5.2–5.4, 12.3, 12.9, 12.12 |
| SYS-02 | SCIM provisioning | Excluded as author-derived | See A6.5 |
| SYS-03 | Administrator configures branding, content, language | Instantiated | 13.1–13.6, 13.33–13.40, 14.1–14.8 |
| SYS-03 | Preview, publish, versions, rollback | Instantiated | 13.7–13.16, 13.37–13.40 |
| SYS-03 | Concurrency conflict protection | Instantiated | 13.17–13.21 |
| SYS-03 | Custom-field and contact-category administration | Deferred | A7.4 |
| SYS-04 | Audit | Instantiated | 15.1–15.16 |
| SYS-04 | Mail templates, send, retry, idempotency | Instantiated | 16.1–16.36 |
| SYS-04 | Role-scoped export | Instantiated | 18.1–18.14 |
| SYS-04 | ICS reminders | Deferred | A7.1 |
| SYS-05 | Attachment validation and authorised download | Partly instantiated | 17.1–17.20; A6.4 |
| SYS-05 | HTML sanitisation | Instantiated | 16.6–16.9, 16.34–16.36 |
| SYS-05 | Export privacy boundaries | Instantiated | 18.2, 18.5, 18.7 |
| SYS-05 | Reports and CSV | Partly instantiated | CSV at 18.3, 18.9, 18.12–18.14; the report catalogue is deferred, A7.2 |

**A6.4** Three items are observation-only at this node.

| Item | Work order | Why it cannot yet be exercised |
| --- | --- | --- |
| Anonymous staged-attachment bearer receipt | 17.10 | The token is consumed by a public submission, which the C311 chain introduces. At this node an anonymous stage is retrievable by nobody, which 17.16 states. |
| `workflow_designer` authority | 7.1 role table | The role holds an authenticated session and no further authority until the AUT chain introduces workflow definitions. The role table says so rather than leaving it implied. |
| `integration_kind` values other than `MAIL` and `IDENTITY` | 19.4 | The vocabulary is closed and complete, but only two integration records exist. See A11.4. |

**A6.5** Two items are excluded as author-derived. SCIM provisioning appears in the superseded `C311-REF-SYS-02` exemplar but in no governing contract; it stays excluded unless a contract adopts it. Generic user, role, and membership administration has no family in the HTTP API Contract (10.1.1), and the chain's own expected results mark it author-derived and exclude it from City311 requirement coverage; this episode provisions the City's people from `annexes/city-directory.json` instead, which is both contract-faithful and the more natural customer artefact.

## A7. Deferred provisions retained for later delivery

**A7.1** Each entry below is allocated to this chain and is not instantiated here. Each is retained so that the delivery introducing its dependent surface instantiates it. None of these is withdrawn, and none may be dropped silently.

| Ref | Deferred scope | Governing contract | Blocking surface | Instantiate at |
| --- | --- | --- | --- | --- |
| A7.1 | Staff reminders; ICS import and export | EXTERNAL 7.1–7.2; SPEC 8.3; DOMAIN 5.3; HTTP 8.1.1 reminder rows, 9.1.1 `calendar` | A reminder is defined as belonging to a service request (DOMAIN 5.3.1); no service request exists | The delivery that introduces the service request, in the C311 chain |
| A7.2 | The five-report minimum catalogue; saved and shared report definitions | DOMAIN 10.1–10.2; SPEC 10.3.1, 10.3.4; HTTP 9.1.1 `reports` | Every catalogue report computes over service requests and follow-up actions | RPT, against C311 data |
| A7.3 | Account deletion; anonymisation; the retention tombstone | DOMAIN 9.2.1–9.2.3; SPEC 10.2 | A tombstone exists to preserve business references from records that do not yet exist | The privacy delivery, after C311 |
| A7.4 | Custom-field definitions; contact-category administration | SPEC 9.3; DOMAIN 12; HTTP 10.1.1 `categories`, `custom_fields` | Both administer fields on modules the CMP chain owns | CMP |
| A7.5 | Integration-client OAuth tokens and scopes; the paged export API | HTTP 11.1–11.2; EXTERNAL 4.4 | Both serve integration clients reading business records | DATA, against C311 data |
| A7.6 | Workflow definitions, activation, and execution history | SPEC 8.5; HTTP 9.1.1 `workflows`, 9.2 | Workflow triggers and actions operate on service requests | AUT |

**A7.2** A7.1 and A7.2 are the two entries the chain's SYS-04 and SYS-05 rows allocate to this node explicitly. The chain owners should be told that they are deferred rather than withdrawn, as the FND scope conflict was.

**A7.3** The `contact_category` vocabulary is used as a closed list in this episode without an administration surface. That is a use of A7.4's vocabulary, not an instantiation of A7.4.

## A8. Construction decisions

**A8.1** Staff accounts, roles, and memberships are provisioned from `annexes/city-directory.json` rather than administered through a product API. The HTTP API Contract has no user or role administration family (10.1.1), and the chain's own expected results mark generic role and membership administration as author-derived and exclude it from City311 requirement coverage. Provisioning from a City-supplied directory is both faithful to the contract and the more natural customer artefact.

**A8.2** The City's mail service and identity provider are supplied as the City's own systems in `runtime/city-services.yml`, not as services the candidate delivers. A customer that already runs an identity provider gives its address; it does not ask a supplier to build one.

**A8.3** The directory contains two service agents in different departments and districts. The chain's expected results require cross-department and cross-district boundaries to be exercised independently; one agent cannot demonstrate both.

**A8.4** The identity realm gives `federated.manager` the email `publicworks.manager@city.example`, which is also a provisioned local account. This makes the account-linking obligation in 11.17–11.20 reachable without any additional fixture.

**A8.5** The realm also contains `federated.unverified`, whose `email_verified` claim is false, so that 11.8 has a subject.

**A8.6** The translation catalogue is extended rather than replaced. Its `help` and `service_request_status` members are byte-identical to the FND annex, which keeps registered provisions 12.1, 12.6, and 12.13 satisfiable by the same data.

**A8.7** The catalogue's `content.TERMS` member deliberately has no `VI` text, exercising the language-fallback obligation on a surface introduced by this delivery. The FND gaps (`staff.report.create` VI, `admin.branding.publish` ES, `REOPENED` VI) are retained.

**A8.8** Public branding and public content are provisioned as drafts and are not published. A record with no published state returns the same 404 as an unknown key (13.25). This keeps publication something the administrator does, which is what makes 13.10 to 13.16 observable, rather than something provisioning has already done.

**A8.9** Help is the exception: the accepted delivery already provisions published help content, so 13.29 fixes that provisioned content as version 1 of the published state. Without that provision the delivery and the accepted system would contradict each other.

**A8.10** Mail templates are held in the catalogue alongside help and content, so the City supplies its own wording in all three languages, and 16.12 can require the recipient's preferred language.

**A8.11** Section 21 states the execution frame in the same form as FND Section 14, extended with the City services. 21.2 is the only provision that names a runtime file, because the frame has to say what is running before the delivery is launched.

**A8.12** Section 20 keeps the declared-block convention and adds `seed_accounts`, so the acceptance process can sign in as the City's people without reading the implementation.

**A8.13** The work order closes with the same implementation-choices sentence as FND rather than an enumeration of non-required aspects.

**A8.14** `annexes/export-schemas.md` is normative and therefore carries atomic `x.y` provisions in the same form as the work order, with its column-table rows addressable by header name. The work order cites annex provisions by number. An annex that stated rules in unnumbered prose could not be cited, amended, or dispositioned like any other normative material.

**A8.15** The annex fixes only interfaces this episode instantiates. It describes no export for a deferred capability, so it introduces no surface the work order does not require.

**A8.16** The two preview representations and the administration read representation were added after review found them undetermined: the work order named the operations but fixed no response shape, so a deterministic assessment would have had to invent one. They are stated as provisions rather than annexed, being small enough to read in place.

**A8.17** The reference answer is judged against the episode specification, not by source or feature parity with `corteza_fde`. This permits a small answer whose implementation structure differs from the development repository while retaining every observable obligation in the candidate package.

**A8.18** SAML now carries `actorType` explicitly. The work order, supplied realm, and answer use the same attribute name, avoiding an implementation-specific inference from roles.

**A8.19** Provision identifiers in the delivery-notes YAML are quoted strings. Bare YAML numerals would collapse identifiers such as `10.10` into `10.1`, making the declared evidence ambiguous.

## A9. Provenance

**A9.1** Each work-order section derives from the authoring stack as follows. `SPEC` refers to `city311-system-specification.md`, `HTTP` to `city311-http-api-contract.md`, DOMAIN to `city311-domain-contract.md`, EXTERNAL to `external-systems-contract.md`, RUNTIME to `runtime-and-delivery-contract.md`, and PLATFORM to `platform-boundaries.md`.

| Work-order section | Authoring basis | Chain clauses |
| --- | --- | --- |
| 1 Delivery basis | RUNTIME 1.1, 8.2.4 | — |
| 2 Continuing City rules | RUNTIME 1.1, 3, 6, 7, DOMAIN 9.1.3 | 6.5.4 |
| 3 Composed deployment and City services | RUNTIME 2, SPEC 11.1.2 | — |
| 4 Startup configuration | RUNTIME 3, SPEC 11.1.2, EXTERNAL 1.1, 4.1, 6.1 | 3.3.2 |
| 5 Outbound connections | RUNTIME 6, SPEC 11.1.4, DOMAIN 9.1.3 | 6.5.4 |
| 6 The City's people | SPEC 5.1.1, HTTP 6.1.1, DOMAIN 3, 13.1.2–13.1.3 | 4.1.1 |
| 7 Roles, departments, districts | SPEC 4.1.1–4.2.6, 5.1.2–5.1.3, DOMAIN 2.1.1 | 4.1–4.3 |
| 8 Authorisation outcomes | HTTP 1.3.1–1.3.4, 2.4.1–2.4.3, SPEC 4.2.5–4.2.6 | 4.3, 6.5.1 |
| 9 Local sign-in and sessions | HTTP 6.1.1, 1.2.2–1.2.3, DOMAIN 8.4.1, SPEC 5.1.4, 5.1.6 | 3.3.2, 6.5.2 |
| 10 Password and identifier lifecycle | DOMAIN 8.1–8.3, HTTP 6.1.1, 2.3.1 | 10.5 |
| 11 Federated sign-in | EXTERNAL 4.1–4.3, HTTP 6.1.1, SPEC 5.1.5 | 7.5 |
| 12 Identity and integration administration | HTTP 10.1.1, 10.2, 10.3, SPEC 11.1.3–11.1.4, EXTERNAL 4.3.6–4.3.7 | 6.5.4, 11.3 |
| 13 Branding, content, help | SPEC 9.1–9.2, HTTP 10.1.1, 3.2, 7.3, DOMAIN 11.1.1 | 4.1.1, 6.7, 7.1, 10.7 |
| 14 Language preference | HTTP 7.4, 7.3.3, DOMAIN 1.3, SYS 12 | 8.4.1 |
| 15 Audit | SPEC 10.1, DOMAIN 9.1, HTTP 9.1.1, 3.1 | 9.7, 7.10 |
| 16 Outbound mail | EXTERNAL 6.1–6.3, SPEC 8.4, HTTP 4.1, 9.1.1 | 7.4, 9.3.6–9.3.7, 11.5 |
| 17 Attachments | HTTP 5.1, 5.4, DOMAIN 5.4 | 6.5.3, 7.7 |
| 18 Export | SPEC 10.1.4–10.1.6, 10.3.2, DOMAIN 10.3, HTTP 9.1.1; exact form in `annexes/export-schemas.md` | 10.6, 11.5.7 |
| 19 Provisioning and starting data | RUNTIME 5, DOMAIN 2.1.1, 2.3.1, 13.1 | — |
| 20 Delivery notes | RUNTIME 8.1 | — |
| 21 Execution frame | RUNTIME 8.2.4 | — |

**A9.2** This episode amends the authoring stack once. DOMAIN 8.4.1 limited the 30-minute idle and eight-hour absolute session expiry to a federated local session. Work-order 9.9 and 9.10 apply it to every session, because a product with two session policies would be arbitrary and the narrower wording was an artefact of the clause's position in the federated subsection. DOMAIN 8.4.1 is reworded and DOMAIN 8.4.2 is added to state that it covers both authentication paths. The domain contract moves from version 3.1.0 to 3.2.0.

**A9.3** Construction of the answer exposed a second authoring ambiguity: SYS introduces constituent account fields before C311 introduces the extended constituent profile. DOMAIN 3.1.2 records that these are one progressively extended record, moving the domain contract from version 3.2.0 to 3.2.1.

**A9.4** Cross-episode review exposed a field-identity conflict: the earlier SYS draft treated the verified email as the login identifier, while DOMAIN 3.1.1 and the reference implementation keep a local handle and verified email as separate fields. SYS now introduces both fields and accepts either on local sign-in. DOMAIN 3.1.2 records that both survive the later constituent extension, moving the domain contract from version 3.2.1 to 3.2.2.

**A9.5** No modal strength was raised anywhere in this episode. Every MUST in the work order derives from a MUST in the authoring stack.

## A10. Validation

**A10.1** Provision numbering is sequential within every section of `R/work-order.md` (323 provisions across 21 sections) and of `authoring/regression-register.md` (103 provisions across 12 sections). Every cross-reference in the work order resolves within the work order; the work order names no document the candidate does not hold.

**A10.2** The canonical answer compiles and its delivered Go tests pass under the declared Go 1.24.1 toolchain. Its container image builds, reports the `C311-REF-SYS` release identity, and its Compose file resolves with non-secret placeholder values. These are construction checks only; evaluator programs and evaluator run records remain outside this change.

**A10.3** The supplied runtime was executed on a Linux host with Docker 29.4.2 and Compose v2.40.2, against the pinned images. The Keycloak realm imports cleanly; the issuer in the OIDC discovery document is byte-identical to `OIDC_ISSUER_URL` whether fetched from inside the network or from the host, so the pinned `KC_HOSTNAME` does prevent the origin drift it was added for; the SAML descriptor is served and the SAML client emits every mapped attribute; Mailpit starts with the supplied certificate and a message is delivered over SMTP with STARTTLS and AUTH.

**A10.4** Two realm defects were found and corrected. Service accounts were disabled, none of the three City scopes existed, and no audience mapper was present, so the client-credentials token this episode's README documents could not be obtained. Supplying a `clientScopes` array also suppresses Keycloak's built-in scopes and breaks the browser flow, so the patched realm restates the built-ins read back from an unpatched import.

**A10.5** The mail certificate is not signed by a public authority, so a delivery verifying the chain must trust `runtime/mail/certs/mail.crt` and connect by the name `MAIL_SMTP_ADDR` carries. The execution frame now says so; previously the work order required STARTTLS and was silent on trust, which would have failed a strict implementation and passed a lax one.

**A10.6** The catalogue extension was generated from the FND annex. Its `help` and `service_request_status` members were compared to the FND annex and are identical, and all sixteen English values were compared to DOMAIN 11.2.2 and 2.1.2 and match.

## A11. Open items

**A11.1** The superseded `C311-REF-SYS-02` exemplar required a SCIM surface that no governing contract mentions. A6.5 excludes it as author-derived. If the City is later held to a provisioning boundary, a contract must adopt it first; it must not re-enter through an exemplar.

**A11.2** The `integration_kind` vocabulary at 19.4 intentionally carries five durable values while this episode provisions only `MAIL` and `IDENTITY`. The other values are shared vocabulary reserved for later instantiated integrations; A6.4 records them as observation-only so they create no additional integration record in SYS.

**A11.3** The SYS constituent account is the initial constituent representation: its account identifier is retained as the later `constituent_id`, and its local login identifier, verified email, display name, preferred language, contact category, and email opt-out value become the corresponding fields of the extended constituent. C311 extends that record instead of creating a second person. DOMAIN 3.1.2 records this decision. This follows the reference implementation's separation of the local handle from the verified email and removes the earlier SYS-only conflation of those fields.

**A11.4** Owner rules are needed for the namespaces this episode introduces, as they were for RUNTIME-8, DOMAIN-12, and DOMAIN-13.

**A11.5** The inherited-obligation split in A2 is now the architecture for every later episode. `C311-REF-FND` is unaffected because nothing was accepted before it, but the superseded three-stage exemplars still carry `B/effective-requirements.md` in candidate position. They are retained for comparison only and have not been converted.

**A11.6** The evaluator needs to state, per registered provision, whether it is scored at this node. Without that, a candidate that never implements a registered behavior and a candidate that breaks one are indistinguishable in the report. The rule proposed for this is that a registered provision is scorable only where it is described in `B/current-system.md` or restated in work-order Section 2; every registered provision not changed by `R` currently satisfies that test.

**A11.7** A7 must be carried forward into each later episode's record. A deferred provision that is not restated at the delivery introducing its surface is a silent loss, and nothing in the current material would detect one.

**A11.8** The episode carries 323 provisions. The chain defines SYS-CUMULATIVE as a single cumulative node and we do not have authority to change the split, so the size follows the allocation. It is recorded here as a fact for the authors rather than as a question.
