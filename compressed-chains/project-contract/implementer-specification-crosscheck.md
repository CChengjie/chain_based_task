# Implementer-specification cross-check

本文件把实施规格草案的每一条编号条款映射到 `project-contract/` 的合同条款。它补全 `qualification.md` 中 `SOURCE` 方向相反的一半：`qualification.md` 从合同条款回溯来源，本文件从原始条款出发，说明每条要求现在由哪些合同条款承担。

Source: `implementer-specification-draft-2026-08-23.docx`, as reproduced in `compressed-chains/09_C311-CUMULATIVE/original-requirements.md`. That chain reproduces all 300 numbered clauses; other chains reproduce subsets of the same text.

Contract provisions use the global prefixes defined in `qualification.md`.

## Status values

| Status | Meaning |
| --- | --- |
| covered | The contract already stated the requirement. |
| added | The contract lacked the requirement; it is added by this change. |
| amended | An existing contract provision is strengthened to match its source clause. |
| divergent | The contract deliberately differs; the contract governs. |
| interpretive | The clause governs how the draft is read; the contract's interpretation prose covers it. |
| informative | The clause describes evaluation rather than a product obligation. |

## Summary

| Status | Clauses |
| --- | ---: |
| covered | 177 |
| added | 105 |
| amended | 2 |
| divergent | 10 |
| interpretive | 5 |
| informative | 1 |
| total | 300 |

## Amendments

- `DOMAIN-5.1.3` changed from MAY to MUST: a portal-visible `PRIMARY_REQUESTER`, `AFFECTED_RESIDENT` or `REPORTER` relationship grants portal viewing (draft 9.3.3).
- `EXTERNAL-7.1.3` changed from MAY to MUST: a recurring ICS event contains `RRULE` (draft 7.4.2).
- `DOMAIN-2.1.1` gained the `language` vocabulary row (draft 15.1.1). This is additive.

Both modal changes align the contract to its cited source clause, as required by the modal-preservation rule in `qualification.md`.

## Deliberate divergences

- **1.1.1** — The authoring specification is not supplied to implementers; each delivery supplies a self-contained B/R package.
- **1.1.2** — Complete task input is the episode package, not the specification.
- **3.1.1** — Each delivery's supplied product tree is its authoritative baseline; provenance stays in authoring records.
- **3.1.2** — The benchmark sequence starts product-greenfield at FND; Corteza and City311 capabilities are delivered across episodes rather than pre-existing.
- **7.13.2** — Stable help keys are addressed through the context-key to help-key mapping in D 11.2.1; the specification uses the context key as the public help key.
- **10.6.2** — The specification calls permanent failures 4xx; E follows 11.5.6, where 550 and 553 are permanent.
- **11.1.1** — The CivicWorks protocol is owned by E §3 rather than a separate implementer-input file.
- **11.2.2** — The fixture route is POST /internal/integrations/mapping/geocode; the public product route POST /api/v1/geocode matches the specification.
- **11.4.3** — E additionally requires Idempotency-Key for workflow actions.
- **13.2.1** — R is a superset: it adds HTTP_ADDR, BUILD_VERSION, LOG_LEVEL, HTTP_METRICS_*, CIVICWORKS_CALLBACK_BASE_URL, and BENCHMARK_RUN_ID, each with an activation point.

## Observations outside the contracts

- `external-customer-mock` differs from both the draft and `EXTERNAL`: mapping uses `GET /map/v1/geocode?q=`, the workflow token variable is `WORKFLOW_TOKEN_URL` rather than `WORKFLOW_OAUTH_TOKEN_URL`, and the run identifier is `CUSTOMER_MOCK_RUN_ID` rather than `BENCHMARK_RUN_ID`. A delivery consuming that mock needs an adapter or a mock change before `EXTERNAL` can be observed against it.
- Draft 10.6.2(b) and 11.5.6 disagree on which SMTP failures are permanent; `EXTERNAL` follows 11.5.6.

## Clause ledger

