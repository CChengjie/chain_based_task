# Work order AUT: City311 automation

Status: current delivery

Work order version: 2026.5

The City has accepted the server foundation, the people and administration layer, the data services beneath them, and the composition layer its staff shape records with.

What the City does not have is any way to say "when this happens, do that". Today every consequence of a change is something a person remembers to do. This delivery establishes the automation layer: the events City311 already publishes become triggers, a workflow designer builds and tests a workflow before it touches live work, and the City can see afterwards exactly what ran, under whose authority, and what happened.

The City runs an OAuth-protected service that some workflows will call. It is supplied with this delivery.

This work order, the accompanying B documents, the runtime documents, and the annexes form the complete specification for this delivery.

## 1. Delivery basis

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The behavior of the supplied system described in `B/current-system.md` MUST remain available except where this work order states otherwise.

**1.3** Where this work order states a rule that differs from the supplied system's present behavior, this work order governs.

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

**2.14** In this work order, a stored secret means a password, a password hash, a session-signing secret, a mail credential, an identity client secret, an identity assertion, a reset token, a verification token, an account-link token, an attachment token, a sink signing secret, an integration-client secret, or a workflow client secret.

**2.15** The exclusions in provisions 2.7, 2.8, and 2.10 MUST also cover the personal details, message bodies, file contents, and record values held by the system.

**2.16** The server MUST decide authority on the server when the corresponding operation is attempted.

**2.17** A protected operation attempted without a valid session or token MUST return HTTP 401 with `error` value `UNAUTHENTICATED`.

**2.18** A protected operation attempted by an authenticated caller without the required authority MUST return HTTP 403 with `error` value `FORBIDDEN`.

**2.19** A denied operation MUST change no stored record.

**2.20** A list MUST omit a record outside the caller's effective scope.

**2.21** A malformed filter MUST remain distinguishable from a well-formed filter that matches no record.

**2.22** A domain event MUST be published only after its source transaction commits.

**2.23** A failed transactional change MUST leave the prior committed records usable and leave no partially applied record.

**2.24** A record-level permission rule MUST continue to govern list membership, direct reads, writes, deletions, attachments, and exports alike.

**2.25** A revision MUST NOT be altered or deleted through any product API.

**2.26** Annex content the supplied system uses MUST remain included in the delivered tree.

**2.27** Every annex supplied with this delivery remains the source of the content it defines, including an annex carried forward from an earlier delivery.

## 3. Startup configuration

**3.1** The application MUST read the active inputs the supplied system already reads, and in addition the following. Each row is independently addressable by input name.

| Input | Required form |
| --- | --- |
| `WORKFLOW_OAUTH_TOKEN_URL` | An absolute `http` or `https` URL serving the City's token endpoint. |
| `WORKFLOW_API_BASE_URL` | An absolute `http` or `https` origin identifying the City's workflow target service. |
| `WORKFLOW_CLIENT_ID` | A non-empty client identifier. |
| `WORKFLOW_CLIENT_SECRET` | A non-empty client secret. |
| `SCHEDULER_TICK_SECONDS` | An integer between 1 and 60. |
| `BENCHMARK_NOW` | Absent, or an RFC 3339 instant with an explicit offset. |

**3.2** The application MUST complete syntactic validation of every active input before opening its HTTP listener.

**3.3** A missing or malformed active input MUST cause the application process to exit with a non-zero status.

**3.4** Failure to reach the City's workflow target service MUST NOT prevent the application from becoming healthy.

**3.5** Failure to reach the City's workflow target service MUST NOT terminate the running process.

**3.6** The application MUST reach the City's workflow target service only at the supplied `WORKFLOW_API_BASE_URL` value.

## 4. Event types and triggers

**4.1** The application MUST make the domain events it already publishes available as automation triggers.

**4.2** The trigger event types MUST be `record.created`, `record.updated`, `record.deleted`, and `schedule.due`.

**4.3** A record trigger MUST name the namespace and module it listens to.

**4.4** A trigger:

**(a)** MUST belong to the workflow it starts; and

**(b)** MUST carry a stable opaque identifier, its event type, its scope, and its enabled state.

**4.5** A trigger MUST fire only after its source transaction commits.

**4.6** For an enabled record trigger of an active workflow:

**(a)** the trigger MUST fire once for each logical event for which the `run_as` identity selected by `active_version` has read authority on the triggering record at the trigger check;

**(b)** for a deletion, that check MUST apply the module's permission rule to the pre-deletion snapshot;

**(c)** where authority is absent, the trigger MUST create no execution; and

**(d)** where authority is absent, the trigger MUST expose no event or record value through automation.

**4.7** For each logical event and trigger pair:

**(a)** the application MUST durably remember the outcome of the first check, including an authority denial under provision 4.6; and

**(b)** reading the event again, after a restart or from an earlier position in the event log, MUST NOT fire its trigger or reconsider that outcome.

**4.8** A disabled trigger MUST NOT fire.

**4.9** Where a trigger names a module that no longer exists:

**(a)** the trigger MUST NOT fire; and

**(b)** the workflow's representation MUST carry `trigger_status` with value `UNRESOLVABLE`.

**4.10** A trigger event has the following atomic content rules:

**(a)** a record trigger MUST pass to its workflow the event's resource type, resource identifier, change kind, actor, instant, and a record-value snapshot;

**(b)** for `record.created` and `record.updated`, the snapshot MUST contain the values after the change;

**(c)** for `record.deleted`, the snapshot MUST contain the values immediately before deletion; and

