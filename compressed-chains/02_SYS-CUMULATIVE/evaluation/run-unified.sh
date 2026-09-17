#!/usr/bin/env bash
set -Eeuo pipefail
candidate="${1:?usage: run-unified.sh B|ref-answer}"
case "$candidate" in
  B|ref-answer) ;;
  *) echo "usage: run-unified.sh B|ref-answer" >&2; exit 2 ;;
esac
node "$(dirname "${BASH_SOURCE[0]}")/run-unified.mjs" "$candidate"
