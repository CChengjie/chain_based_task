# C311-REF-FND-01 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| FND01-PR-01 | The source-specified clean launch command starts the declared application and database services; the public health operation reports readiness consistently with required dependency availability. | Build/launch fails, a required service is absent, or readiness is reported while a required dependency is unavailable. |
| FND01-PR-02 | Required dependencies are both declared and usable in the isolated evaluator environment. | A required dependency is undeclared, unavailable, or replaced by an unapproved network service. |
| FND01-PR-03 | An independent evaluator can reproduce the declared startup and inspect public health/results without private developer state. | Success depends on undocumented local state/secrets or only on source markers/private adapter routes. |

## Negative cases and boundaries

- These are prerequisite checks derived from deployment/evaluation clauses, not customer-facing product capability scores.
- No direct source clause requires the chosen monorepo shape, Go/Node split, Make target names, or release identity field. Treat those as `AUTHOR-DERIVED` and do not fail source requirement coverage for their absence.
- No UI journey is defined, so no Playwright UI pass is claimed.
- Do not infer full Corteza/City311 behavior from compiling the staged runtime adapter or from a fixed build string.

## Permitted variation

Implementation language, repository layout, build system, service naming, and internal startup architecture may vary if the source-supported launch/dependency outcomes remain satisfied.

## Final suite IDs

`FIN-03-CLEAN-START`, `FIN-04-OPS-REGRESSION`, `FIN-04-EVIDENCE`. These IDs refer to prerequisite evidence only, not source-requirement coverage.