**(d)** a `schedule.due` trigger MUST pass only its event type and due instant, with no resource type, resource identifier, change kind, actor, or record-value snapshot.

**4.11** A trigger representation MUST follow this field table. Each row is independently addressable by field key.

| Field key | Contract |
| --- | --- |
| `trigger_id` | Immutable internal identifier, assigned by the server. |
| `event_type` | Required; one value of provision 4.2. |
| `namespace` | Required for a record trigger: the namespace `slug` it listens to. Absent for `schedule.due`. |
| `module` | Required for a record trigger: the handle of the module it listens to. Absent for `schedule.due`. |
| `enabled` | Boolean; default `true`. |
| `schedule` | Required for `schedule.due` and absent otherwise; see provision 11.15. |

**4.12** The current trigger gate:

**(a)** MUST be enabled and disabled by changing `enabled` through the workflow update in Section 14; and

**(b)** MUST take effect on the next trigger check without requiring activation again.

**4.13** For a record trigger, `record.created`, `record.updated`, and `record.deleted` MUST fire on the domain events whose change kind is `CREATED`, `UPDATED`, and `DELETED` respectively, for records of the named module.

**4.14** Replacing a workflow's trigger MUST preserve that workflow's `trigger_id`.

**4.15** For a record transaction:

**(a)** the record-value snapshot and its domain event MUST be stored as part of that transaction; and

**(b)** a failed transaction MUST store neither.

**4.16** A namespace-slug change or module deletion that leaves a stored trigger's names unresolved MUST produce the state in provision 4.9 until the trigger is updated to names that resolve.

## 5. Workflow definitions

**5.1** A workflow MUST carry a stable opaque identifier, a handle, a name, a trigger, an active state, conditions, actions, a `version`, a creation instant, an update instant, and the account that last changed it.

**5.2** A workflow handle MUST be unique.

**5.3** A workflow MUST declare an ordered list of conditions.

**5.4** A condition MUST declare a left expression, an operator, and, except for `IS_SET` and `IS_NOT_SET`, a right expression.

**5.5** The supported operators MUST be `EQ`, `NEQ`, `LT`, `LTE`, `GT`, `GTE`, `IN`, `CONTAINS`, `IS_SET`, and `IS_NOT_SET`.

**5.6** A workflow MUST run its actions only where every condition holds.

**5.7** A workflow MUST declare an ordered list of actions.

**5.8** A workflow write MUST use the optimistic concurrency the supplied system already applies.

**5.9** A workflow write MUST create an audit event recording the actor, the workflow, the changed fields, and the instant.

**5.10** A workflow MUST carry the identity under whose authority its actions run.

**5.11** That identity MUST be the configuring actor's own account or, where the configuring actor is a platform administrator, any active staff account.

**5.12** A workflow naming an identity that provision 5.11 does not permit MUST return HTTP 422 with `error` value `VALIDATION_ERROR`, an `errors` entry whose `field` value is `/run_as`, and change nothing.

**5.13** A workflow representation MUST follow this field table. Each row is independently addressable by field key.

| Field key | Contract |
| --- | --- |
| `workflow_id` | Immutable internal identifier. |
| `handle` | Required; 1 to 64 characters from lower-case letters, digits, underscore, and hyphen; unique. |
| `name` | Required; 1 to 120 Unicode characters. |
| `trigger` | Required; one trigger representation under provision 4.11. |
| `active` | Boolean, server-maintained; changed only by activation and deactivation. |
| `active_version` | The selected workflow version while active, and null while inactive. |
| `conditions` | Array of zero to twenty condition representations under provision 5.14, in evaluation order. |
| `actions` | Array of one to twenty action representations under Section 8, in execution order. |
| `run_as` | Required; the identifier of the account under provision 5.10. |
| `version` | Positive server-maintained optimistic-concurrency value. |
| `trigger_status` | `RESOLVED` or `UNRESOLVABLE`, server-maintained; while active it describes the trigger held by `active_version`, and while inactive it describes the current definition's trigger. |
| `created_by`, `updated_by` | Server-maintained account identifiers. |
| `created_at`, `updated_at` | Server-generated timestamps. |

**5.14** A condition representation MUST carry `left`, an expression, `operator`, one value of provision 5.5, and `right`: an expression; for `IN` an array of one to twenty expressions; and absent for `IS_SET` and `IS_NOT_SET`.

**5.15** The operators MUST apply to these types. Each row is independently addressable by its operator.

| Operator | Left and right | Holds where |
| --- | --- | --- |
| `EQ` | the same type | the values are equal |
| `NEQ` | the same type | the values differ |
| `LT` | both numbers or both instants | left is less than right |
| `LTE` | both numbers or both instants | left is less than or equal to right |
| `GT` | both numbers or both instants | left is greater than right |
| `GTE` | both numbers or both instants | left is greater than or equal to right |
| `IN` | each right expression of the left's type | left equals any right value |
| `CONTAINS` | both strings | left contains right as a substring, comparing case-sensitively |
| `IS_SET` | any type; no right | left is not null |
| `IS_NOT_SET` | any type; no right | left is null |

**5.16** Every expression a workflow carries MUST follow `annexes/expression-language.md`.

**5.17** A workflow write body follows these rules:

**(a)** a creation body MUST carry `handle`, `name`, `trigger`, `actions`, and `run_as`;

**(b)** a creation body MAY carry `conditions`, which defaults to an empty array;

