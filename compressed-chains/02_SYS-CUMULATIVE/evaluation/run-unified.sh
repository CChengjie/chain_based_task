#!/usr/bin/env bash
set -Eeuo pipefail
candidate="${1:?usage: run-unified.sh B/customer-system|ref-answer/customer-system}"
port="${CHAIN_EVAL_PORT:-19920}"
source_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../first-ten/task-projects/C311-REF-SYS-05/evaluation" && pwd)"
C311_REF_EVAL_PORT="$port" "$source_root/run.sh" "$(cd "$candidate" && pwd)"