### Chapter 1: Document status and normative rules

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 1.1.1 | divergent | SYS 1.1.1–1.1.4 | The authoring specification is not supplied to implementers; each delivery supplies a self-contained B/R package. |
| 1.1.2 | divergent | SYS 1.1.2; episode B/R/runtime | Complete task input is the episode package, not the specification. |
| 1.1.3 | covered | SYS 1.2.1–1.2.2 |  |
| 1.1.4 | covered | SYS 1.1.4, 1.2.4 |  |
| 1.1.5 | added | SYS 1.3.1–1.3.2 |  |
| 1.2.1 | interpretive | SYS §1 prose |  |
| 1.2.2 | interpretive | SYS §1 prose |  |
| 1.2.3 | interpretive | SYS §1 prose |  |
| 1.2.4 | interpretive | SYS §1 prose |  |
| 1.2.5 | interpretive | SYS §1 prose |  |
| 1.2.6 | added | SYS §1 prose | Roman subdivisions and table incorporation added to the interpretation prose. |
| 1.3.1 | added | SYS 1.4.1 | Baseline is defined per delivery. |

### Chapter 2: Task goal and system context

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 2.1.1 | covered | SYS 2.1.1, 6.2–6.4 |  |
| 2.1.2 | covered | SYS 2.1.1, 7.2, 10.1 |  |
| 2.1.3 | covered | SYS 11.1.1; EXTERNAL §3, §6 |  |
| 2.1.4 | added | SYS 2.3.5 |  |
| 2.2.1 | covered | SYS 2.2.1 |  |
| 2.2.2 | covered | SYS 5.1.1, 6.1.1; DOMAIN §8 |  |
| 2.2.3 | covered | SYS 2.1.1, 8.1 |  |
| 2.2.4 | covered | SYS 6.3–6.5, 7.2, 8.3 |  |
| 2.2.5 | covered | SYS 8.5, 9.1–9.3, 10, 12.1 |  |
| 2.2.6 | covered | SYS 5.1.5, 11.1.1; EXTERNAL §2–§7 |  |
| 2.3.1 | added | SYS 2.4.3 |  |
| 2.3.2 | added | SYS 2.4.1 |  |
| 2.3.3 | added | SYS 2.4.2 |  |
| 2.3.4 | added | SYS 2.4.4 |  |
| 2.3.5 | added | SYS 2.4.5 |  |
| 2.3.6 | added | SYS 2.4.6 |  |

### Chapter 3: Brownfield baseline and regression contract

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 3.1.1 | divergent | SYS 1.1.4; episode B | Each delivery's supplied product tree is its authoritative baseline; provenance stays in authoring records. |
| 3.1.2 | divergent | SYS 3.1.1 | The benchmark sequence starts product-greenfield at FND; Corteza and City311 capabilities are delivered across episodes rather than pre-existing. |
| 3.1.3 | added | SYS 3.3.2; RUNTIME 5.2.3 |  |
| 3.2.1 | covered | SYS 14.2.2 |  |
| 3.2.2 | added | SYS 3.3.1 |  |
| 3.2.3 | added | RUNTIME 5.2.2, 5.2.5; SYS 13.3.3 |  |
| 3.3.1 | added | RUNTIME 5.1.6 |  |
| 3.3.2 | added | SYS 3.3.3 | Activated once staff sign-in is delivered. |
| 3.3.3 | added | SYS 3.3.4 | Activated once staff record operations are delivered. |
| 3.3.4 | covered | RUNTIME 5.2.3(a)–(h); SYS 13.3.3 |  |
| 3.3.5 | covered | PLATFORM 7.1.1–7.1.3 |  |
| 3.3.6 | covered | SYS 4.2.3–4.2.6 |  |
| 3.4.1 | added | SYS 3.2.6; RUNTIME 5.3.5 |  |
| 3.4.2 | covered | SYS 13.3.1–13.3.2; RUNTIME 5.1.3 |  |