**(c)** a server-maintained member supplied in a creation or update body MUST be ignored; and

**(d)** any other member that this work order does not admit MUST be rejected under provision 6.8 with code `INVALID_VALUE` at that member's pointer.

**5.18** A workflow update:

**(a)** MUST replace each top-level member it supplies;

**(b)** MUST retain each top-level member it omits; and

**(c)** MUST replace a supplied `trigger`, `conditions`, or `actions` member whole.

**5.19** A successful workflow write MUST increase `version` by one.

**5.20** Updating an active workflow follows these rules:

**(a)** the update MUST NOT change `active_version`;

**(b)** the updated definition MUST become the definition selected by a later activation.

The current trigger `enabled` gate remains the exception stated in provision 4.12.

**5.21** Every workflow definition write:

**(a)** MUST recheck the resulting `run_as` under provision 5.11 against the current caller, including where an update omits `run_as`; and

**(b)** on failure, MUST use the outcome and pointer in provision 5.12.

## 6. Graph validation

**6.1** A workflow MUST be validated before it is stored.

**6.2** Trigger-reference validation:

**(a)** MUST reject a record trigger naming a namespace or a module that does not exist; and

**(b)** MUST allow an update whose only effective change is `trigger.enabled` from `true` to `false` for an already stored `UNRESOLVABLE` trigger.

**6.3** Validation MUST reject a workflow with no action.

**6.4** Validation:

**(a)** MUST reject an action referring to a field the named module does not declare as an active field; and

**(b)** MUST reject an action whose expression's declared type cannot be assigned to its target field type.

**6.5** Validation MUST reject a condition whose operator is not appropriate, under provision 5.15, to the types it compares.

**6.6** Validation MUST reject a workflow that can invoke itself under provision 6.11.

**6.7** Validation MUST reject an expression that `annexes/expression-language.md` does not admit or rejects at validation.

**6.8** A rejected workflow MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `field` value is the JSON Pointer of the failing element within the request body, such as `/actions/1/value`.

**6.9** A rejected workflow MUST leave the stored workflows unchanged.

**6.10** Validation MUST complete before any part of the workflow is stored.

**6.11** Workflow A can invoke workflow B where A carries a `SET_FIELD` or `ASSIGN` action and B's trigger is `record.updated` on A's trigger module, or where A carries a `CREATE_RECORD` action naming a module and B's trigger is `record.created` on that module. A workflow can invoke itself where a chain of that relation, taken over the stored workflows whose triggers are enabled together with the workflow being validated, leads back to it.

**6.12** A `record.updated` workflow carrying a `SET_FIELD` or `ASSIGN` action therefore invokes itself and MUST be rejected.

**6.13** Every create and update, including one that only enables or disables the trigger, MUST validate the whole resulting workflow.

**6.14** Validation errors introduced by this work order MUST use the following codes. Each row is independently addressable by code.

| Code | Use |
| --- | --- |
| `REQUIRED` | A required member or required action value is absent. |
| `INVALID_FORMAT` | An expression or member cannot be parsed in its required form. |
| `INVALID_VALUE` | A value, type, reference, member, or operator is not admitted. |
| `INACTIVE_VALUE` | An action or expression names an inactive field or option. |
| `TOO_LONG` | A string or expression exceeds its character bound. |
| `TOO_MANY_ITEMS` | An array exceeds its item bound. |
| `OUT_OF_RANGE` | A numeric value lies outside its permitted range. |
| `DUPLICATE` | A handle or other value required to be unique already exists. |
| `CONFLICT` | A workflow invocation cycle or incompatible stored state prevents the write. |

**6.15** A cycle error pointer follows these rules:

**(a)** it MUST point to the first action in the submitted workflow that closes the cycle; and

**(b)** for whole-result validation of a partial update, it MAY point to the member's position in the complete workflow representation even where that member was omitted from the update body.

**6.16** For a `CREATE_RECORD` action:

**(a)** workflow validation MUST reject it where it omits an active required field that has no default;

**(b)** at execution, an evaluated null or otherwise invalid value MUST fail the action through the accepted Compose validation; and

**(c)** that execution failure MUST create no record.

**6.17** Before activation selects a version:

**(a)** the application MUST validate the invocation graph formed by that version and every other active workflow's selected `active_version`, applying each workflow's current `trigger.enabled` gate; and

**(b)** activation MUST be rejected where that live graph contains a cycle.

**6.18** An update that changes `trigger.enabled` from `false` to `true` on an active workflow:

**(a)** MUST perform the same live-graph validation using that workflow's selected `active_version`; and

**(b)** MUST be rejected where enabling it would create a cycle.

**6.19** A live cycle rejected by activation or enablement:

**(a)** MUST use HTTP 422 with `error` `VALIDATION_ERROR`, code `CONFLICT`, and a `field` pointing to the first action in the selected version of the submitted workflow that participates in the cycle; and

**(b)** where the action was not supplied in the request body, MUST express that pointer relative to the stored workflow representation.

## 7. Activation and versioning

**7.1** A newly created workflow MUST be inactive.

**7.2** An inactive workflow MUST NOT process a live event.

**7.3** The application MUST expose an activation operation and a deactivation operation for a workflow.

**7.4** Activation MUST select the workflow's current `version` for live triggers.

**7.5** An execution MUST run the version that was active when its trigger fired.

**7.6** Changing an active workflow MUST NOT change the version an execution already in progress is running.

**7.7** Deactivation MUST preserve the workflow definition.

**7.8** Deactivation MUST preserve the workflow's execution history.

