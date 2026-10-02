---
name: workorder-evaluator
description: Build or audit evaluators bound to work orders, Contract DAGs, boundary cases and coverage evidence. Use for benchmark requirement-to-test traceability or partial-coverage expansion; not for unrelated product implementation or generic unit testing.
---

# Workorder evaluator

Create a reviewable requirement-to-assertion-to-case chain, then validate it against the actual current sources and candidate runs. This repository skill supports new nodes and existing evaluator audits.

Read [the maintained workflow](../../../docs/workorder-evaluator-pipeline.md). Use the linked templates only when needed. Locate the repository root; paths in this skill are relative to it, not to the caller's current directory.

## Execute within the requested scope

- Resolve the exact task package, main/inherited work orders, annexes, reference/B and customer-constraint applicability. Never substitute another chain's B or carry stripped customer constraints into a functional task.
- Pin sources; independently review numbered, unnumbered, multiline, table and annex obligations. A shared parser agreeing with its own generator does not certify completeness.
- Split each substantive requirement into required assertions with source spans, preconditions, observable/matcher, expected result and boundary partitions. Registry `tested` is a declaration, not semantic proof.
- Record structural DAG edges separately from execution prerequisites. Pure container clauses need no duplicate case; substantive aggregate clauses need explicit assertion-set closure. Use callable dispatch, dependency checks, fixture readiness and recovery evidence.
- Implement cases with Exact, Invariant, Normalized, Alternative or Relational contracts. Do not ignore business IDs whose cross-request equality matters. Do not require secrets in before/after values where secrecy rules forbid them.
- Expand feasible partial boundaries and needed fixtures. Preserve precise blockers. Number supplemental documents uniquely and link exact source, DAG, assertion and case IDs; distinguish spec interpretation, observation procedure and proposed business requirements.
- Keep the task's single `run.sh`. Run the trace checks and affected cases; broaden testing when changes/failures justify it. Use isolated resources, restore mutated state and wait for readiness. Product fixes depend on the user's actual scope; reference failures must remain visible.
- Calibrate with reference, B and targeted negatives. B may already implement a feature; label it nondiscriminating rather than forcing failure.
- Generate one current result from version-bound evidence; keep history separate. Report source inclusion, coverage declarations, reviewed assertion scope, execution and negative discrimination independently. A failed case does not prove every linked locator failed; later assertions may not have run.

## Reusable local checks

Use `tools/workorder-pipeline.py --config <evaluation/workflow.json> --report <report.json>` for the supported locator JSON format. It reads sources/registries/DAG/ledger and refuses stale report definitions. It does not certify semantic coverage, validate callable bodies or run Docker; retain the node's own executable validation.

For a new node, adapt `docs/templates/workorder-evaluator/workflow.example.json` and the assertion-review template. For a different DAG/source format, make an explicit adapter; do not hardcode SYS counts or silently rewrite hashes. Keep assumptions and missing execution receipts visible.

Deliver maintained code, source-linked case inventory, coverage ledger, supplemental indexes, run evidence and a concise explanation of unresolved gaps. Continue authorized independent work when one fixture or business detail is missing; do not turn routine workflow steps into approval gates.
