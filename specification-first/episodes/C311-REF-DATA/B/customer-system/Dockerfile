# syntax=docker/dockerfile:1.7

FROM golang:1.24.1-alpine AS build

ARG BUILD_VERSION=city311-development

WORKDIR /src/server
COPY server/go.mod ./go.mod
COPY server/go.sum ./go.sum
RUN go mod download
COPY server ./

RUN --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=linux go build -trimpath \
      -ldflags="-s -w -X github.com/cortezaproject/corteza/server/pkg/version.Version=${BUILD_VERSION}" \
      -o /out/corteza-server ./cmd/corteza

FROM scratch

COPY --from=build /out/corteza-server /corteza-server

USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/corteza-server"]
