FROM golang:1.23-alpine AS gate
WORKDIR /src
COPY gate.go .
RUN CGO_ENABLED=0 go build -o /gate gate.go
FROM alpine:3.20
RUN apk add --no-cache tcpdump
COPY --from=gate /gate /gate
ENTRYPOINT ["tcpdump"]
