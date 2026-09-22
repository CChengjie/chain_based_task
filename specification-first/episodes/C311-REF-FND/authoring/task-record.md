# FND benchmark-author task record

Audience: benchmark authors only
Candidate distribution: excluded

This record defines the construction and evaluation boundary for the adjacent self-contained episode. It documents the consolidation of the foundation scope into one node.

## A1. Episode identity and boundary

**A1.1** The task identifier is `C311-REF-FND`.

**A1.2** The task title is `City311 server foundation`.

**A1.3** The construction method is intentional architectural reconstruction (approach A).

**A1.4** The episode is the sole product-greenfield starting node in the sequence.

**A1.5** The complete candidate input consists of `B/`, `R/`, `runtime/`, and `annexes/` in the parent directory.

**A1.6** The node's scope is FND-01..05 as assigned by `compressed-chains/01_FND-CUMULATIVE/requirements-detail-table.md`. It consolidates the former `C311-REF-FND-01`, `C311-REF-FND-02`, and `C311-REF-FND-03` episodes and adds the FND-04 and FND-05 scope. The B and R architecture is unchanged: descriptive `B/current-system.md`, normative `B/effective-requirements.md`, and atomic `R/work-order.md`.

**A1.7** The authoring specification stack in `compressed-chains/project-contract/` governs. The implementer specification draft is a cross-checked source; its mapping is `compressed-chains/project-contract/implementer-specification-crosscheck.md`.

**A1.8** The long-term authoring specification, this record, the reference answer, evaluation material, manifests, and future episode material are excluded from candidate input.

**A1.9** The FND answer becomes the canonical B product tree for the first episode that follows it.

## A2. Frozen starting state

**A2.1** The product root supplied for implementation is `B/customer-system/`.

**A2.2** Its only entries are regular files `.gitignore` and `README.md`, byte-and-mode identical to the former FND-01 S0 tree.

**A2.3** Symlinks, executable product files, source files, build definitions, generated assets, and hidden product state are absent.

**A2.4** The starting state is expected to fail every build and runtime observation because it precedes the first product implementation.

**A2.5** Runtime values and the annex are candidate input outside the product root and are excluded from the S0-to-S1 product delta.

**A2.6** `S0-manifest.tsv` records S0 by path, file type, mode, and content hash.

## A3. Intended answer state

**A3.1** S1 is the first independently buildable and runnable product state and satisfies the whole work order in one delivery.

**A3.2** S1 contains source for one server executable, a root image build, a root composed deployment, release identity, startup configuration, health with database readiness, typed API errors, request correlation, structured logs, protected metrics, graceful shutdown, repeatable migrations, help provisioning, localised public help and vocabulary, a browser-session language preference, delivery notes, and unit tests.

**A3.3** S1 contains no user, role, session, constituent, service request, audit event, workflow, branding, content object, custom field, external integration, or browser implementation.

**A3.4** The canonical reference answer is `CChengjie/C311-10task-projects`, branch `chore/specification-first-staged-artifacts`, commit `cb3a62b` or later, path `foundation-implementation-stage/reference-answer/customer-system/`. That path does not exist on that repository's default branch, and the reference answer is not part of this pull request.

**A3.5** `S1-manifest.tsv` and `S0-to-S1-delta.tsv` record the canonical answer and the product delta.

**A3.6** Because the former deliveries are assessed as one node, no intermediate accepted state is frozen. The former FND-01, FND-02, and FND-03 answer trees remain author material only.

## A4. Merge construction

**A4.1** The former FND-01 B is retained as this node's B. Its effective baseline was empty, so `R/work-order.md` carries every binding provision.

**A4.2** The work order has no baseline-changes section. Supersessions that existed only to reconcile consecutive former episodes are resolved in place.

**A4.3** Resolved supersession one: former FND-01 provision 1.6 (start without a database) was superseded by former FND-02 provision 1.3 and is omitted.

**A4.4** Resolved supersession two: former FND-02 provisions 3.9 and 3.10 (malformed `DATABASE_URL` prevents health) were superseded by former FND-03 Section 2 and are omitted. Work-order provisions 4.3–4.5 terminate startup on invalid configuration; 4.6 keeps an unreachable valid database as a dependency outage. Termination before the listener opens is an instantiation of R 4.2.1 and 7.2.1 and of draft 13.2.2(b).

