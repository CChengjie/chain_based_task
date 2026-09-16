FROM golang:1.22-alpine AS build
WORKDIR /src
COPY go.mod ./
COPY cmd ./cmd
RUN go build -o /out/customer-mock ./cmd/mock
FROM alpine:3.20
COPY --from=build /out/customer-mock /usr/local/bin/customer-mock
VOLUME /data
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/customer-mock"]