### Chapter 4: Actors, roles and permissions

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 4.1.1 | added | SYS 4.1.1–4.1.2, 3.2.2 | 4.1.1(b) added as S 4.1.2. Platform-administrator scope is stated as the deployment rather than all tenants. |
| 4.2.1 | covered | SYS 4.2.1–4.2.2 |  |
| 4.2.2 | covered | SYS 4.2.3–4.2.4 |  |
| 4.2.3 | covered | SYS 4.2.5–4.2.6 |  |
| 4.2.4 | covered | SYS 4.4.1–4.4.2 |  |
| 4.2.5 | covered | SYS 4.3.1–4.3.2 |  |
| 4.2.6 | added | SYS 4.3.3–4.3.7 | 4.2.6(a) added as S 4.3.7. |
| 4.3.1 | covered | SYS 13.1.4; HTTP 2.4.2 |  |
| 4.3.2 | covered | SYS 13.1.3; HTTP 2.4.1 |  |
| 4.3.3 | added | SYS 3.2.5, 12.5.9; HTTP 1.3.4 | User-readable access-denied state added as S 12.5.9. |

### Chapter 5: Governing principles

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 5.1.1 | added | SYS 12.8.1 |  |
| 5.1.2 | added | SYS 6.5.6, 12.8.2 |  |
| 5.1.3 | added | SYS 12.8.3, 7.4.6 |  |
| 5.2.1 | added | SYS 12.8.4 |  |
| 5.2.2 | added | SYS 12.3.6, 12.8.5 |  |
| 5.3.1 | covered | SYS 3.2.3 | Stated as MUST in the authoring specification. |
| 5.3.2 | covered | SYS 11.2.2–11.2.3 |  |
| 5.3.3 | covered | SYS 11.2.4 |  |

### Chapter 6: Technical requirements

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 6.1.1 | covered | RUNTIME 2.1.1–2.1.4 |  |
| 6.1.2 | added | RUNTIME 5.1.1–5.1.2, 2.1.6 | 6.1.2(b) added as R 2.1.6. |
| 6.2.1 | covered | SYS 12.2.1–12.2.3 |  |
| 6.2.2 | covered | SYS 12.2.3 |  |
| 6.2.3 | covered | SYS 12.2.2 |  |
| 6.2.4 | covered | SYS 2.2.3 |  |
| 6.2.5 | covered | SYS 2.2.1 |  |
| 6.3.1 | covered | SYS 12.4.1 |  |
| 6.3.2 | added | SYS 12.4.3 |  |
| 6.3.3 | covered | SYS 12.4.2 |  |
| 6.4.1 | covered | SYS 12.3.1 |  |
| 6.4.2 | covered | SYS 12.3.3 |  |
| 6.4.3 | covered | SYS 12.3.2, 12.3.4–12.3.5 |  |
| 6.4.4 | added | SYS 12.3.8 |  |
| 6.5.1 | covered | SYS 13.1.1–13.1.2 |  |
| 6.5.2 | covered | SYS 13.2.1–13.2.3 |  |
| 6.5.3 | added | SYS 13.2.4, 13.2.7; EXTERNAL 6.2.6 | Sanitisation scope widened to all rich HTML. |
| 6.5.4 | covered | SYS 2.3.2; RUNTIME 4.1.2 |  |
| 6.6.1 | covered | RUNTIME 6.1.3; DOMAIN 1.1.3 |  |
| 6.6.2 | covered | DOMAIN 1.1.3–1.1.4 |  |
| 6.6.3 | covered | DOMAIN 1.1.1–1.1.2 |  |
| 6.7.1 | covered | SYS 12.1.1–12.1.2; DOMAIN 1.3.1–1.3.2 |  |
| 6.7.2 | covered | SYS 12.1.3–12.1.5; HTTP 7.4.1–7.4.5 | Browser-session persistence mechanism added as H 7.4.3. |
| 6.7.3 | added | SYS 12.1.6–12.1.7; HTTP 7.3.5 |  |