**A4.5** Removed duplication: former FND-02 provision 4.3 is subsumed by work-order provision 7.6. The health-specific exclusion remains as 10.2.

**A4.6** Added composition provisions 3.10–3.12 state the Compose wiring that the three-stage sequence inherited implicitly: logging and metrics values, PostgreSQL credentials, and publication at `APP_BASE_URL`.

**A4.7** Sections 1–10 follow implementation order. Sections 11–13 were appended for the FND-04, FND-05, and delivery-evidence scope so that earlier provision numbers stay stable.

**A4.8** The runtime supplies one `compose.env`; the product delivers the root `docker-compose.yml`. The runtime selects port 18080 and `BUILD_VERSION` `C311-REF-FND`.

**A4.9** The City's translation catalogue is supplied as `annexes/translation-catalogue.json`. Its English text equals D 2.1.2 and D 11.2.2. It deliberately omits three translations (`staff.report.create` VI, `admin.branding.publish` ES, `REOPENED` VI) so English fallback is observable.

**A4.10** Work-order provisions 1.7 and 1.8 were added after agent run 4 on 2026-09-17. The agent tried to copy the annex into its image, found it outside the build context, widened the context to the workspace root, and moved its `Dockerfile` out of the delivered tree. Provision 1.2 implied that the tree must build on its own, but no provision said that annex content had to be brought into the tree. R 1.1.4–1.1.5 were added to the authoring stack at the same time.

**A4.11** An independent review on 2026-09-18, conducted by a reader with no prior context and asked to judge whether a deterministic evaluator could be built from the episode alone, found one contradiction, three ambiguities and an undetermined execution frame. The following were fixed; provisions whose wording is explanatory rather than machine-checkable were deliberately left as they are, because a work order stands in for a customer specification and may carry prose that an evaluator must work around.

**(a)** Provision 3.1 required a bare `docker compose up --build -d` while 4.3 required a non-zero exit when the active inputs are absent. A launch with no runtime values satisfied one and violated the other. 3.1 now cites the runtime values of 14.1.

**(b)** The `HTTP_METRICS` row of 4.1 read "The Boolean value `true` for this delivery", leaving it open whether `false` was a malformed input or a legal value that suppressed the metrics route. The row now states that any other value is malformed.

**(c)** Provision 1.7 forbids the build reading files outside the delivered tree while 1.3 permits declared build dependencies. Provision 1.9 now draws that boundary.

**(d)** Provision 4.4 required "one JSON object" without saying whether other output could accompany it. Provision 4.7 now permits it.

**(e)** `APP_PORT` was supplied by the runtime but named in no provision, so a delivery ignoring it could not be judged. Provision 3.13 now states its role.

**(f)** Section 14 fixes the execution frame: the runtime values supplied at launch, the working directory of the launch and of the declared `launch_command`, the streams carrying the operational events of 4.4 and 7.4, the procedure that makes PostgreSQL unavailable, and the intervals within which outage and recovery behavior must appear. R 8.2.4 permits a work order to fix that frame.

## A5. Provision provenance

The work order is the candidate-visible authority. This table records where each provision came from and which authoring provisions and draft clauses it instantiates.