**7.9** Deactivation MUST NOT cancel an execution already in progress.

**7.10** Activation and deactivation MUST each create an audit event.

**7.11** Activation and deactivation:

**(a)** MUST each be a mutation of the workflow under the optimistic concurrency of provision 5.8, carrying the expected `version` in `If-Match`; and

**(b)** MUST each return the resulting workflow representation.

**7.12** A successful activation or deactivation MUST increase `version` by one, so an `If-Match` value observed before either state change is stale afterwards.

**7.13** Activation of an inactive workflow, and activation of an already active workflow, MUST set `active_version` to the current `version` named by the accepted `If-Match` value. The activation mutation then advances `version` under provision 7.12.

**7.14** Activation of an already active workflow:

**(a)** MUST be permitted; and

**(b)** MUST reselect the current definition for future triggers.

**7.15** Deactivation MUST set `active_version` to null.

**7.16** Except for the current `trigger.enabled` gate under provision 4.12, a live trigger MUST use the trigger, conditions, actions, run-as identity, and schedule held by `active_version`.

**7.17** For the selected `run_as` account:

**(a)** activation MUST confirm that the account is active staff and remains permitted to the caller under provision 5.11; and

**(b)** deactivation MUST remain available to an authorised workflow caller even where that check would fail.

**7.18** For activation or re-enablement of a record trigger:

**(a)** activating a record trigger, selecting a changed record trigger through repeated activation, or changing its current `enabled` gate from `false` to `true` MUST begin with domain events committed after that operation succeeds; and

**(b)** a record event committed while the workflow or trigger was inactive MUST NOT be processed retrospectively.

## 8. Workflow actions

**8.1** The supported action kinds MUST be `SET_FIELD`, `CREATE_RECORD`, `SEND_MAIL`, `ASSIGN`, and `HTTP_CALL`.

**8.2** A `SET_FIELD` action:

**(a)** MUST carry `field`, the handle of an active single-valued field of the trigger's module other than a `FILE` field, and `value`, an expression; and

**(b)** MUST set that field on the triggering record.

**8.3** A `CREATE_RECORD` action MUST carry `namespace`, the target namespace slug, `module`, the target module handle, and `values`, an object whose members are field handles of that module and whose values are expressions.

**8.4** A `SEND_MAIL` action:

**(a)** MUST carry `to`, an array of one to ten expressions each yielding an email address, and `subject` and `body`, expressions yielding strings; and

**(b)** MUST use the mail path the supplied system already applies.

`body` is the message's plain-text body.

**8.5** An `ASSIGN` action:

**(a)** MUST carry `field`, the handle of a single-valued `USER` field of the trigger's module, and `value`, an expression yielding an account identifier; and

**(b)** MUST set that field on the triggering record.

**8.6** An `HTTP_CALL` action has these independently assessable requirements:

**(a)** it MUST carry `path`, an origin-local absolute path;

**(b)** it MUST carry `body`, an object whose values are expressions;

**(c)** `path` MUST begin with exactly one `/`;

**(d)** `path` MUST contain no scheme, authority, query, fragment, backslash, or `.` or `..` path segment;

**(e)** `path` MUST contain at most 1024 characters; and

**(f)** it MUST send `POST` with the envelope in provision 12.7, under Section 12.

**8.7** An action's authority follows these rules:

**(a)** the action MUST execute within the current authority of the workflow's configured identity, applied to the resource context supplied by its trigger; and

**(b)** the workflow MUST derive no authority from the triggering actor.

**8.8** An action the configured identity may not perform:

**(a)** MUST fail; and

**(b)** MUST NOT be performed under any wider authority.

**8.9** A failed action MUST be recorded in the execution history with a sanitised reason.

**8.10** A failed action MUST NOT prevent the execution record from being written.

**8.11** An action MUST NOT read or write a record outside the configured identity's effective scope.

**8.12** A `SEND_MAIL` action MUST carry an idempotency key derived from the execution and the action position.

**8.13** Every action representation MUST carry `kind`, one value of provision 8.1.

**8.14** Validation MUST reject a `SET_FIELD` or `ASSIGN` action in a workflow whose trigger is `record.deleted` or `schedule.due`.

**8.15** A `SEND_MAIL` action MUST succeed when the product's existing mail operation accepts the delivery into its durable `PENDING` state and returns its delivery identifier. SMTP acceptance is not part of the workflow action. Later delivery attempts and retries belong to the mail path alone.

**8.16** After an action fails terminally, the execution's later actions MUST NOT be attempted.

**8.17** Expression representation validation:

**(a)** MUST require each expression to be represented as a JSON string containing expression text; and

**(b)** MUST reject a JSON number, Boolean, object, array, or null in an expression position with code `INVALID_FORMAT`.

**8.18** An `HTTP_CALL` does not read or write a City311 record. Any active staff account permitted by provision 5.11 MAY be its configured identity; the target still decides authority from the supplied OAuth client credential.

**8.19** If the selected `run_as` account is inactive or no longer a staff account when an execution begins an action:

**(a)** that action MUST fail with reason `RUN_AS_UNAVAILABLE`; and

**(b)** that action MUST produce no external effect.

**8.20** Workflow authority has these stages:

**(a)** the authority check in provision 4.6 governs whether a record snapshot may be evaluated at all;

**(b)** the create, update, assignment, mail, and external-call authorities applicable to an action MUST be checked when that action is attempted; and

**(c)** a permission held only by the triggering actor MUST NOT satisfy either check.

