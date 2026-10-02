# CMP-EVAL-001 — Compose evaluator partitions and fixture clarification

Unique index: `CMP-EVAL-001`. Type: observation procedure and specification interpretation; this document introduces no new City business rule.

Source: `specification-first/episodes/C311-REF-CMP/R/work-order.md`, frozen without textual changes at `compressed-chains/04_CMP-CUMULATIVE/R/work-order.md`. Applicable annexes: `annexes/compose-api.md` and `annexes/integration-boundary.md` of that specification-first episode. The compressed chain's old DAG did not include its local work-order file; the new copy and `behavior_sources.resolved_path` make the provenance explicit. Inherited inventory still requires independent migration.

## 1. Seeded administrator fixture

Related workorder: 4.6, 5.10 and 21.5. Related DAG nodes: `CMP-NAMESPACE-ADMIN-API`, `CMP-MODULE-ADMIN-API`. Cases: `cmp-namespace-admin-and-staff-api`, `cmp-expanded-fixture` and their dependants.

The compressed reference provisions `staff@example.test` as its seeded administrator and reads `SEED_STAFF_PASSWORD`. The old evaluator attempted an anonymous role grant and logged in with a password it never provided to startup. These were evaluator fixture mistakes, not evidence that namespace CRUD failed. Login now precedes the grant, the grant carries the login session, and the seed input is explicitly controlled. This is a compressed-chain test adapter, **not proof of workorder 21.5's complete provisioned City-account frame**. A caller override of the seed input requires a matching fixture adjustment; it is not a product conformance failure.

Missing prerequisite captures are recorded `SKIPPED`, with `BLOCKED_BY_FIXTURE` and “assertion not run”. The evaluator does not send requests with empty namespace, module, record, page or attachment identifiers after setup failure. Those assertions are not passing coverage.

## 2. Boundary partitions

| Original source | DAG nodes | New case families | Expected partitions |
| --- | --- | --- | --- |
| 6.3–6.4, 6.11–6.12 | `CMP-FIELD-FORMAT-RANGE-VALIDATION`, `CMP-RECORD-VALIDATION-ATOMICITY` | integer, numeric | Invalid number type/fraction and below/above declared range: 422 and original error code; inclusive limits: 201; invalid submission leaves initial record intact. |
| 10.4–10.19; compose-api 1.6–1.7; integration-boundary 7 | list/filter/sorting DAG nodes | page-size, filter, sort | Size 1/100 accepted; 0/101/fraction/non-number rejected according to annex; unknown sort/filter rejected; eight specified operators must actually select matching values. |
| 11.1–11.16 | page DAG nodes | page, navigation, block | Canonical fields and five supported block kinds; missing/stale expected version yields 428/409. Navigation authorization and every kind-specific configuration are not implied by route success. |
| 12.1–12.13 | chart DAG nodes | chart | Five aggregation definitions, real report operation and invalid dimension/metric rejection. Cross-role mathematics and report-time deactivation need additional assertions. |
| 13.1–13.18 | attachment DAG nodes | attachment | Empty/121-character name, unsupported media, invalid base64/classification and six files rejected; 1/120 names and all five media accepted; canonical metadata and downloaded bytes checked; parent deletion denies download. Physical byte-store cleanup and revoked-session read remain gaps. |
| 14.1–14.8; compose-api 4.13–4.16 | comment DAG nodes | comment | Bodies 1/2000 accepted, 0/2001 rejected; both classifications retained; listing ascending; PATCH/DELETE cannot alter the before/after listing. |
| 15.1–15.14 | custom-field DAG nodes | custom-field | All eight types, EN/ES/VI labels; type change rejected and original definition retained. Complete projection, filtering and audit-history preservation remain gaps. |
| 18.3–18.9; compose-api 7 | export/import DAG nodes | export, import | Exact namespace document form, definition content and record sentinel exclusion; invalid document changes no modules/pages/charts; valid definition actually installed. Full equivalent roundtrip, every stored secret and hidden storage transaction integrity remain gaps. |
| 5.15–5.18 | destructive-change and module-atomicity nodes | schema-destructive | Removing populated field or changing incompatible stored type rejected; old module and record remain readable. Positive compatible type conversion is a remaining partition. |

## 3. Append-only method outcome

Related source: 14.5; DAG `CMP-COMMENT-MODEL`; cases `cmp-expanded-comment-no-patch` and `cmp-expanded-comment-no-delete`.

The workorder fixes append-only behavior but does not fix the status of a nonexistent mutation operation. The probe accepts 404 (no route) or 405 (method rejected) as alternatives, **and independently compares the unchanged full comment listing**. No writable 2xx alternative is allowed. This alternative does not waive a fixed status on any operation where the original contract specifies one.

## 4. Coverage interpretation

A case may exercise one partition of a broad observable without fully validating that observable. Newly exercised broad contracts remain `partial`; the evaluator does not move them to `active` merely because assertions were added. `expansion-review.json` records each assertion's node and reviewed scope. Exact locator references live on the new assertions in `workorder_refs`.

A reference failure is retained. A missing setup fixture prevents dependent assertions from running. Neither a route existence check nor a source-inclusion percentage establishes 95% complete workorder coverage. Main, inherited and cited-annex denominators must be reported separately.

## 5. Actual delivery-notes parser and precedence

Related sources: current CMP 19.2, 19.4–19.11; earlier DATA 17.2. DAG nodes: `CMP-DELIVERY-NOTES-STRUCTURE`, `CMP-DELIVERY-NOTES-DECLARATIONS`. Case: `cmp-expanded-delivery-notes-schema`.

The evaluator now parses the fenced YAML as data with a safe parser, rejects absent/multiple/malformed blocks, checks exactly the current eight top-level keys, declared collection shapes, migration alternatives and every provision reference. Commands in notes are never executed by the parser. Parser source is included in the runner's case fingerprint. Five negative regression checks exercise the parser and confirm that the legacy `seed_accounts` schema cannot satisfy the current exact keys.

The original evaluator's doubly escaped regular expressions were corrected; legitimate whitespace and fenced YAML no longer fail because of incorrect regexp escaping. The earlier DATA block schema is superseded by CMP 19.2, as recorded in `evaluation/source-precedence.json`; the earlier source remains in the cumulative inventory. This does not prove the declared launch/test command works or that active configuration/provisioned-module lists exactly match runtime behavior.

The cumulative DAG records the predecessor snapshot hash that was frozen at migration time. Later whitespace-only edits to the DATA DAG do not silently rewrite that snapshot identity or transfer later DATA test results.

## 6. Served-root precedence

Related sources: inherited DATA 8.3's `compose` row and 8.4; current CMP 18.1. The previous evaluator simultaneously demanded `/api/compose` return 404 as an unserved DATA root and 200 as the newly served CMP boundary. The old `data.unserved.compose-status` and `data.unserved.compose-error` assertions have been removed from the current unserved-root input set. `system`, `automation`, `federation` and `discovery` remain tested as unserved at this snapshot. All earlier source locators remain inventoried; the scope override is explicit in `source-precedence.json`.

Earlier execution reports showing that contradictory 404 expectation are retained as historical evidence and are not rewritten as current passing reports.
