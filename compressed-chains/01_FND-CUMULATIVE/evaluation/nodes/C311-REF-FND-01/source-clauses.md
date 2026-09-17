# C311-REF-FND-01 source clauses

## Increment

The node-plan increment is repository/workspace bootstrap: Go server module, Node workspaces, Make entry points, and reproducible source-build identity. Those implementation choices are not themselves customer requirements.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 13.1.1 | PREREQUISITE | From repository root, the specified Compose command starts the application and declared database services. | FND01-PR-01 |
| 13.5.2 | PREREQUISITE | Every required runtime dependency is declared and available in the evaluation environment. | FND01-PR-02 |
| 14.3.2 | PREREQUISITE | Delivery must demonstrate required behavior using public product surfaces and declared startup/health/migration/test operations. | FND01-PR-03 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Monorepo layout, Go/Node workspace arrangement, Make target names, and exposing a release/build identity are not specified outcomes. They receive no customer-requirement points. | FND01-AD-01 |

## Disposition

This node has no direct City311 product behavior. Keep its checks in a prerequisite lane. Do not represent a successful compile, source hash, build marker, or private adapter endpoint as evidence that a City311 requirement is satisfied. No inherited City311 behavior exists before this first greenfield node; source-level Corteza regressions are not established by the implementer specification alone.

## Final-suite membership

- FND01-PR-01..03: prerequisite evidence in the final clean-install suite; not requirement coverage or score.
- FND01-AD-01: report only; excluded from customer requirement score unless the benchmark authors separately approve it as a benchmark contract.