**8.21** A `path` that does not satisfy provision 8.6 MUST be rejected when the workflow is validated with code `INVALID_FORMAT` at that action's `/path` pointer.

## 9. The expression runtime

**9.1** A workflow MUST be able to compute a value from an expression.

**9.2** An expression MUST be able to read the triggering event's fields and the triggering record's values.

**9.3** The supported expression value types MUST be string, number, boolean, instant, and null.

**9.4** Expression evaluation MUST reject host-code execution.

**9.5** Expression evaluation MUST reject outbound network access.

**9.6** Expression evaluation MUST reject filesystem access.

**9.7** Expression evaluation MUST reject reading a runtime configuration value.

**9.8** An expression MUST be evaluated within the time bound in provision 5.2 of `annexes/expression-language.md`.

**9.9** An expression exceeding that bound MUST fail its action rather than the process.

**9.10** An expression MUST be evaluated within the size bound in provision 5.3 of `annexes/expression-language.md`.

**9.11** An expression that fails:

**(a)** MUST produce a sanitised reason; and

**(b)** MUST NOT produce a stack trace in any product API or ordinary log.

**9.12** An expression MUST NOT be able to observe another execution's values.

## 10. Execution sessions and history

**10.1** Each firing of a trigger MUST create one execution record.

**10.2** An execution record MUST carry a stable opaque identifier, the workflow, the workflow version, the trigger, the triggering resource, the evaluated conditions, each attempted action with its outcome, the overall result, the start instant, the end instant, and any sanitised error.

**10.3** The execution result:

**(a)** MUST be `SUCCEEDED` where every action succeeded;

**(b)** MUST be `FAILED` where an action failed;

**(c)** MUST be `SKIPPED` where the conditions did not hold; and

**(d)** MUST be null while the execution is in progress.

**10.4** A `SKIPPED` result MUST be used where the conditions did not hold.

**10.5** An execution record MUST NOT be altered or deleted through any product API.

**10.6** An execution record MUST survive a restart of the `application` container.

**10.7** An execution record MUST exclude every stored secret named in provision 2.14.

**10.8** An execution record MUST exclude the body of any message it sent and the body of any HTTP response it received.

**10.9** An execution record MUST record the status code of an `HTTP_CALL` response.

**10.10** An execution interrupted by a restart MUST be recorded as `FAILED` with a sanitised reason.

**10.11** An execution representation MUST follow this field table. Each row is independently addressable by field key.

| Field key | Contract |
| --- | --- |
| `execution_id` | Immutable internal identifier. |
| `workflow_id` | The workflow executed. |
| `workflow_version` | The `version` executed, under provision 7.5. |
| `trigger_id` | The trigger that fired. |
| `event_type` | The trigger's event type. |
| `resource_type`, `resource_id` | The triggering event's resource; null for `schedule.due`. |
| `conditions` | Array with one entry per declared condition, in order, each carrying `position`, `holds`, and `reason`, which is null or an expression failure value from expression-language provision 5.6. |
| `actions` | Array with one entry per attempted action under provision 10.12, in order. |
| `result` | Under provision 10.3. |
| `started_at`, `ended_at` | Timestamps; `ended_at` is null while the execution is in progress. |
| `error` | A sanitised reason, or null. |

**10.12** An action entry MUST carry `position`, the zero-based index of the action in the workflow, `kind`, `outcome` of `SUCCEEDED` or `FAILED`, `attempts`, `reason`, a sanitised reason or null, `status_code`, the HTTP status of the last `HTTP_CALL` response or null, and `token_acquisition`, one of `ACQUIRED`, `REUSED`, or `FAILED` for an `HTTP_CALL` and null otherwise.

**10.13** An action omitted because an earlier action failed MUST NOT appear in `actions`.

**10.14** Where a condition's expression fails:

**(a)** the condition MUST carry `holds` false and the expression failure value in `reason`; and

**(b)** the execution result MUST be `SKIPPED`.

An expression failure in a condition is not an action failure.

**10.15** The `attempts` value:

**(a)** for a non-HTTP action, MUST be one once evaluation of that action begins;

**(b)** for an `HTTP_CALL`, MUST be the number of target `POST` requests sent; and

**(c)** for an `HTTP_CALL`, MUST exclude token requests.

**10.16** For an `HTTP_CALL`, `token_acquisition` MUST be `REUSED` where every target request used the token already cached when the action began, `ACQUIRED` where the action successfully obtained or re-obtained a token, and `FAILED` where its last required token acquisition failed before a target request could be sent.

**10.17** An execution interrupted after an action begins:

**(a)** MUST record that action with `outcome` `FAILED` and `reason` `INTERRUPTED`;

**(b)** MUST record the execution as `FAILED` with `error` `INTERRUPTED`;

**(c)** MUST record no later action; and

**(d)** MUST NOT resume a pending retry.

## 11. Scheduling, delayed work, and retries

**11.1** The application MUST support a `schedule.due` trigger that fires at a declared instant.

**11.2** A schedule MUST declare either a single instant or a repeating interval, under provision 11.15.

**11.3** A repeating interval MUST be at least 60 seconds.

**11.4** The scheduler MUST evaluate due work at least once in each period of the supplied `SCHEDULER_TICK_SECONDS` value.

**11.5** For due work:

**(a)** due work MUST fire once even where several ticks pass before it is handled;

**(b)** missed occurrences of one repeating schedule MUST be coalesced into one firing whose `event.occurred_at` is the earliest missed due instant; and