### Chapter 7: Functional requirements

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 7.1.1 | covered | SYS 9.1.1 |  |
| 7.1.2 | covered | SYS 9.1.2 |  |
| 7.1.3 | added | SYS 9.2.1, 9.2.5 | Rollback target added as S 9.2.5. |
| 7.1.4 | added | SYS 9.1.3; HTTP 10.1.1 [branding] |  |
| 7.1.5 | covered | SYS 9.2.3; DOMAIN 11.1.1 |  |
| 7.1.6 | added | SYS 9.2.1–9.2.2, 9.2.6 |  |
| 7.2.1 | added | SYS 2.2.2, 12.6.1 |  |
| 7.2.2 | added | SYS 12.6.2–12.6.4 |  |
| 7.2.3 | added | SYS 12.6.5 |  |
| 7.3.1 | added | SYS 8.5.1 |  |
| 7.3.2 | added | SYS 8.5.2–8.5.3 |  |
| 7.3.3 | covered | SYS 5.4.2–5.4.3 |  |
| 7.3.4 | covered | HTTP 9.2.3; PLATFORM 5.2.3 |  |
| 7.3.5 | added | SYS 8.5.4; EXTERNAL 5.3.1 |  |
| 7.4.1 | covered | SYS 8.3.3; EXTERNAL 7.1.1 |  |
| 7.4.2 | amended | EXTERNAL 7.1.2–7.1.3 | E 7.1.3 changed from MAY to MUST for recurring events. |
| 7.4.3 | covered | EXTERNAL 7.1.4–7.1.5, 7.2.1 |  |
| 7.4.4 | covered | EXTERNAL 7.2.2–7.2.4 |  |
| 7.5.1 | covered | SYS 5.1.5; EXTERNAL 4.1–4.2 |  |
| 7.5.2 | covered | EXTERNAL 4.1.6 |  |
| 7.5.3 | covered | EXTERNAL 4.3.1, 4.3.3 |  |
| 7.5.4 | covered | EXTERNAL 4.3.5 | 7.5.4(b) recoverable identity-provider error is covered by S 11.2.2–11.2.6. |
| 7.6.1 | covered | SYS 6.2.1–6.2.2 |  |
| 7.6.2 | covered | SYS 6.2.3 |  |
| 7.6.3 | covered | SYS 6.4.5 |  |
| 7.6.4 | added | SYS 7.2.1–7.2.2, 7.2.6–7.2.7 |  |
| 7.6.5 | covered | HTTP 11.1.1–11.1.8 |  |
| 7.6.6 | covered | HTTP 4.1.1–4.1.4 |  |
| 7.7.1 | covered | SYS 6.5.3; HTTP §5 |  |
| 7.7.2 | covered | SYS 6.5.4–6.5.5 |  |
| 7.7.3 | added | SYS 6.5.6, 6.5.8–6.5.9 |  |
| 7.8.1 | covered | DOMAIN 5.1.1–5.1.2 |  |
| 7.8.2 | covered | SYS 4.3.1–4.3.2 |  |
| 7.8.3 | covered | DOMAIN 5.2.1–5.2.3 |  |
| 7.8.4 | covered | SYS 8.3.1–8.3.2 |  |
| 7.8.5 | added | DOMAIN 3.1.1, 3.3.1–3.3.3 |  |
| 7.9.1 | added | SYS 4.3.3, 4.3.8 |  |
| 7.9.2 | added | SYS 6.3.1–6.3.6 |  |
| 7.9.3 | covered | SYS 6.4.1; HTTP 7.1.1 |  |
| 7.9.4 | covered | SYS 6.4.2, 8.1.4 |  |
| 7.9.5 | covered | SYS 7.4 |  |
| 7.10.1 | added | SYS 10.1.1–10.1.6 | Audit filtering added as S 10.1.6. |
| 7.10.2 | covered | DOMAIN 4.1.1–4.2.4 |  |
| 7.10.3 | covered | SYS 8.4.1–8.4.4 |  |
| 7.10.4 | covered | DOMAIN 10.3; HTTP 9.1.1 [contact_export] |  |
| 7.11.1 | covered | DOMAIN 8.3 |  |
| 7.11.2 | covered | DOMAIN 8.1–8.2; HTTP 6.1.1 |  |
| 7.11.3 | covered | DOMAIN 3.2.1 |  |
| 7.12.1 | covered | SYS 10.3.1–10.3.2 |  |
| 7.12.2 | covered | SYS 9.3.1–9.3.2; DOMAIN 12.1 |  |
| 7.12.3 | covered | SYS 10.3.3 |  |
| 7.13.1 | covered | SYS 9.2.4 |  |
| 7.13.2 | divergent | SYS 9.2.1, 9.2.7; DOMAIN 11.2.1–11.2.2 | Stable help keys are addressed through the context-key to help-key mapping in D 11.2.1; the specification uses the context key as the public help key. |

