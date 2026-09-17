#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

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
  node compressed-chains/03_DATA-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/04_CMP-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/04_CMP-CUMULATIVE/evaluation/run-external-integration.mjs
  node compressed-chains/04_CMP-CUMULATIVE/evaluation/run-ui-playwright.mjs
  node compressed-chains/05_AUT-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/05_AUT-CUMULATIVE/evaluation/run-external-integration.mjs
  node compressed-chains/05_AUT-CUMULATIVE/evaluation/run-ui-playwright.mjs
  node compressed-chains/06_FED-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/07_RPT-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/07_RPT-CUMULATIVE/evaluation/run-external-integration.mjs
  node compressed-chains/07_RPT-CUMULATIVE/evaluation/run-ui-playwright.mjs
  node compressed-chains/08_WEB-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/08_WEB-CUMULATIVE/evaluation/run-ui-playwright.mjs
  node compressed-chains/09_C311-CUMULATIVE/evaluation/run-playwright.mjs
  C311_APP_PORT=21941 C311_MOCK_PORT=21942 node compressed-chains/09_C311-CUMULATIVE/evaluation/run-external-integration.mjs
  node compressed-chains/09_C311-CUMULATIVE/evaluation/run-ui-playwright.mjs
  node compressed-chains/10_OPS-CUMULATIVE/evaluation/run-playwright.mjs
  OPS_APP_PORT=22931 OPS_MOCK_PORT=22932 node compressed-chains/10_OPS-CUMULATIVE/evaluation/run-external-integration.mjs
  node compressed-chains/11_FIN-CUMULATIVE/evaluation/run-playwright.mjs
  node compressed-chains/11_FIN-CUMULATIVE/evaluation/run-external-integration.mjs
  node compressed-chains/02_SYS-CUMULATIVE/evaluation/run-unified.mjs B
  CHAIN_EVAL_PORT=19921 node compressed-chains/02_SYS-CUMULATIVE/evaluation/run-unified.mjs ref-answer
fi
