#!/bin/sh
set -eu
# Optional SYS_TEST_DATABASE_URL and TEST_DOCKER_NETWORK enable isolated SQL tests.
docker run --rm --name data-cli-1022134602-product-tests \
  --network "${TEST_DOCKER_NETWORK:-bridge}" \
  -e SYS_TEST_DATABASE_URL \
  -v data-cli-1022134602-go-mod:/go/pkg/mod \
  -v data-cli-1022134602-go-cache:/root/.cache/go-build \
  -v "$PWD:/src" -w /src golang:1.23-alpine go test ./...