### Chapter 8: Customer experience requirements

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 8.1.1 | added | SYS 6.1.2 |  |
| 8.1.2 | added | SYS 7.1.2 |  |
| 8.1.3 | covered | SYS 7.3.2–7.3.3 |  |
| 8.2.1 | added | SYS 12.5.1 |  |
| 8.2.2 | added | SYS 12.5.2–12.5.3 |  |
| 8.2.3 | added | SYS 11.2.1, 11.2.5–11.2.6 |  |
| 8.2.4 | added | SYS 12.5.4–12.5.5 |  |
| 8.3.1 | covered | SYS 12.3.6 |  |
| 8.3.2 | covered | SYS 6.2.3(e)–(f) |  |
| 8.3.3 | added | SYS 6.4.6 |  |
| 8.4.1 | added | SYS 12.1.8 |  |
| 8.4.2 | added | SYS 12.2.3–12.2.5 |  |
| 8.4.3 | added | SYS 12.2.6 |  |

### Chapter 9: Data, validation and persistence

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 9.1.1 | covered | DOMAIN 3.1.1 |  |
| 9.1.2 | covered | DOMAIN 3.2.1–3.2.2 |  |
| 9.1.3 | covered | DOMAIN 3.2.3–3.2.4 |  |
| 9.2.1 | covered | DOMAIN 4.1.1, 1.2.3 |  |
| 9.2.2 | covered | RUNTIME 6.2.3, 6.2.5 |  |
| 9.2.3 | covered | DOMAIN 4.2.1–4.2.2 |  |
| 9.2.4 | covered | DOMAIN 4.2.3–4.2.4 |  |
| 9.3.1 | covered | DOMAIN 2.1.1 [relationship_type] |  |
| 9.3.2 | covered | DOMAIN 5.1.1–5.1.2 |  |
| 9.3.3 | amended | DOMAIN 5.1.3 | D 5.1.3 changed from MAY to MUST. |
| 9.3.4 | added | DOMAIN 5.1.4–5.1.6 |  |
| 9.3.5 | covered | DOMAIN 5.2.1–5.2.3 |  |
| 9.3.6 | covered | DOMAIN 5.3.1 |  |
| 9.3.7 | added | DOMAIN 5.5.1–5.5.2 |  |
| 9.4.1 | covered | DOMAIN 5.4.1–5.4.2 |  |
| 9.4.2 | covered | DOMAIN 5.4.3 |  |
| 9.4.3 | added | DOMAIN 5.4.4–5.4.5, 5.4.7 |  |
| 9.4.4 | covered | DOMAIN 5.4.6; EXTERNAL 3.2.13 |  |
| 9.5.1 | covered | DOMAIN 4.3.3–4.3.6 |  |
| 9.5.2 | covered | DOMAIN 4.3.7–4.3.8 |  |
| 9.5.3 | covered | DOMAIN 2.2.1 |  |
| 9.6.1 | covered | DOMAIN 2.1.1 [contact_category] |  |
| 9.6.2 | covered | SYS 9.3.1; DOMAIN 2.1.1 [custom_field_type] |  |
| 9.6.3 | added | DOMAIN 12.1.1–12.1.2 |  |
| 9.6.4 | covered | SYS 9.3.2 |  |
| 9.6.5 | added | SYS 9.3.3–9.3.5 |  |
| 9.7.1 | covered | SYS 10.1.1 |  |
| 9.7.2 | covered | DOMAIN 9.1.1 |  |
| 9.7.3 | covered | SYS 10.1.3–10.1.5 |  |
| 9.7.4 | covered | SYS 10.2.1; DOMAIN 9.2.1 |  |
| 9.7.5 | covered | SYS 10.2.2–10.2.4; DOMAIN 9.2.2–9.2.3 |  |
| 9.8.1 | covered | SYS 10.3.1; DOMAIN 10.1.1 |  |
| 9.8.2 | covered | SYS 10.3.2; DOMAIN 10.2.1–10.2.4 |  |
| 9.8.3 | added | DOMAIN 10.2.5; SYS 10.3.4 |  |
| 9.8.4 | covered | DOMAIN 10.3.1–10.3.2 |  |
| 9.8.5 | covered | PLATFORM 6.2.1 |  |
| 9.8.6 | covered | DOMAIN 10.2.6 |  |

