# Corteza platform boundaries for City311

Status: proposed authoring companion contract

Distribution: excluded from implementation-agent input

Global provision prefix: `PLATFORM` (for example, `PLATFORM-3.1.1`).

Numbered provisions are independently addressable. A keyed table row can be cited as `section [key]`.

## 1. Purpose and compatibility

**1.1.1** A platform subsystem's generated REST document MUST be frozen before the first delivery that implements or consumes that subsystem. <!-- ID: PLATFORM-1.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.2** A generated REST document MUST agree with the behavior described by this contract. <!-- ID: PLATFORM-1.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.3** Public compatibility MUST cover route, method, authentication, request representation, response representation, status code, and pagination behavior named by the applicable contract. <!-- ID: PLATFORM-1.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.4** Internal packages and database tables MAY evolve while public compatibility is preserved. <!-- ID: PLATFORM-1.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 2. Public API roots

**2.1.1** Public subsystem roots and responsibilities MUST follow this table. Each row is independently addressable by boundary key. <!-- ID: PLATFORM-2.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Boundary key | HTTP root | Responsibility |
| --- | --- | --- |
| `authentication` | configured auth root and `/.well-known/openid-configuration` | Local and federated sign-in, tokens, sessions, and discovery | <!-- ID: PLATFORM-2.1.1[authentication]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `system` | `/api/system` | Users, roles, applications, settings, labels, permissions, templates, notifications, attachments, action log, and system reports | <!-- ID: PLATFORM-2.1.1[system]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `compose` | `/api/compose` | Namespaces, modules, fields, records, pages, charts, attachments, import/export, permissions, and automation hooks | <!-- ID: PLATFORM-2.1.1[compose]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `automation` | `/api/automation` | Workflows, triggers, sessions, execution, scheduling, scripts, and execution history | <!-- ID: PLATFORM-2.1.1[automation]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `federation` | `/api/federation` | Nodes, trust, structure and data synchronisation, and synchronisation jobs | <!-- ID: PLATFORM-2.1.1[federation]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `discovery` | `/api/discovery` | Resources, mappings, feeds, indexing, and scoped search | <!-- ID: PLATFORM-2.1.1[discovery]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `gateway` | `/api/gateway` | Registered routes, filters, profiling, sink and proxy behavior | <!-- ID: PLATFORM-2.1.1[gateway]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `city311` | `/api/v1` | City311 public, account, staff, administration, reporting, and integration-client operations | <!-- ID: PLATFORM-2.1.1[city311]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `documentation` | `/api/docs` | Generated descriptions for active public server APIs | <!-- ID: PLATFORM-2.1.1[documentation]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 3. Identity, access, and tenancy

**3.1.1** A user MUST have a stable identifier and active state. <!-- ID: PLATFORM-3.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:108 §4.1.1; KIND: REFINEMENT -->

**3.1.2** An authenticated user MUST be associated with credentials or an immutable provider subject. <!-- ID: PLATFORM-3.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:108 §4.1.1; KIND: REFINEMENT -->

**3.1.3** A role MUST collect named permissions. <!-- ID: PLATFORM-3.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:108 §4.1.1; KIND: REFINEMENT -->

**3.1.4** Department, district, ownership, or explicit relationship MAY further narrow a granted operation. <!-- ID: PLATFORM-3.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:108 §4.1.1; KIND: REFINEMENT -->

**3.1.5** A protected operation MUST begin with no authority until an applicable grant is established. <!-- ID: PLATFORM-3.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:165 §4.3.3; KIND: REFINEMENT -->

**3.1.6** Role removal, suspension, session revocation, or integration-client revocation MUST affect the next request. <!-- ID: PLATFORM-3.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:165 §4.3.3; KIND: REFINEMENT -->

**3.2.1** The effective access decision MUST govern list membership, direct reads, mutations, attachments, reports, exports, discovery results, and automation execution. <!-- ID: PLATFORM-3.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:146 §4.2.2; KIND: REFINEMENT -->

**3.2.2** A frontend capability list MAY control navigation and presentation. <!-- ID: PLATFORM-3.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:863 §12.2.3; KIND: INTERFACE_BOUNDARY -->

**3.2.3** The server MUST repeat the access decision when an operation is attempted. <!-- ID: PLATFORM-3.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:146 §4.2.2; KIND: REFINEMENT -->

## 4. Records, revisions, and lists

**4.1.1** A persisted resource MUST have a stable identifier. <!-- ID: PLATFORM-4.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:946 §13.4.2; KIND: REFINEMENT -->

**4.1.2** A persisted resource MUST have server-maintained creation and update times where its contract exposes them. <!-- ID: PLATFORM-4.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:275 §6.6.3; KIND: REFINEMENT -->

**4.1.3** A concurrently mutable resource MUST expose a revision or version. <!-- ID: PLATFORM-4.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:730 §10.7.1; KIND: REFINEMENT -->

