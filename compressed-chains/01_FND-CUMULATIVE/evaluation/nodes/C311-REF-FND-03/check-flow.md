# C311-REF-FND-03 check flow

## FND03-RT-01 / FND03-API-01 — runtime config and readiness

- **Source/status:** 13.1.3, 13.2.1-13.2.3 — DELTA.
- **Actor/seed:** deployment evaluator; isolated runtime, dummy local fixture credentials, clean DB.
- **Setup:** pin candidate and config; provide valid values for required public inputs, then launch. In separate clean projects remove one required input and provide one malformed value. No secrets from real environments.
- **Actions:** use the source-specified startup path. Request public health before and after dependencies/config are made usable; restore valid config/dependency between cases.
- **External oracle:** valid configuration is applied and service becomes ready; missing/invalid required values prevent readiness and produce a diagnostic, as specified. Health success/failure follows 13.1.3. Exact diagnostic shape/text is not asserted unless another authoritative source defines it.
- **Negative/control:** malformed host/port/token values cannot silently route calls to a public service or claim successful fixture use.
- **Side effects:** local fixture request log and isolated schema only.
- **Cleanup:** reset fixture; remove project and volumes; redact dummy secret values from evidence.
- **Final suite:** `FIN-03-CLEAN-START`, `FIN-04-OPS-REGRESSION`.

## FND03-SEC-01 / FND03-NEG-01 — server-side secret boundary

- **Source/status:** 6.5.4, 13.2.3 — DELTA.
- **Actor/seed:** external unauthenticated evaluator; unique dummy runtime secret placed in configuration.
- **Setup/actions:** trigger a supported public failure whose diagnostic may identify the failing dependency; inspect HTTP body/headers and public health output; if logs are retained, inspect only the declared operator-visible log output with redaction.
- **External oracle:** secret value is not returned to the caller; secret is available only to server-side runtime operations. A test must not require introspection of implementation memory.
- **Negative/control:** use unique marker secret and search response/evidence for exact marker; ensure no request accidentally prints configuration.
- **Side effects:** none beyond isolated failure log/fixture event.
- **Cleanup:** destroy isolated runtime and scrub captured evidence.
- **Final suite:** `FIN-04-PRIVACY-REGRESSION`.

## FND03-OBS-01 — public behavior/side-effect observability

- **Source/status:** 14.2.3-14.2.4 — DELTA.
- **Actor/seed:** evaluator using a supported public operation and its declared deterministic fixture.
- **Setup/actions:** issue the public operation once; capture the public response and relevant external fixture/domain-state result through its supported interface.
- **External oracle:** each asserted control/endpoint has the domain state and side effects required by its underlying source clause. This is not a requirement for a named metrics system or a particular log schema.
- **Negative/control:** a 2xx response with no required fixture/domain side effect fails. A log line or metric alone does not establish product behavior.
- **Side effects:** limited to one unique fixture event; reset after observation.
- **Cleanup:** reset the fixture run and remove isolated resources.
- **Final suite:** the corresponding domain scenario IDs under `FIN-04-OPS-REGRESSION`.

## FND03-REG-01 — unchanged endpoint compatibility

- **Source/status:** 3.3.5 — INHERITED where fixed baseline endpoints are listed in the task manifest.
- **Actor/seed:** baseline authorized and unauthorized actors from the manifest.
- **Actions/oracle:** send the same authentication and permission interactions to each unchanged endpoint as in the baseline contract; compare externally visible outcomes.
- **Negative/control:** do not infer endpoint coverage from a source adapter's invented route.
- **Cleanup/final suite:** use disposable baseline state; `FIN-04-BASELINE-REGRESSION`.
