FROM golang:1.23-alpine AS build
WORKDIR /src
COPY go.mod ./
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o /out/c311-ref-stage ./cmd/app

FROM alpine:3.20
COPY --from=build /out/c311-ref-stage /usr/local/bin/c311-ref-stage
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/c311-ref-stage"]