### Chapter 10: Workflows and state machines

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 10.1.1 | added | DOMAIN 2.1.1, 2.1.4 | State meanings added as D 2.1.4. |
| 10.1.2 | covered | DOMAIN 6.1.1 |  |
| 10.1.3 | covered | DOMAIN 6.1.2; SYS 8.1.2–8.1.4 |  |
| 10.1.4 | covered | DOMAIN 6.1.3–6.1.4 |  |
| 10.1.5 | covered | SYS 8.2.1–8.2.2 |  |
| 10.2.1 | added | SYS 7.2.8 |  |
| 10.2.2 | added | SYS 7.2.9–7.2.11 |  |
| 10.2.3 | added | DOMAIN 6.2.1; SYS 8.1.5 |  |
| 10.2.4 | covered | EXTERNAL 3.3.10–3.3.13 |  |
| 10.2.5 | added | SYS 7.2.12; EXTERNAL 3.2.12 |  |
| 10.2.6 | added | SYS 4.3.5–4.3.6, 4.3.8–4.3.9 |  |
| 10.3.1 | covered | SYS 7.4.1–7.4.2; DOMAIN 7.1 |  |
| 10.3.2 | covered | SYS 7.4.3–7.4.4; DOMAIN 7.2.1–7.2.2 |  |
| 10.3.3 | covered | DOMAIN 7.2.3–7.2.4 |  |
| 10.3.4 | added | SYS 7.4.5–7.4.6 |  |
| 10.3.5 | covered | DOMAIN 7.2.6–7.2.7 |  |
| 10.4.1 | added | DOMAIN 5.3.2–5.3.3; SYS 8.3.6–8.3.7 |  |
| 10.4.2 | covered | DOMAIN 5.3.4–5.3.5 |  |
| 10.4.3 | covered | DOMAIN 5.3.6 |  |
| 10.5.1 | covered | DOMAIN 8.1.3–8.1.4 |  |
| 10.5.2 | covered | DOMAIN 8.2.1–8.2.2 |  |
| 10.5.3 | covered | DOMAIN 8.2.3–8.2.5 |  |
| 10.5.4 | added | DOMAIN 8.1.1–8.1.2, 8.2.1, 8.2.8 |  |
| 10.5.5 | covered | DOMAIN 8.2.6–8.2.7 |  |
| 10.5.6 | covered | DOMAIN 8.3.2–8.3.4 |  |
| 10.6.1 | covered | EXTERNAL 6.3.2 |  |
| 10.6.2 | divergent | EXTERNAL 6.3.3–6.3.6 | The specification calls permanent failures 4xx; E follows 11.5.6, where 550 and 553 are permanent. |
| 10.6.3 | covered | EXTERNAL 6.3.1; SYS 8.4.5 |  |
| 10.7.1 | covered | HTTP 3.2.1; PLATFORM 4.1.3; DOMAIN 4.1.1 [version] |  |
| 10.7.2 | covered | HTTP 3.2.4–3.2.5; PLATFORM 4.1.5 |  |

