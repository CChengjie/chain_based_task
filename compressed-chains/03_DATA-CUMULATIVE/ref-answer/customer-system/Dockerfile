FROM golang:1.23-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY . .
ARG BUILD_VERSION=city311-development
# FND work-order 2.1-2.3: freeze the supplied build identity in the binary.
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.buildVersion=${BUILD_VERSION}" -o /out/c311-ref-stage ./cmd/app

FROM alpine:3.20
COPY --from=build /out/c311-ref-stage /usr/local/bin/c311-ref-stage
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/c311-ref-stage"]