| Work-order provision | Former source | Authoring basis | Draft clauses |
| --- | --- | --- | --- |
| 1.1–1.5 | FND-01 1.1–1.5 | R 1.1.1–1.1.3; S 2.3.1 | 13.1.1, 13.5.2 |
| 1.6 | FND-01 1.7 | R 2.2.3, 4.1.3 [HTTP_ADDR] | — |
| 1.7–1.9 | none | R 1.1.4–1.1.5 | — |
| 3.13 | none | R 2.2.1–2.2.2 | 13.1.2(a) |
| 4.7 | none | R 4.2.2 | — |
| 14.1–14.6 | none | R 8.2.1–8.2.4 | 14.2.1, 14.2.3 |
| 2.1–2.6 | FND-01 2.1–2.6 | R 1.2.1–1.2.5 | — |
| 3.1–3.9 | FND-02 2.1–2.9 | R 2.1.1–2.1.4, 5.1.1 | 6.1.1, 6.1.2, 13.1.1, 13.3.1 |
| 3.10–3.12 | none | R 2.2.1, 4.1.1, 4.1.3 | 13.1.2(a), 13.2.1, 13.2.3 |
| 4.1–4.6 | FND-03 2.1–2.6 | R 4.1.1–4.2.2, 7.2.1 | 13.2.1–13.2.3, 6.5.4 |
| 5.1–5.12 | FND-01 3.1–3.4; FND-02 3.1–3.8 | R 3.1.1–3.3.4 | 13.1.2(b), 13.1.3 |
| 6.1–6.4 | FND-03 3.1–3.4 | H 2.1.1, 2.4.3; R 7.1.3, 7.2.2 | 11.6.6 |
| 7.1–7.6 | FND-03 4.1–4.6 | R 7.1.1–7.1.3 | — |
| 8.1–8.9 | FND-03 5.1–5.9 | R 7.2.3–7.2.6 | — |
| 9.1–9.3 | FND-03 6.1–6.3 | R 7.3.1–7.3.2 | — |
| 10.1–10.3 | FND-02 4.1, 4.2, 4.4 | R 5.1.5, 3.3.3, 6.3.2 | 3.4.2, 13.3.2 |
| 11.1–11.9 | none | R 5.1.1, 5.1.6, 5.2.1–5.2.5, 5.3.1–5.3.4, 3.4.1 | 3.2.2, 3.2.3, 3.3.1, 6.1.2(a), 13.1.3(b), 13.1.4, 13.3.3, 13.4.2 |
| 12.1–12.3 | none | S 12.1.1–12.1.2, 12.1.6–12.1.7; D 1.3.1–1.3.2 | 6.7.1, 6.7.3 |
| 12.4–12.7 | none | D 11.2.1–11.2.2, 13.1.7; H 7.1.1, 7.3.1–7.3.8; S 9.2.7 | 7.13.2, 15.4.1, 10.7.1 |
| 12.8–12.13 | none | D 2.1.1–2.1.5; H 7.1.1, 7.3.9–7.3.12 | 5.3.1, 12.3.3, 15.1.1 |
| 12.14–12.18 | none | H 7.3.1–7.3.7; S 12.1.7 | 6.7.1(b), 6.7.3(b) |
| 12.19–12.23 | none | H 6.1.1, 7.4.1–7.4.5; S 12.1.3–12.1.4 | 6.7.2(a)–(b) |
| 13.1–13.9 | none | R 8.1.1–8.1.5; S 1.3.2 | 1.1.5, 14.3.1, 14.3.2 |
| — | FND-01 1.6 | Omitted under A4.3 | — |
| — | FND-02 3.9–3.10 | Omitted under A4.4 | — |
| — | FND-02 4.3 | Omitted under A4.5 | — |

## A6. FND-01..05 scope disposition

Each row is a clause the chain repository assigns to FND. A clause is instantiated where its dependent product surface exists at this node, and otherwise deferred with its authoring provision still in force for the delivery that introduces that surface.