**4.1.4** A client mutation subject to optimistic concurrency MUST present the expected revision or version. <!-- ID: PLATFORM-4.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:730 §10.7.1; KIND: REFINEMENT -->

**4.1.5** A stale mutation MUST be rejected without changing the current committed resource. <!-- ID: PLATFORM-4.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:730 §10.7.1; KIND: REFINEMENT -->

**4.1.6** A successful state-changing transaction MUST advance its exposed revision relative to the preceding committed revision. <!-- ID: PLATFORM-4.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:730 §10.7.1; KIND: REFINEMENT -->

**4.2.1** A list MUST use deterministic sorting. <!-- ID: PLATFORM-4.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:838 §11.7.2; KIND: INTERFACE_BOUNDARY -->

**4.2.2** A list MUST enforce its published page-size bound. <!-- ID: PLATFORM-4.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:838 §11.7.2; KIND: INTERFACE_BOUNDARY -->

**4.2.3** A continuation token MUST be opaque to its client. <!-- ID: PLATFORM-4.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:838 §11.7.2; KIND: INTERFACE_BOUNDARY -->

**4.2.4** A list MUST echo applied filters when its subsystem contract requires that field. <!-- ID: PLATFORM-4.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:448 §8.2.4; KIND: INTERFACE_BOUNDARY -->

**4.2.5** A malformed filter MUST be distinguishable from an empty result. <!-- ID: PLATFORM-4.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:844 §11.7.4; KIND: INTERFACE_BOUNDARY -->

**4.3.1** Schema change, import, bulk work, privacy processing, and provisioning MUST report their completed outcome. <!-- ID: PLATFORM-4.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:440 §8.2.1; KIND: REFINEMENT -->

**4.3.2** An operation declared atomic MUST expose either its complete result or its prior committed state. <!-- ID: PLATFORM-4.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1010 §14.2.4; KIND: REFINEMENT -->

## 5. Events, queued work, and automation

**5.1.1** A domain event MUST be published after its source transaction commits. <!-- ID: PLATFORM-5.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.2** A redeliverable event MUST carry a stable logical event identifier. <!-- ID: PLATFORM-5.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.3** An asynchronous operation MUST expose `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, or `CANCELLED` as applicable. <!-- ID: PLATFORM-5.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.1** An automation definition MUST be versioned. <!-- ID: PLATFORM-5.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.2** Activation MUST select a version for live triggers. <!-- ID: PLATFORM-5.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.3** An execution record MUST retain trigger, selected version, evaluated conditions, attempted actions, result, timing, and sanitised error. <!-- ID: PLATFORM-5.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:336 §7.3.4; KIND: REFINEMENT -->

**5.2.4** Script and expression execution MUST remain within configured permission and resource limits. <!-- ID: PLATFORM-5.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.5** Expression evaluation MUST reject host-code execution and undeclared outbound network access. <!-- ID: PLATFORM-5.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 6. Attachments and exports

**6.1.1** Attachment metadata and attachment bytes MUST have separate identifiers. <!-- ID: PLATFORM-6.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.1.2** An attachment read or download MUST apply the current permission of its parent resource. <!-- ID: PLATFORM-6.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:562 §9.4.4; KIND: REFINEMENT -->

**6.1.3** Attachment validation MUST cover filename, media type, size, and count before the parent transaction commits. <!-- ID: PLATFORM-6.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:562 §9.4.4; KIND: REFINEMENT -->

**6.1.4** Attachment metadata MUST contain the attachment identifier and its applicable sensitivity classification. <!-- ID: PLATFORM-6.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.2.1** A CSV export MUST use UTF-8 with a header row, comma delimiter, RFC 4180 quoting, CRLF line endings, and ISO 8601 timestamps. <!-- ID: PLATFORM-6.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:621 §9.8.5; KIND: REFINEMENT -->

**6.2.2** An export MUST apply the requesting actor's effective record scope at generation time. <!-- ID: PLATFORM-6.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:838 §11.7.2; KIND: REFINEMENT -->

## 7. Contract evolution

**7.1.1** An existing documented client MUST continue to receive a representation it can process for the lifetime of the applicable contract version. <!-- ID: PLATFORM-7.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:95 §3.3.5; KIND: REFINEMENT -->

**7.1.2** An additive optional response field MAY be introduced compatibly. <!-- ID: PLATFORM-7.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:95 §3.3.5; KIND: REFINEMENT -->

**7.1.3** Removing or renaming an operation, changing a required field, narrowing an accepted value, or changing an established access or error semantic MUST require an express contract amendment. <!-- ID: PLATFORM-7.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:95 §3.3.5; KIND: REFINEMENT -->

**7.2.1** Generated server documents and generated client types MUST be projections of the same public definition. <!-- ID: PLATFORM-7.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.2** Regeneration from unchanged sources MUST produce equivalent output. <!-- ID: PLATFORM-7.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
