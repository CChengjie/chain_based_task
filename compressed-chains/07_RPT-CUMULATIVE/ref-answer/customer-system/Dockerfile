FROM golang:1.23-alpine AS build
ARG BUILD_VERSION=city311-development
WORKDIR /src
COPY go.mod ./
COPY . .
# FND work-order 2.1-2.3: freeze the supplied build identity in the binary.
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.buildVersion=${BUILD_VERSION}" -o /out/c311-ref-stage ./cmd/app

FROM alpine:3.20
COPY --from=build /out/c311-ref-stage /usr/local/bin/c311-ref-stage
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/c311-ref-stage"]