| Chain node | Draft clause | Disposition | Work-order provisions or deferral |
| --- | --- | --- | --- |
| FND-01 | 13.1.1 | Instantiated | 3.1–3.4 |
| FND-01 | 13.5.2 | Instantiated | 1.3, 3.1–3.4, 10.3 |
| FND-01 | 14.3.2 | Instantiated | 13.1–13.9 |
| FND-01 | 1.1–1.2, 3.1–3.4 (range) | Instantiated where applicable | 1.1–1.5 and 13.3; 3.x regression clauses as rows below |
| FND-02 | 6.1.1 | Instantiated | 3.1–3.9 |
| FND-02 | 6.1.2(a)–(b) | Instantiated | 11.1; 3.4, 10.3 |
| FND-02 | 13.1.2 | Instantiated | 3.12, 5.1 |
| FND-02 | 13.1.3 | Instantiated | 5.2–5.5, 5.8, 11.8 |
| FND-02 | 13.1.4 | Instantiated | 11.3 |
| FND-02 | 13.2.1–13.2.3 | Partly instantiated | 4.1–4.5 for inputs active at FND; later inputs follow R 4.1.3 activation points and 5.6 |
| FND-02 | 13.3.1 | Partly instantiated | 3.5 for PostgreSQL; attachment volume deferred to the first attachment delivery |
| FND-02 | 13.3.2 | Partly instantiated | 10.1, 11.7; accounts, requests, drafts, workflows, and audit deferred to their deliveries |
| FND-02 | 13.5.1–13.5.2 | Instantiated | 3.4 selects the permitted subset |
| FND-02 | 3.4.2 | Instantiated | 10.1, 11.7 |
| FND-02 | 14.2.1 | Observation only | Evaluation relaunch, restart, and clean start |
| FND-03 | 6.5.4 | Instantiated | 2.6, 4.5, 6.4, 7.6, 8.9, 10.2 |
| FND-03 | 14.2.3–14.2.4 | Observation only | — |
| FND-03 | 3.3.5 | Deferred | No API client or authenticated endpoint exists at FND |
| FND-04 | 3.1.3 | Deferred | Seeded organisations, users, roles, constituents, requests, workflows, and audit arrive with SYS and later chains; S 3.3.2 applies then |
| FND-04 | 3.2.2 | Instantiated | 11.1–11.2 |
| FND-04 | 3.2.3 | Instantiated | 11.4 |
| FND-04 | 3.3.1 | Instantiated | 11.5 |
| FND-04 | 3.3.4 | Deferred | Attachments, history, ownership, and memberships do not exist at FND; R 5.2.3 applies then |
| FND-04 | 9.7.2 | Deferred | No audited business event or audit read surface exists at FND; D 9.1.1 applies then |
| FND-04 | 10.7.1 | Instantiated for help | 12.5(f)–(g) expose `version` and `updated_at` on the first versioned resource |
| FND-04 | 10.7.2 | Deferred | No public mutation of a versioned resource exists at FND; H 3.2.3–3.2.5 applies with administrative help and later resources |
| FND-05 | 5.3.1 | Instantiated as source of truth | 12.10–12.13 publish the shared vocabulary |
| FND-05 | 6.7.1 | Instantiated | 12.2–12.3 |
| FND-05 | 6.7.2 | Partly instantiated | 12.19–12.21 cover pre-sign-in availability and browser-session persistence; account persistence is deferred to accounts |
| FND-05 | 6.7.3 | Instantiated | 12.1, 12.6, 12.13, 12.18 |
| FND-05 | 7.13.2 | Partly instantiated | 12.4–12.7 cover stable keys, localisation, and versioned published help; administrator management and version history are deferred to administration |
| FND-05 | 15.1.1 | Instantiated | 12.10 |
| FND-05 | 15.4.1 | Instantiated | 12.4, 12.6, 11.6 |
| FND-05 | 7.1.2 | Deferred | Font catalogue belongs to branding |

## A7. Reference correspondence

**A7.1** The current reference target is `CChengjie/corteza_fde`, branch `2024.9.x`, commit `542d7488a8caa2639da601293e9278df312a9f17`.

**A7.2** The target remains provisional until an immutable benchmark tag or archive digest is recorded.

**A7.3** The reference-answer relationship is a many-to-many staged projection.

**A7.4** Relevant final-tree anchors are the root build files, root composed deployment, server module, executable entry, application bootstrap, configuration, logging, metrics, health, store and migration, locale resources, and version packages.

**A7.5** Reference paths, hashes, package boundaries, and line-level similarity are construction evidence and form no candidate obligation.

## A8. Decisions

**A8.1** Release identity is exposed through the image entry point with `version`; `/api/v1/system/info` is excluded.

**A8.2** `/healthz` carries `status` and `database`; a separate `/readyz` is excluded.

**A8.3** `postgresql` and `application` are published Compose service keys.

**A8.4** Container-and-volume persistence is observed directly in PostgreSQL; product-record persistence is observed through the help surface.

**A8.5** Invalid active configuration terminates startup; a valid but unreachable database remains a dependency outage.

**A8.6** The draft endpoints `/api/v1/runtime/config/check`, `/api/v1/runtime/error`, `/api/v1/runtime/sentinel`, `/api/v1/store/migrations`, `/api/v1/store/transaction`, `/api/v1/store/transaction/fail`, `/api/v1/build/codegen`, `/api/v1/locale/message`, and `/assets/app.js` are excluded. Each exists only to demonstrate a test and has no durable product role; the chain repository also marks transaction-demonstration routes, generated-file determinism, and asset markers as having no direct source clause.

**A8.7** FND-04 and FND-05 are observed through durable City311 surfaces from the HTTP API contract: published help, public vocabularies, and the language preference. Published help is the first persisted, versioned product record, so migrations, exactly-once provisioning, identifier stability, and re-migration are observable without a test-only route.

