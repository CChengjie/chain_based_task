#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

# Run each behavioral evaluator in its own process group. Evaluators start
# product and mock children; killing only the Node parent can leave those
# children listening on the next evaluator's ports.
run_behavior_script() {
  local script_status=0
  if command -v setsid >/dev/null 2>&1; then
    setsid node "$@" &
  else
    node "$@" &
  fi
  local runner_pid=$!
  wait "$runner_pid" || script_status=$?
  if command -v setsid >/dev/null 2>&1; then
    kill -- "-$runner_pid" 2>/dev/null || true
  else
    # macOS does not ship setsid; recursively reap descendants there.
    local child
    for child in $(pgrep -P "$runner_pid" 2>/dev/null || true); do
      pkill -TERM -P "$child" 2>/dev/null || true
      kill "$child" 2>/dev/null || true
    done
  fi
  wait "$runner_pid" 2>/dev/null || true
  return "$script_status"
}

while IFS= read -r module; do
  module_dir="$(dirname "$module")"
  echo "==> go test $module_dir"
  (cd "$module_dir" && go test ./...)
done < <(find compressed-chains -path '*/B/customer-system/go.mod' -o -path '*/ref-answer/customer-system/go.mod' | sort)

while IFS= read -r compose_file; do
  echo "==> compose config $compose_file"
  if [[ "$compose_file" == *"/runtime/docker-compose.yml" ]]; then
    CANDIDATE_ROOT="$(cd "$(dirname "$compose_file")/../customer-system" && pwd)" \
      docker compose -f "$compose_file" config --quiet
  else
    docker compose -f "$compose_file" config --quiet
  fi
done < <(find compressed-chains external-customer-mock -name 'docker-compose.yml' -type f | sort)

while IFS= read -r script; do
  echo "==> node syntax $script"
  node --check "$script"
done < <(find compressed-chains -path '*/evaluation/run-*.mjs' -type f | sort)

if [[ "${RUN_BEHAVIOR:-0}" == "1" ]]; then
  run_behavior_script compressed-chains/03_DATA-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/04_CMP-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/04_CMP-CUMULATIVE/evaluation/run-external-integration.mjs
  run_behavior_script compressed-chains/04_CMP-CUMULATIVE/evaluation/run-ui-playwright.mjs
  run_behavior_script compressed-chains/05_AUT-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/05_AUT-CUMULATIVE/evaluation/run-external-integration.mjs
  run_behavior_script compressed-chains/05_AUT-CUMULATIVE/evaluation/run-ui-playwright.mjs
  run_behavior_script compressed-chains/06_FED-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/07_RPT-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/07_RPT-CUMULATIVE/evaluation/run-external-integration.mjs
  run_behavior_script compressed-chains/07_RPT-CUMULATIVE/evaluation/run-ui-playwright.mjs
  run_behavior_script compressed-chains/08_WEB-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/08_WEB-CUMULATIVE/evaluation/run-ui-playwright.mjs
  run_behavior_script compressed-chains/09_C311-CUMULATIVE/evaluation/run-playwright.mjs
  C311_APP_PORT=21941 C311_MOCK_PORT=21942 run_behavior_script compressed-chains/09_C311-CUMULATIVE/evaluation/run-external-integration.mjs
  run_behavior_script compressed-chains/09_C311-CUMULATIVE/evaluation/run-ui-playwright.mjs
  run_behavior_script compressed-chains/10_OPS-CUMULATIVE/evaluation/run-playwright.mjs
  OPS_APP_PORT=22931 OPS_MOCK_PORT=22932 run_behavior_script compressed-chains/10_OPS-CUMULATIVE/evaluation/run-external-integration.mjs
  run_behavior_script compressed-chains/11_FIN-CUMULATIVE/evaluation/run-playwright.mjs
  run_behavior_script compressed-chains/11_FIN-CUMULATIVE/evaluation/run-external-integration.mjs
  run_behavior_script compressed-chains/02_SYS-CUMULATIVE/evaluation/run-unified.mjs B
  CHAIN_EVAL_PORT=19921 run_behavior_script compressed-chains/02_SYS-CUMULATIVE/evaluation/run-unified.mjs ref-answer
fi