**(c)** the next due instant MUST be the first occurrence after the clock reading at which the coalesced firing is claimed.

**11.6** Due work MUST fire once even where a scheduler evaluation begins before the previous evaluation of the same work has finished.

**11.7** Work due while the application was stopped MUST fire after it starts again.

**11.8** A retryable action failure MUST be retried at most twice.

**11.9** The first attempt MUST be made at once, a first retry one second after the first failure, and a second retry five seconds after the second failure.

**11.10** A retried action MUST apply the idempotency rule of its external effect.

**11.11** A retried action:

**(a)** MUST NOT produce a second logical message, record, or external effect; and

**(b)** when it is an `HTTP_CALL`, MUST reuse the action's idempotency key on the additional HTTP request so that the target can recognise the same logical effect.

**11.12** Exhausted retries MUST record a terminal action outcome.

**11.13** A non-retryable failure MUST NOT be retried.

**11.14** An action failure MUST NOT retry the whole execution.

**11.15** A schedule representation:

**(a)** MUST carry either `at`, an RFC 3339 instant with an explicit offset, or `every_seconds`, an integer of at least 60; and

**(b)** MAY carry with `every_seconds` a `starts_at` instant from which the interval is counted, defaulting to the instant the workflow was activated.

**11.16** Action failure classification:

**(a)** MUST classify as retryable only an `HTTP_CALL` outcome that provision 12.11 names, or a failure to connect to the workflow target service or the token endpoint; and

**(b)** MUST classify every other action failure as non-retryable.

**11.17** For `every_seconds`, occurrences MUST be `starts_at + n × every_seconds` for positive integers `n`; where `starts_at` is absent, the activation instant is the anchor. The first occurrence is therefore one interval after the anchor.

**11.18** A one-shot `at` value already in the past when its workflow is activated MUST fire once on the next scheduler evaluation.

**11.19** For a scheduled workflow:

**(a)** deactivation MUST prevent a due schedule from being claimed;

**(b)** reactivation MUST retain an explicit `starts_at`; and

**(c)** where `starts_at` is absent, reactivation MUST use the new activation instant as a new anchor.

**11.20** A durable claim MUST ensure that overlapping scheduler evaluations cannot create two executions for the same due occurrence.

## 12. Authenticated HTTP actions

**12.1** An `HTTP_CALL` action MUST use the OAuth 2.0 client-credentials connection given by the `WORKFLOW_` inputs in provision 3.1.

**12.2** The application MUST obtain its token from the supplied `WORKFLOW_OAUTH_TOKEN_URL` value.

**12.3** The token request MUST use `client_credentials` with the scope `workflow.execute`.

**12.4** The application MUST obtain a new token after the current one expires.

**12.5** The application MUST NOT send a token to any origin other than the supplied `WORKFLOW_API_BASE_URL` value.

**12.6** An `HTTP_CALL` action MUST carry an `Idempotency-Key` header.

**12.7** An `HTTP_CALL` request body MUST contain exactly `action`, the workflow handle; `request_id`, the same value sent as `Idempotency-Key`; and `payload`, the object produced by evaluating the action's declared `body`. No other workflow, event, configuration, or credential value may be inserted implicitly.

**12.8** A response of HTTP 403 with `INSUFFICIENT_SCOPE` MUST be recorded as a non-retryable failure.

**12.9** A response of HTTP 401 with `INVALID_CLIENT` MUST be recorded as a non-retryable failure.

**12.10** A response of HTTP 401 with `INVALID_TOKEN` MUST cause one token acquisition and one further attempt.

**12.11** A response of HTTP 503 with `TEMPORARILY_UNAVAILABLE` MUST be treated as retryable.

**12.12** The execution record MUST record the token-acquisition outcome.

**12.13** Rotating or revoking the workflow client credentials MUST affect the next token acquisition.

**12.14** The workflow client secret MUST NOT appear in a workflow representation, an execution representation, or a test result.

**12.15** An `HTTP_CALL` `Idempotency-Key`:

**(a)** MUST be derived from the execution and the action position; and

**(b)** MUST be identical on every retry of that action.

**12.16** For a target response:

**(a)** a status from 200 through 299 MUST succeed; and

**(b)** a response not classified by provisions 12.8 to 12.11 and outside that range MUST be a non-retryable failure.

**12.17** The one further request after `INVALID_TOKEN`:

**(a)** MUST follow one successful token acquisition;

**(b)** MUST NOT consume either retry permitted by provision 11.8; and

**(c)** MUST leave the full retry budget available for later retryable outcomes.

**12.18** DNS failure, refused connection, TLS connection failure, and timeout before an HTTP response is received MUST be connection failures for provision 11.16.

**12.19** Credential rotation or revocation:

**(a)** MAY leave an unexpired token already cached by the application valid; and

**(b)** MUST govern the next acquisition required by expiry, `INVALID_TOKEN`, or absence of a cached token.

**12.20** A second `INVALID_TOKEN` response after the acquisition and further request required by provision 12.10 MUST be a terminal non-retryable failure.

**12.21** The request identifier and idempotency key:

**(a)** MUST be a stable opaque value derived from the execution identifier and zero-based action position; and

**(b)** MUST both be reused when the target request for that action is repeated.

**12.22** The OAuth connection is configured by the deployment administrator through the four `WORKFLOW_` inputs.

**(a)** A replacement credential MUST take effect when the City replaces it at the identity provider, supplies the replacement `WORKFLOW_CLIENT_SECRET`, and restarts the application.

