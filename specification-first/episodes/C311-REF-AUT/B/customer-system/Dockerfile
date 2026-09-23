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

# Work order CMP provision 3.6 holds attachment bytes on a named volume mounted at the configured
# store path. A scratch image has no directories, and Docker initialises an empty named volume from
# the image's own content at the mount point, owner included. The directory is created here, owned
# by the runtime user, so that the volume is writable by the server (CMP 3.4, 3.5).
RUN mkdir -p /out/srv/attachments && chown -R 65532:65532 /out/srv

FROM scratch

COPY --from=build /out/corteza-server /corteza-server
COPY --from=build --chown=65532:65532 /out/srv /srv

USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/corteza-server"]
