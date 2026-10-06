# RPT-RUNNER-EARLY-FAILURE-011 — Startup infrastructure outcome

Unique supplement ID: **RPT-RUNNER-EARLY-FAILURE-011**. This fixes evaluator execution bookkeeping; it introduces no additional workorder requirement, DAG node, case assertion or product behavior. Scope: `compressed-chains/07_RPT-CUMULATIVE/evaluation/run.sh`.

The runner previously defined `note_failure` after deployment setup, although monotonic-clock, Compose preparation, City fixture startup and workflow-port failures called it earlier. The early call could therefore fail before retaining the intended failure category. The function now becomes available immediately after run-state initialization, before every call. Its priority, first-failure and hard-failure behavior is unchanged.

An explicitly selected diagnostic case set still has no formal score and cannot claim complete evidence. If its actual failure category is `INFRA_ERROR`, the subset annotation now preserves that status, the underlying first failure and exit 20 instead of replacing its displayed status with `DIAGNOSTIC_NOT_FULL_EVIDENCE`. Normal subset PASS, candidate-failure and hard-failure paths retain the previous diagnostic presentation and null score.

Focused regression: `evaluation/tools/test_runner_early_failure.py` executes the actual moved shell function to check an early City startup error survives a later lower-priority mismatch. It executes the actual summary transformation to verify infrastructure errors remain infrastructure errors and normal subset presentation remains unchanged. All three regressions passed; shell syntax validation passed. No deployment or complete product evaluation was run for this focused change.