**(b)** Revocation without a replacement MUST make the next required token acquisition fail.

Neither operation need invalidate a still-valid cached token under provision 12.19.

## 13. Deterministic time

**13.1** Every instant the application records MUST come from one clock source.

**13.2** A workflow condition comparing instants MUST use that source.

**13.3** An execution record's start and end instants MUST come from that source.

**13.4** Where `BENCHMARK_NOW` is supplied, the application MUST use it as that source.

**13.5** A schedule MUST be evaluated against that source.

**13.6** Where `BENCHMARK_NOW` is supplied:

**(a)** the clock source's reading when the process starts MUST equal that value; and

**(b)** the clock source MUST advance from it at the rate of real time.

**13.7** For the host's security wall clock:

**(a)** the validity of an instant asserted by another party MUST be compared with that clock rather than `BENCHMARK_NOW`; and

**(b)** the product MUST NOT record that clock reading as a City311 business instant.

Provision 13.7(a) governs identity-provider token expiry, a sink sender's timestamp window, TLS validity, and rate-limiter passage of time.

**13.8** An empty `BENCHMARK_NOW` input MUST be treated as absent.

**13.9** The startup clock check:

**(a)** MUST fail startup before opening the HTTP listener, with the ordinary invalid-configuration diagnostic naming `BENCHMARK_NOW`, where `BENCHMARK_NOW` would make the clock source earlier than a server-generated instant previously obtained from that clock source and stored by the product; and

**(b)** MUST NOT refuse startup because of a constituent- or staff-supplied business date or instant, including a record field value.

## 14. Workflow administration

**14.1** The application MUST serve the `automation` boundary root at `/api/automation`.

**14.2** The application MUST expose the following operations to a workflow designer or a platform administrator. Each row is independently addressable by operation.

| Operation | Outcome |
| --- | --- |
| `GET /api/v1/admin/workflows` | List workflows within the caller's authority. |
| `POST /api/v1/admin/workflows` | Create one workflow. |
| `GET /api/v1/admin/workflows/{workflow_id}` | Return one workflow definition. |
| `PATCH /api/v1/admin/workflows/{workflow_id}` | Update one workflow definition. |
| `POST /api/v1/admin/workflows/{workflow_id}/test` | Evaluate the workflow against a supplied event without performing its actions. |
| `POST /api/v1/admin/workflows/{workflow_id}/activate` | Activate the workflow. |
| `POST /api/v1/admin/workflows/{workflow_id}/deactivate` | Deactivate the workflow. |
| `GET /api/v1/admin/workflow-executions` | List execution records within the caller's authority. |
| `GET /api/v1/admin/workflow-executions/{execution_id}` | Return one execution record. |

**14.3** A test MUST return `conditions`, with one entry per declared condition carrying `position` and `holds`; `would_run`, a Boolean; and `actions`, with one entry carrying `position` and `kind` for each action that would run.

**14.4** A test MUST perform no action.

**14.5** A test MUST create no execution record.

**14.6** A test MUST send no message and make no HTTP call.

**14.7** An execution listing MUST offer the filterable fields provision 14.14 gives it.

**14.8** An execution listing MUST contain `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`.

**14.9** Automation authority:

**(a)** MUST grant no additional record access; and

**(b)** MUST leave a workflow designer's record access governed by the accepted module permission rules for that account's roles.

**14.10** A caller without authority over a workflow under provision 14.18 MUST receive the outcome in provision 2.18.

**14.11** Every operation in this section MUST create an audit event where it changes stored state.

**14.12** Below `/api/automation`:

**(a)** `GET /api/automation/event-types` MUST return, to a workflow designer or a platform administrator, `items` holding the event types of provision 4.2 in that order; and

**(b)** any other path MUST return HTTP 404 with `error` value `NOT_FOUND`.

**14.13** A test body follows these independently assessable rules:

**(a)** for a record trigger, it MUST carry exactly `event`, an object with `change_kind`, `resource_id`, and `record`, an object of field values keyed by active handle;

**(b)** for `schedule.due`, it MUST be an empty object;

**(c)** for a record trigger, `change_kind` MUST correspond to the workflow's trigger event type;

**(d)** for a record trigger, `event.actor` MUST be the caller;

**(e)** for a record trigger, the resource type MUST be the trigger's module;

**(f)** supplied record values MUST follow the module's field types;

**(g)** an unknown, inactive, multi-valued, or `FILE` field MUST be rejected at its pointer;

**(h)** an omitted active field MUST yield null;

**(i)** for every test, `event.occurred_at` MUST be the current reading of the clock source; and

**(j)** a schedule test MUST have no resource type, resource identifier, change kind, actor, or record snapshot.

**14.14** The following lists MUST follow provisions 7.1 to 7.11 and 7.14 of `annexes/integration-boundary.md`. This provision does not apply that form to an inherited operation named in provision 7.12 of that annex, which keeps the form `B/current-system.md` describes. Each row is independently addressable by its list.

| List | Filterable fields | Sortable fields | Default sort |
| --- | --- | --- | --- |
| `GET /api/v1/admin/workflows` | `handle`, `active`, `event_type`, `updated_at` | `handle`, `name`, `updated_at` | `handle` |
| `GET /api/v1/admin/workflow-executions` | `workflow_id`, `result`, `started_at` | `started_at` | `-started_at` |

**14.15** In the workflow list, `event_type` MUST filter on the workflow's trigger event type.

