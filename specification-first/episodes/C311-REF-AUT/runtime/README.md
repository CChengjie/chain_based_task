# Supplied AUT runtime values

This directory supplies development values for work order AUT, together with the City's mail service, identity provider, and workflow target. The product's root `docker-compose.yml`, delivered with the implementation, defines the deployment.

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

`identity/city311-realm.json` is the City's realm. It holds the OIDC and SAML clients City311 uses, the claim and attribute mappings the supplied system already consumes, which `B/current-system.md` describes, and the City's federated test accounts. Each federated account signs in with the password `Data-Local-Federated-2026!`.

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

## Integration-client tokens

The City's records office is an integration client. It is registered with the City's identity provider as `city311-records-office`, with the secret `aut-local-records-office-client-secret`, and is permitted the scope `crm.export` and nothing else. A token is obtained as the records office would obtain one:

```console
curl -s -u "city311-records-office:aut-local-records-office-client-secret" \
  -d 'grant_type=client_credentials&scope=crm.export' \
  'http://identity.city.example:18081/realms/city311/protocol/openid-connect/token'
```

The token's `azp` claim carries `city311-records-office` and its audience includes the `OAUTH_AUDIENCE` value in `compose.env`.

These are the records office's credentials, not the application's. The application never holds them. The accepted product register contains only `city311-crm`, so this token receives `INVALID_CLIENT` from City311 in this delivery even though the identity provider can issue it.

## Sink signatures

A sink request is signed with the `GATEWAY_SINK_SECRET` value in `compose.env`, as described in `annexes/integration-boundary.md`.

## The City's workflow target service

Some workflows call a City service that is protected by OAuth 2.0 client credentials. It is supplied as the `workflow-target` service and is reached at the `WORKFLOW_API_BASE_URL` value in `compose.env`.

It accepts `POST /api/v1/actions` and `POST /api/v1/actions/accepted` and answers HTTP 202 with an `execution_id` and `accepted_at` for a request carrying a bearer token, an `Idempotency-Key`, and the `action`, `request_id`, and `payload` envelope fixed by the work order. The response uses `request_id` as its stable execution identifier, so a retry of one logical action retains one target effect. The workflow bearer token issued by the identity provider is valid for 60 seconds. The following paths select deterministic outcomes and can be supplied directly as an `HTTP_CALL` action's `path`:

| To obtain | Send |
| --- | --- |
| HTTP 202 accepted | `/api/v1/actions` or `/api/v1/actions/accepted` |
| HTTP 401 `INVALID_CLIENT` | `/api/v1/actions/invalid-client`, or any supported path without an `Authorization` header |
| HTTP 401 `INVALID_TOKEN` | `/api/v1/actions/invalid-token` |
| HTTP 403 `INSUFFICIENT_SCOPE` | `/api/v1/actions/insufficient-scope` |
| HTTP 503 `TEMPORARILY_UNAVAILABLE` | `/api/v1/actions/outage` |

Requests the service received are readable at `http://127.0.0.1:18090/__admin/requests`. That interface belongs to the City's fixture and is not part of the delivery.
