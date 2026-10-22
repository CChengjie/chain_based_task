#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if command -v go >/dev/null 2>&1; then
    exec go test -count=1 -race -v ./...
fi
# A disposable toolchain container keeps the command runnable without host Go.
exec docker run --rm -v "$PWD:/src:ro" -w /src     -e DATABASE_TEST_URL="${DATABASE_TEST_URL:-}"     golang:1.23 go test -count=1 -race -v ./...
