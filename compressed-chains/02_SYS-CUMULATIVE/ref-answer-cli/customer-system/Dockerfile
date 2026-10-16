FROM golang:1.23-alpine AS build
ARG BUILD_VERSION=city311-development
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY cmd ./cmd
COPY migrations ./migrations
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.buildVersion=${BUILD_VERSION}" -o /out/city311 ./cmd/app

FROM alpine:3.20
COPY --from=build /out/city311 /usr/local/bin/city311
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/city311"]