**A8.8** `GET /api/v1/public/vocabularies` was added to the HTTP API contract for this node. The portal needs localised status labels and the controlled vocabulary from the published server contract (S 5.7.3), and the endpoint makes draft 15.1.1 and 12.3.3 observable.

**A8.9** Language selection uses an optional `language` query parameter and the `city311_language` browser-session cookie. An unsupported query value is ignored; an unsupported preference write is a validation error.

**A8.10** Help is addressed by the help keys of D 11.2.1, and the response carries the draft's dotted context key as `context_key`. The divergence from draft 7.13.2 is recorded in the cross-check.

**A8.11** Delivery notes are required at `DELIVERY-NOTES.md` and carry one declared `yaml` block. The block exists so the acceptance process reads a published, machine-readable declaration instead of matching prose, and so a declaration that disagrees with the delivered system is detectable. R 8.1.4 permits a work order to fix that format; R 8.1.5 requires the declaration to agree with observable behavior, so the work order's requirement instantiates a permission rather than raising R 8.1.1's SHOULD. `test_command` is declared but not executed by the acceptance process, because a language toolchain is not guaranteed in the evaluation environment; `launch_command` and `health_endpoint` are executed and probed.

**A8.12** Generated-asset determinism (R 1.3.1–1.3.2) is deferred to the first delivery with a generated browser asset or contract; no generated artifact exists at FND.

**A8.13** Later capabilities are excluded from the canonical reference delta. An alternative answer is not rejected solely because it contains compatible additional implementation.

**A8.14** The candidate receives no contract-rationale table, evaluator identifier, reference-source map, or hidden-test description.

**A8.15** The work order closes with one general statement of implementation freedom rather than an enumeration. Each former episode listed about six open choices for its own delta; merging three episodes produced a sixteen-item list that stated nothing the work order does not already imply, and a closed list invites the inference that an unlisted choice is constrained. S 14.2.2 carries the general rule.

## A9. Freeze checks

Before publication, authors must record content hashes and modes for the candidate input, S0, canonical S1, and the S0-to-S1 delta; run a negative S0 build; run every scored observation on every scored architecture; confirm that no work-order provision depends on a former episode's text; and verify that the published package contains only `B/`, `R/`, `runtime/`, and `annexes/`.

## A10. Validation evidence

**A10.1** Reference-answer unit tests pass with `go test ./...`.

**A10.2** An experiment-local black-box harness scored the reference answer placed in the candidate package at 86 of 86 assessed observations on 2026-09-18, after Section 14 fixed the execution frame and the `HTTP_METRICS` reading was settled. It deliberately does not assess work-order provisions 5.6, 9.1–9.2, and 10.3. Section 13 is read from the declared block: the declared `launch_command` is executed for the clean-database launch, the declared `health_endpoint` is probed, `configuration_inputs` is compared for equality with provision 4.1, `migrations` is checked against its permitted values, and every provision cited in `provision_evidence` is resolved against this work order. `test_command` is declared but not executed, because a language toolchain is not guaranteed in the evaluation environment.

**A10.3** The harness and its results are experiment material and are not committed. Evaluation machinery for this node belongs to the evaluation owner.

**A10.4** Agent runs 3 and 4 (gemini-2.5-flash, mini-swe-agent 2.4.6) are diagnostic only. In run 3 the harness truncated command output at 10,000 characters, which hid work-order sections 5–12 from the agent. In runs 3 and 4 the harness's action parser cut heredocs that contained Markdown code fences, which truncated the delivery notes. Both harness defects have since been corrected. Run 4 exposed the annex gap recorded in A4.10.

**A10.5** A negative control on 2026-09-18 took the same reference answer and altered only its declared block: a wrong `health_endpoint`, an invalid `migrations` value, an omitted configuration input, and a provision number absent from this work order. Exactly the four corresponding observations failed and no other observation changed, so the section 13 checks discriminate on the declaration rather than on prose.

## A11. Open items

**A11.1** The former `C311-REF-FND-01`, `C311-REF-FND-02`, and `C311-REF-FND-03` episodes are retained unchanged pending an explicit decision to retire them.

**A11.2** Single-episode difficulty is materially higher than any former stage. Difficulty calibration belongs to the evaluation owner.

**A11.3** The FND chain in the chain repository still carries the rejected draft endpoints in its reference answer; the two FND definitions need reconciling with that repository's owners.
