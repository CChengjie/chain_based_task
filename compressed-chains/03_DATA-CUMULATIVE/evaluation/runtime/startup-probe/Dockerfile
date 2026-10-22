FROM golang:1.23-alpine AS build
WORKDIR /src
COPY network-probe/gate.go ./gate.go
RUN CGO_ENABLED=0 go build -trimpath -o /gate gate.go

FROM alpine:3.20
RUN apk add --no-cache python3 strace
COPY --from=build /gate /gate
COPY startup-probe/observer.py /observer.py
CMD ["python3", "/observer.py", "/spec.json"]
