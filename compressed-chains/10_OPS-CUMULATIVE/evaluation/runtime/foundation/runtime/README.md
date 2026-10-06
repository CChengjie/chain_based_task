# Supplied SYS runtime values

This directory supplies development values for work order SYS, together with the City's own mail service and identity provider. The product's root `docker-compose.yml`, delivered with the implementation, defines the deployment.

## The City's services

The City runs its mail service and its identity provider itself. They are started before the product, from this directory:

```console
docker compose --env-file compose.env -f city-services.yml up -d
```

Both services join the Docker network named by the `CITY_NETWORK` value in `compose.env`, and carry the network aliases `mail.city.example` and `identity.city.example`.

The identity provider is reached at one origin, `http://identity.city.example:18081`, by the application and by a browser alike. It issues that origin as its `iss` value, so a sign-in begun in a browser and completed by the application validates. The host running the browser therefore needs both names resolved to the loopback address:

```
127.0.0.1  identity.city.example
127.0.0.1  mail.city.example
```

The identity provider listens on 18081 inside the network and is published on the same port, so the origin does not change across the boundary.

`identity/city311-realm.json` is the City's realm. It holds the OIDC and SAML clients City311 uses, the claim and attribute mappings named in the work order, and the City's federated test accounts. Each federated account signs in with the password `Sys-Local-Federated-2026!`.

`mail/certs/` holds the certificate and key the mail service presents for STARTTLS. The certificate is issued for `mail.city.example` and is not signed by a public authority, so a client that verifies the chain must trust `mail/certs/mail.crt` or accept the City's certificate for this host.

## The delivery

From `B/customer-system/`, the ordinary delivery invocation is:

```console
docker compose --env-file ../../runtime/compose.env up --build -d
```

The application is expected at the `APP_BASE_URL` value in `compose.env`. The metrics endpoint uses the supplied `HTTP_METRICS_USERNAME` and `HTTP_METRICS_PASSWORD` values.

The release identity can be read without starting the HTTP service:

```console
docker compose --env-file ../../runtime/compose.env run --rm --no-deps application version
```

## Reading City mail

Mail accepted by the City's mail service is readable at `http://127.0.0.1:18025`. Its HTTP API lists captured messages:

```console
curl -s 'http://127.0.0.1:18025/api/v1/messages'
curl -s 'http://127.0.0.1:18025/api/v1/search?query=to:rosa.alvarez@resident.example'
```

This interface belongs to the City's mail service. It is not part of the delivery and no product API is expected to expose it.

## Seed credentials

Every account provisioned from `annexes/city-directory.json` is created with the `SEED_STAFF_PASSWORD` value in `compose.env` as its initial password.