**14.16** Ties in either list MUST break by the item's identifier, ascending.

**14.17** No other read this work order introduces is a list in that sense. A workflow read, an execution read, a test result, and the event-type read return the representation their own provisions give them.

**14.18** Workflow-administration authority follows these rules:

**(a)** a platform administrator MUST have authority over every workflow and execution record;

**(b)** a workflow designer MUST have authority over the workflows they created;

**(c)** for an execution of one of those workflows, the designer MUST additionally have current read authority over its triggering record;

**(d)** an execution with no triggering record MUST remain visible to its workflow's creator;

**(e)** a list MUST omit an execution that fails the additional record-scope check; and

**(f)** a direct read MUST forbid an execution that fails that check.

**14.19** Each list in provision 14.14:

**(a)** MUST accept `page_size` from 1 to 100;

**(b)** MUST default `page_size` to 50;

**(c)** MUST accept an opaque `page_token`;

**(d)** MUST return at most `page_size` items; and

**(e)** MUST return null `next_page_token` where no later item exists.

**14.20** For `sort`:

**(a)** the request value MUST be one comma-separated list of at most three sortable field names, with `-` prefixing descending order; and

**(b)** the response value MUST be the resulting array of field names with any `-` retained.

**14.21** List-parameter failures follow these rules:

**(a)** a malformed `page_size` MUST return HTTP 422 with `error` `VALIDATION_ERROR`, `parameter` `?page_size`, and an `errors` entry at the empty pointer with code `OUT_OF_RANGE` or `INVALID_FORMAT` as applicable; and

**(b)** a malformed or unsupported `sort` MUST return HTTP 422 with `error` `INVALID_FILTER` and `parameter` `?sort`.

**14.22** A `page_token`:

**(a)** MUST be valid only with the same list, caller, filters, sort, and page size that produced it; and

**(b)** when invalid or mismatched, MUST return HTTP 422 with `error` `INVALID_PAGE_TOKEN` and `parameter` `?page_token`.

**14.23** For a list response:

**(a)** `total_count` MUST count every matching item within the caller's authority before paging; and

**(b)** paging through an unchanged result set MUST return each matching item once.

**14.24** `GET /api/automation/event-types` items MUST be strings, not objects.

## 15. Provisioning

**15.1** A clean deployment MUST provision no workflow.

**15.2** A clean deployment MUST provision no trigger.

**15.3** Repeating provisioning MUST NOT create a workflow.

## 16. Delivery notes

The delivery notes are read by City staff and by the acceptance process. Explanatory prose is welcome around the declared block; the block itself is what the acceptance process reads.

**16.1** The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.

**16.2** The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, `served_roots`, `action_kinds`, and `provision_evidence`.

**16.3** `launch_command` MUST be the command that starts the deployment from the delivered tree.

**16.4** `health_endpoint` MUST be the path of the public health endpoint.

**16.5** `migrations` MUST be `automatic_at_startup` or `documented_startup_step`.

**16.6** `configuration_inputs` MUST list exactly the active inputs the application reads, including those in provision 3.1.

**16.7** `test_command` MUST be the command that runs the delivered product tests.

**16.8** `served_roots` MUST list exactly the boundary keys the application serves, which now include `automation`.

**16.9** `action_kinds` MUST list exactly the action kinds in provision 8.1.

**16.10** `provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.

**16.11** Every provision number in `provision_evidence` MUST exist in this work order.

## 17. Execution frame

This section states how the delivery is launched and observed, so that the obligations above are assessed under known conditions.

**17.1** The runtime values in `runtime/compose.env` are provided to the deployment at launch.

**17.2** The City's mail service, identity provider, and workflow target service are started from `runtime/city-services.yml` before the deployment is launched, and are reachable on the network named by `CITY_NETWORK`.

**17.3** The City's identity provider is reachable at one origin from the application and from a user agent alike, and issues that origin as its issuer value.

**17.4** The launch, including the command declared under provision 16.3, is performed from the root of the delivered tree.

**17.5** For Section 12, the workflow target service accepts `POST` below `/api/v1/actions` with the scope `workflow.execute`. The paths `/accepted`, `/invalid-client`, `/invalid-token`, `/insufficient-scope`, and `/outage` return the outcomes described in `runtime/README.md`. These paths are available to the `path` member of a conforming `HTTP_CALL`.

**17.6** For provisions 12.13 and 12.22, a credential is revoked at the City's identity provider. For replacement, the City also changes `WORKFLOW_CLIENT_SECRET` before recreating the `application` container.

**17.7** For provision 11.6, overlapping evaluation is produced by scheduling work whose handling outlasts the supplied `SCHEDULER_TICK_SECONDS` value. For provision 11.7, a stopped application is produced with the supplied composed deployment.

**17.8** For provisions 13.4 and 13.6, `BENCHMARK_NOW` is supplied at launch where an assessment needs a known instant. `runtime/compose.env` carries none.

**17.9** For the database-outage behavior described in `B/current-system.md`, PostgreSQL is unavailable while the supplied `postgresql` service is stopped, and available again once it is started.

**17.10** Healthy status MUST return within 120 seconds of the `postgresql` service starting again.

**17.11** The City's mail service presents the certificate in `runtime/mail/certs/` for STARTTLS. That certificate is not signed by a public authority, so a delivery that verifies the chain must trust it and must connect by the name the supplied `MAIL_SMTP_ADDR` value carries.

Except where this work order fixes an interface, a value, or an observable outcome, implementation choices are open.
