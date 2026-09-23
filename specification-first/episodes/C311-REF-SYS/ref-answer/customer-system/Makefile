.PHONY: build test

BUILD_VERSION ?= city311-development

build:
	mkdir -p build
	cd server && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X github.com/cortezaproject/corteza/server/pkg/version.Version=$(BUILD_VERSION)" -o ../build/corteza-server ./cmd/corteza

test:
	cd server && go test ./...
