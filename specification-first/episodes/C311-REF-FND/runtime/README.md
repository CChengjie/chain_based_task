# Supplied FND runtime values

This directory supplies development values for work order FND. The product's root `docker-compose.yml`, delivered with the implementation, defines the deployment.

From `B/customer-system/`, the ordinary delivery invocation is:

```console
docker compose --env-file ../../runtime/compose.env up --build -d
```

The application is expected at the `APP_BASE_URL` value in `compose.env`. The metrics endpoint uses the supplied `HTTP_METRICS_USERNAME` and `HTTP_METRICS_PASSWORD` values.

The release identity can be read without starting the HTTP service:

```console
docker compose --env-file ../../runtime/compose.env run --rm --no-deps application version
```