### Chapter 11: External-system contracts

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 11.1.1 | divergent | EXTERNAL §3 | The CivicWorks protocol is owned by E §3 rather than a separate implementer-input file. |
| 11.1.2 | covered | EXTERNAL 3.1.1 |  |
| 11.1.3 | covered | EXTERNAL 3.2.2–3.2.3, 3.2.13 |  |
| 11.2.1 | covered | EXTERNAL 2.1.1–2.1.2 |  |
| 11.2.2 | divergent | EXTERNAL 2.1.3–2.1.4, 2.4.1 | The fixture route is POST /internal/integrations/mapping/geocode; the public product route POST /api/v1/geocode matches the specification. |
| 11.2.3 | covered | EXTERNAL 2.2.4, 2.3.1 |  |
| 11.2.4 | covered | EXTERNAL 2.3.2–2.3.3 |  |
| 11.3.1 | covered | RUNTIME 4.1.3 |  |
| 11.3.2 | covered | EXTERNAL 4.1.1–4.1.3 |  |
| 11.3.3 | covered | EXTERNAL 4.1.4–4.1.5 |  |
| 11.3.4 | covered | EXTERNAL 4.1.6–4.1.7 |  |
| 11.3.5 | covered | EXTERNAL 4.2.1–4.2.3 |  |
| 11.3.6 | covered | EXTERNAL 4.3.1–4.3.3 |  |
| 11.3.7 | covered | EXTERNAL 4.3.4 |  |
| 11.3.8 | covered | DOMAIN 8.4.1; EXTERNAL 4.3.5 |  |
| 11.3.9 | covered | EXTERNAL 4.4.1–4.4.2; RUNTIME 4.1.3 |  |
| 11.4.1 | covered | EXTERNAL 5.1.1 |  |
| 11.4.2 | covered | EXTERNAL 5.1.2–5.1.4 |  |
| 11.4.3 | divergent | EXTERNAL 5.2.1–5.2.3 | E additionally requires Idempotency-Key for workflow actions. |
| 11.4.4 | covered | EXTERNAL 5.2.4–5.2.7 |  |
| 11.4.5 | covered | EXTERNAL 5.3.2–5.3.3 |  |
| 11.5.1 | covered | RUNTIME 4.1.3 |  |
| 11.5.2 | covered | EXTERNAL 6.1.1–6.1.3 |  |
| 11.5.3 | covered | EXTERNAL 6.2.1–6.2.2, 6.3.1 |  |
| 11.5.4 | covered | EXTERNAL 6.4.1–6.4.2 |  |
| 11.5.5 | added | EXTERNAL 6.4.4 |  |
| 11.5.6 | covered | EXTERNAL 6.3.3–6.3.4 |  |
| 11.5.7 | covered | EXTERNAL 6.2.6 |  |
| 11.5.8 | covered | EXTERNAL 6.2.3–6.2.5 |  |
| 11.6.1 | covered | HTTP 11.1.1–11.1.2 |  |
| 11.6.2 | added | HTTP 11.1.5–11.1.6 |  |
| 11.6.3 | added | HTTP 11.1.3–11.1.4, 11.1.8, 4.1.4 |  |
| 11.6.4 | covered | HTTP 2.1–2.4, 3.2.4 |  |
| 11.6.5 | added | HTTP 7.2.3–7.2.4, 5.3.1, 11.1.7 |  |
| 11.6.6 | covered | HTTP 2.1.1–2.1.2 |  |
| 11.7.1 | covered | HTTP 11.2.1–11.2.2 |  |
| 11.7.2 | covered | HTTP 11.2.3–11.2.4, 3.1.3–3.1.4 |  |
| 11.7.3 | added | HTTP 11.2.7–11.2.8 |  |
| 11.7.4 | added | HTTP 11.2.5–11.2.6, 11.2.9–11.2.10 |  |

