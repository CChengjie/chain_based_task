# AUT benchmark-author task record

Audience: benchmark authors only
Candidate distribution: excluded

## A1. Episode status

**A1.1** The task identifier is `C311-REF-AUT` and its title is `City311 automation`.

**A1.2** This is one provisional, self-contained specification-first episode.

**A1.3** The complete candidate input is `B/`, `R/`, `runtime/`, and `annexes/`. `authoring/` is excluded.

**A1.4** This commit does not contain or approve a reference answer. A separate annotator owns construction and matching of the answer to the frozen candidate contract.

## A2. Provisional task separation

**A2.1** The semantic AUT-01..04 allocation governs this reconstruction. AUT delivers generic automation over the accepted CMP record and event surface: event triggers, workflow definitions, activation, constrained expressions, actions, schedules, execution history, and their administration API.

**A2.2** C311 later supplies the service-request and reminder domain and instantiates the sourced workflows for request creation, status change, and due-reminder effects. Those outcomes are downstream integration obligations; they are not silently omitted from the benchmark. AUT supplies the generic event, schedule, retry, mail-action, and execution machinery on which they depend.

**A2.3** WEB owns browser presentation of workflow definitions and executions. AUT owns the server operations those views consume.

**A2.4** Password, reset, login-identifier, and session behavior is not introduced by AUT. Staff service-request and constituent operations are not introduced by AUT.

**A2.5** A constrained expression language satisfies the AUT reference to scripts. A general host-language script runtime is not required.

**A2.6** The durable AUT selectors are provisionally `SYS-5.4.*`, `PLATFORM-5.*`, `HTTP-9.1.1[workflows]`, and `HTTP-9.2.*`. The machine-readable relation and slice files are corrected in this task commit to encode that interpretation.

**A2.7** The OAuth connection in this episode is configured by the deployment administrator through the supplied runtime inputs. In-product integration-configuration lifecycle operations remain with their separately allocated administration delivery; AUT nevertheless fixes replacement and revocation behavior needed by the HTTP action.

## A3. Starting state

**A3.1** `B/customer-system/` is materialised from the provisional CMP reference answer at commit `c5c757b` and is supplied directly to the candidate.

**A3.2** No executable predecessor behavior is changed. The product README is candidate-facing, and source comments that referred to unavailable feasibility reports or decision logs are normalised without changing code.

**A3.3** `B/current-system.md` records the exact inherited event ordering and redelivery operation, the actual mail-role boundary, and the configured integration-client register.

## A4. Workflow and activation decisions

**A4.1** A workflow has a mutable `version` and, while active, an `active_version`. Editing an active workflow does not change the selected definition. Activation, including repeated activation, selects the version named by the accepted `If-Match` value and then advances `version`; deactivation also advances `version`. This keeps activation state under genuine optimistic concurrency.

**A4.2** The current trigger `enabled` value is an immediate operational gate. Other trigger members, conditions, actions, run-as identity, and schedule come from `active_version`.

**A4.3** `trigger_id` is stable for the life of its workflow, including whole-trigger replacement.

**A4.4** An unresolved trigger can be disabled or its workflow deactivated. A namespace rename that strands a slug-based trigger makes it unresolved until updated.

**A4.5** Record events acquire their automation value snapshot in the source transaction. Delete events carry the values immediately before deletion.

**A4.6** Definition writes validate the current-definition graph. Activation, and enabling the current gate of an active workflow, separately validate the graph of selected live versions. This closes the case where an older `active_version` could otherwise form a cycle with a newer workflow.

**A4.7** For a record trigger, the configured `run_as` identity must currently be able to read the triggering record before automation may evaluate its snapshot. Action-specific permission is checked again when each action is attempted. The triggering actor contributes context and values but lends no authority. Workflow-designer execution reads retain the accepted record-scope boundary.

**A4.8** Schedule events carry only their event type and due instant. Resource, change-kind, actor, and record fields belong only to record events.

## A5. Expression and action decisions

**A5.1** Expressions are JSON strings in the supplied bounded language. Numeric behavior is finite IEEE 754 binary64 with a fixed shortest-decimal conversion; instant conversion is canonical RFC 3339 UTC; and case conversion is ASCII-only so results do not depend on a runtime Unicode version.

**A5.2** Null is handled by `IS_SET`, `IS_NOT_SET`, `concat`, and `coalesce` as stated. It fails every other operator or function with `NULL_VALUE`.

**A5.3** Action target types and required `CREATE_RECORD` fields are checked when the workflow is validated. Runtime null and value constraints remain enforced by the accepted Compose operation.

**A5.4** `SEND_MAIL` uses a plain-text body and succeeds when the existing durable mail operation accepts a `PENDING` delivery. SMTP delivery remains the mail path's responsibility.

**A5.5** `HTTP_CALL` succeeds on 2xx, has one token-refresh request outside the ordinary retry budget after `INVALID_TOKEN`, and reuses one request identifier and idempotency key across target requests. Its target path is origin-local, and its wire body is the fixed `action`, `request_id`, and `payload` envelope. `attempts` and `token_acquisition` have fixed public meanings.

**A5.6** `add_seconds` accepts only bounded whole seconds so that two implementations cannot differ in fractional-instant rounding.

## A6. Scheduling and time decisions

**A6.1** A repeating schedule first fires one interval after its anchor. Missed repeats coalesce into one firing carrying the earliest missed due instant, while the next occurrence remains aligned to the anchor.

**A6.2** A past one-shot schedule fires on the next tick. Reactivation resets an implicit anchor but retains an explicit `starts_at`.

**A6.3** A durable claim prevents overlapping scheduler evaluations from duplicating an occurrence.

**A6.4** `BENCHMARK_NOW` governs server-generated product business instants and advances with real time. External security validity uses the host wall clock. Empty is absent, and a supplied value earlier than persisted clock-generated product time is refused at startup. User-supplied future business dates do not trigger that refusal.

## A7. Interface decisions

**A7.1** The work order supplies the closed validation-code vocabulary used by AUT and fixes pointers for cycles and whole-result partial-update validation.

**A7.2** Workflow lists use the inherited filter grammar together with explicit page-size, page-token, sort, count, and error behavior.

**A7.3** Test-event bodies have one exact shape, validate field values, and require a change kind matching the trigger.

**A7.4** The carried Compose annex restates its concurrency behavior locally instead of citing provision numbers from the earlier CMP work order.

**A7.5** The carried integration annex is reconciled with the actual CMP predecessor: the clean product register contains `city311-crm`, and the separate records-office identity-provider client is not accepted until registered in the product.

## A8. Runtime decisions

**A8.1** Every named workflow-target outcome is selected by a request path available to the `HTTP_CALL` action. The accepted path requires the bearer, idempotency header, and fixed envelope, and returns the stable request identifier as its execution identifier. No candidate or assessor needs an undisclosed header, token substitution, or fixture-administration call.

**A8.2** The workflow-target image's inapplicable built-in health check is disabled because the supplied service listens on port 18090 rather than the image default.

**A8.3** The target request journal remains a City-supplied observation surface and is not a product API.

**A8.4** The supplied identity realm issues 60-second bearer tokens, matching the workflow-target contract rather than the inherited realm's earlier general token lifetime.

## A9. Evaluation and answer boundaries

**A9.1** No evaluator program, score, hidden check, or evaluator run record is changed by this episode.

**A9.2** The earlier feasibility implementation is evidence about ambiguity and implementability. It is not incorporated as candidate input and is not designated as the reference answer here.

**A9.3** The reference-answer annotator should receive the frozen package manifest and the resolved outcomes in Sections A4 to A8.
