# SYS work-order-bound evaluator

`run.sh` remains the single entry point:

```sh
./evaluation/run.sh --validate-only
./evaluation/run.sh --candidate ref-answer/customer-system
./evaluation/run.sh --candidate B/customer-system
```

Run from the SYS episode root. Candidate evaluation requires Docker and Python3
with PyYAML. The evaluator launches an isolated candidate plus the supplied
Mailpit/Keycloak fixtures on a private network with allocated ports. It cleans
only its own containers/volumes/network. City certificates and realm claims are
retained; callback addresses are relocated for isolation. See uniquely numbered
`docs/evaluation-supplements/SYS-EVAL-001.md`, `002.md`, `003.md`, and `004.md`.

The gate checks the current work-order SHA, all 417 source locators, executable
case IDs independently of registries, annex bindings, DAG structure, reciprocal
links, registry fingerprints, ledger consistency and supplemental-index existence.
Any changed work order/registry requires review and regeneration with
`python3 evaluation/tools/build_coverage_plan.py`. Generation does not certify coverage.

`coverage-plan.md` lists every obligation's case, comparison type, source and
specific remaining gap. JSON and `contract-dag.json` contain the corresponding
machine-readable graph. Structural parent/child links do not transfer proof.
`tested` is a complete-coverage declaration; `partial` is limited executable
coverage; `planned` has no assertion; `blocked_by_fixture` names an absent control
or observation. Raw old `deferred` case metadata is retained for audit, while the
assessment distinguishes scoped evidence from a precise fixture blocker.
`documented_context` is a definition or structural introduction, never a product pass.

Reports keep declarations separate from pass/fail/blocked execution. An expanded
reference can fail a stricter correct case: do not weaken a contract to force a
pass. No full SYS score or 100-point claim is emitted. `--base-url` examines an
already isolated deployment; operations needing Docker or City fixtures are
blocked in that mode. `--report PATH` selects an output, otherwise ignored
`evaluation/evidence/` is used.

Checks include account boundaries, language precedence, role matrices, publication
and rollback, CSV byte/field/order rules, actual reset messages, SMTP acceptance
and outage/recovery, OIDC and signed SAML, seed state and password persistence,
startup configuration, metrics/log secrecy, and database recovery. Exact expiry,
all role revocation/scope changes, arbitrary network egress, hostile signed claim
matrices and selected SMTP response codes still require stated fixtures.


The reusable workflow is documented in `docs/workorder-evaluator-pipeline.md`.
`workflow.json` configures the shared read-only trace/report audit. Future runs
record a run ID and evaluator/source/fixture fingerprints before execution and
check for changes afterward. Historical reports are never backfilled. Candidate
content, live/transformed runtime, assertion scope and explicit execution
prerequisites still require separate evidence; the legacy runner order is retained.