### Chapter 12: Presentation and interaction contract

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 12.1.1 | covered | SYS 6.1.1 |  |
| 12.1.2 | added | SYS 6.5.1–6.5.3, 6.5.7 |  |
| 12.1.3 | added | SYS 6.4.1–6.4.4, 6.4.7; HTTP 7.1.1 |  |
| 12.2.1 | added | SYS 7.1.1, 7.1.3 |  |
| 12.2.2 | covered | SYS 7.3.1 |  |
| 12.2.3 | added | HTTP 8.2.2; SYS 7.3.4 |  |
| 12.3.1 | added | SYS 12.5.6 |  |
| 12.3.2 | added | SYS 12.5.7–12.5.8 |  |
| 12.3.3 | added | DOMAIN 2.1.2–2.1.3 |  |
| 12.4.1 | added | SYS 12.7.1 |  |
| 12.4.2 | added | SYS 12.7.2–12.7.3 |  |
| 12.4.3 | added | SYS 12.7.4–12.7.6 |  |
| 12.5.1 | added | SYS 12.3.9 |  |
| 12.5.2 | added | SYS 12.3.10 |  |
| 12.5.3 | added | SYS 12.3.11 |  |

### Chapter 13: Runtime and configuration contract

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 13.1.1 | covered | RUNTIME 2.1.1 |  |
| 13.1.2 | covered | RUNTIME 2.2.1, 3.1.1 |  |
| 13.1.3 | added | RUNTIME 3.1.1–3.1.4, 3.3.1–3.3.4, 3.4.1 | Migration gating added as R 3.4.1. |
| 13.1.4 | added | RUNTIME 5.2.4 |  |
| 13.2.1 | divergent | RUNTIME 4.1.3 | R is a superset: it adds HTTP_ADDR, BUILD_VERSION, LOG_LEVEL, HTTP_METRICS_*, CIVICWORKS_CALLBACK_BASE_URL, and BENCHMARK_RUN_ID, each with an activation point. |
| 13.2.2 | covered | RUNTIME 4.1.1, 4.2.1–4.2.2, 7.2.1 | A work order may instantiate failed readiness by terminating startup before the listener opens. |
| 13.2.3 | covered | EXTERNAL 1.1.1–1.1.2; RUNTIME 6.3.1 |  |
| 13.3.1 | covered | RUNTIME 5.1.1–5.1.2, 2.1.2(e) |  |
| 13.3.2 | covered | RUNTIME 5.1.3 |  |
| 13.3.3 | added | RUNTIME 5.3.1–5.3.2, 5.3.4; DOMAIN §13 |  |
| 13.4.1 | covered | RUNTIME 6.1.1, 6.1.3 |  |
| 13.4.2 | covered | RUNTIME 6.2.1–6.2.2 |  |
| 13.4.3 | covered | RUNTIME 6.2.3–6.2.4 |  |
| 13.5.1 | added | RUNTIME 2.1.5 |  |
| 13.5.2 | added | RUNTIME 2.1.6 |  |

### Chapter 14: Observable acceptance and regression surfaces

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 14.1.1 | informative | RUNTIME 8.2.3; functional provisions | Every listed outcome is owned by a functional provision. |
| 14.2.1 | added | RUNTIME 8.2.1 |  |
| 14.2.2 | covered | SYS 4.2.3–4.2.6 |  |
| 14.2.3 | added | RUNTIME 8.2.2 |  |
| 14.2.4 | added | RUNTIME 8.2.3 |  |
| 14.3.1 | added | RUNTIME 8.1.1 |  |
| 14.3.2 | added | RUNTIME 8.1.2–8.1.3 |  |

### Chapter 15: Appendices

| Draft clause | Status | Contract provisions | Note |
| --- | --- | --- | --- |
| 15.1.1 | added | DOMAIN 2.1.1, 2.1.5 | Language vocabulary row and public vocabulary summary added. |
| 15.2.1 | added | DOMAIN 2.1.1, 2.2.1, 2.3.1, 13.1.1 | District display names added. |
| 15.2.2 | added | DOMAIN 13.1.2–13.1.6, 13.1.8 |  |
| 15.2.3 | added | DOMAIN 13.1.9 |  |
| 15.3.1 | covered | EXTERNAL 2.2.4 |  |
| 15.3.2 | added | EXTERNAL 2.2.1–2.2.3, 2.2.5 |  |
| 15.4.1 | added | DOMAIN 11.2.1–11.2.2, 13.1.7 | Initial English content added. |
