# Work-order 1.1-1.4, 1.7, 1.9: source build is local to this tree and does
# not substitute a prebuilt product (satisfied for the files present here).
# Work-order 1.5: SATISFIED for this customer-system tree; the composed
# deployment obligations are tracked separately under 3.x.
# Work-order 1.6: SATISFIED at the launch call site; the supplied HTTP_ADDR is
# passed to ListenAndServe (input validation is a separate 4.x obligation).
# Work-order 1.8: NOT SATISFIED; no translation-catalogue annex is delivered.
# Work-order 2.1-2.3: SATISFIED by ARG, linker injection, and the default.
FROM golang:1.23-alpine AS build
ARG BUILD_VERSION=city311-development
WORKDIR /src
COPY go.mod ./
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.buildVersion=${BUILD_VERSION}" -o /out/c311-ref-stage ./cmd/app

FROM alpine:3.20
COPY --from=build /out/c311-ref-stage /usr/local/bin/c311-ref-stage
EXPOSE 8080
# Work-order 2.4: SATISFIED; the entry point invokes the compiled executable.
# Work-order 2.5: SATISFIED by the version subcommand and newline output.
# Work-order 2.6: /healthz must not expose identity (the current endpoint does
# not, but this is incidental because release identity is not implemented).
# Work-order 3.1-3.13: the adjacent docker-compose.yml supplies the two
# required services, named volume, runtime inputs, and APP_PORT publication.
# Work-order 13.1-13.9: DELIVERY-NOTES.md supplies the required YAML evidence.
ENTRYPOINT ["/usr/local/bin/c311-ref-stage"]
