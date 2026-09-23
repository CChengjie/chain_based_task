# City311 server foundation delivery notes

## Declared delivery (provisions 13.2–13.9)

```yaml
launch_command: docker compose --env-file ../../runtime/compose.env up --build -d
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - APP_BASE_URL
  - HTTP_ADDR
  - DATABASE_URL
  - LOG_LEVEL
  - HTTP_METRICS
  - HTTP_METRICS_NAME
  - HTTP_METRICS_USERNAME
  - HTTP_METRICS_PASSWORD
test_command: make test
provision_evidence:
  - provisions: [1.5, 2.1, 2.2, 2.3]
    evidence: Dockerfile; server/pkg/version/version.go
  - provisions: [3.1, 3.5, 3.10, 3.11, 3.12]
    evidence: docker-compose.yml
  - provisions: [4.1, 4.2, 4.3, 4.4, 4.5]
    evidence: server/app/config.go; server/app/server_test.go TestLoadConfig
  - provisions: [5.1, 5.2, 5.3, 5.4, 5.8, 5.9, 5.10, 5.11, 5.12]
    evidence: server/app/server.go health; server/app/server_test.go TestHealthyDatabase, TestUnavailableDatabase
  - provisions: [6.1, 6.2, 6.3, 6.4]
    evidence: server/app/server.go routeNotFound; server/app/server_test.go TestTypedNotFoundAndCorrelatedLog
  - provisions: [7.1, 7.2, 7.3, 7.4, 7.5, 7.6]
    evidence: server/app/server.go ServeHTTP; server/app/logger.go
  - provisions: [8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7, 8.8, 8.9]
    evidence: server/app/metrics.go; server/app/public_test.go TestMetricLabelUsesRoutePattern
  - provisions: [9.1, 9.2, 9.3]
    evidence: server/app/server.go Run shutdown
  - provisions: [10.1, 11.1, 11.2, 11.3, 11.4, 11.5, 11.6, 11.7, 11.8, 11.9]
    evidence: server/app/store.go; server/app/public_test.go TestHealthNotReadyBeforeStorePrepared
  - provisions: [12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7, 12.18]
    evidence: server/app/catalogue.go; server/app/public.go help; server/app/public_test.go TestHelpLocalisationAndFallback
  - provisions: [12.8, 12.9, 12.10, 12.11, 12.12, 12.13]
    evidence: server/app/public.go vocabularies; server/app/public_test.go TestPublicVocabularies
  - provisions: [12.14, 12.15, 12.16, 12.17, 12.19, 12.20, 12.21, 12.22, 12.23]
    evidence: server/app/public.go selectLanguage, setLanguage; server/app/public_test.go TestLanguagePreference
```

## Launch

From the delivered tree, with the supplied runtime values, `launch_command` above starts only `postgresql` and `application` (provisions 3.1–3.4). PostgreSQL data uses the named volume `postgresql_data` (3.5).

## Health

`GET /healthz` returns HTTP 200 with `status` and `database` both `ok` once migrations and help provisioning have completed and PostgreSQL answers (5.1–5.4, 11.8). Otherwise it returns HTTP 503 `TEMPORARILY_UNAVAILABLE` (5.8–5.12).

## Migrations and provisioning

Migrations are applied automatically at application startup, so `migrations` is declared as `automatic_at_startup` (11.3). The application retries every two seconds until PostgreSQL is reachable (11.9). History is kept in `schema_migrations`, and a transaction-scoped advisory lock serialises concurrent starts. Reapplying migrations to a migrated database changes nothing (11.4).

Published help content is provisioned from the supplied translation catalogue in the same transaction, once per database (11.6). Existing rows are never replaced, so `version` and `updated_at` stay the same across restarts and container recreation (11.7).

The catalogue is compiled into the server from `server/app/catalogue/translation-catalogue.json`, an unmodified copy of `annexes/translation-catalogue.json` (12.1, 1.8).

## Configuration

`configuration_inputs` above lists the inputs the application reads and validates at startup (4.1). `BUILD_VERSION` is a build argument (2.1). The `postgresql` service uses `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD` (3.11), and `APP_PORT` publishes the application at `APP_BASE_URL` (3.12).

## Public surfaces added

- `GET /api/v1/public/help/{help_key}`: localised help (12.4–12.7)
- `GET /api/v1/public/vocabularies`: public vocabularies with localised status labels (12.8–12.13)
- `PATCH /api/v1/preferences/language`: browser-session language preference (12.19–12.23)

## Tests

`test_command` above runs `go test ./...` in `server/`. Test names in `server/app/public_test.go` cite the provisions they cover.

## Release identity

```console
docker compose --env-file ../../runtime/compose.env run --rm --no-deps application version
```
