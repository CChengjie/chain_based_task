FROM golang:1.23 AS source
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .

FROM source AS build
ARG BUILD_VERSION=city311-development
RUN CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -X main.buildVersion=${BUILD_VERSION}" -o /city311 .

FROM scratch
COPY --from=build /city311 /city311
USER 65532:65532
ENTRYPOINT ["/city311"]
