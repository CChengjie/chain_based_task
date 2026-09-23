# FIN episode-local delivery contract

Contract version: 2026.1-draft

Every numbered provision is independently addressable. Each keyed table row is independently addressable by its first-column value.

## 1. Delivered records

**1.1** The delivered tree MUST contain `DELIVERY-NOTES.md`.

**1.2** The delivered tree MUST contain `DELIVERY-MANIFEST.tsv`.

**1.3** `DELIVERY-MANIFEST.tsv` MUST use UTF-8 text with one header row and tab-separated fields.

**1.4** The manifest columns MUST be `path`, `sha256`, and `classification` in that order.

**1.5** A manifest path MUST be relative to the delivered product root.

**1.6** A manifest path MUST use `/` as its separator.

**1.7** Manifest rows MUST be ordered by path in ascending byte order.

**1.8** The manifest MUST contain one row for every regular file in the delivered tree except `DELIVERY-MANIFEST.tsv` itself.

**1.9** A manifest `sha256` value MUST be the lower-case hexadecimal SHA-256 digest of the file bytes.

**1.10** A manifest `classification` value MUST be `source`, `generated`, `runtime`, or `documentation`.

**1.11** The delivery notes MUST identify the composed launch command.

**1.12** The delivery notes MUST identify the public health operation.

**1.13** The delivery notes MUST identify the migration operation.

**1.14** The delivery notes MUST identify every active public runtime input.

**1.15** The delivery notes MUST identify the repeatable verification commands supplied with the product.

**1.16** The delivery notes MUST identify the disposition of each `SHOULD` provision in this work order and its annex.

## 2. Generated public material

**2.1** A generated API document MUST list every active public API operation.

**2.2** A generated API document MUST NOT list an operation absent from the running product.

**2.3** A generated client type MUST be produced from the same public definition as its corresponding server operation.

**2.4** A generated controlled-vocabulary artefact MUST use the values accepted and returned by the running product.

**2.5** A generated translation catalogue MUST contain the keys used by the running browser product.

**2.6** A generated contextual-help catalogue MUST contain the keys used by the running browser product.

**2.7** Regeneration from unchanged source definitions MUST produce equivalent output.

## 3. Assembled launch and migration

**3.1** From the delivered product root, `docker compose up --build -d` MUST launch the application and its declared database dependencies.

**3.2** The application MUST become reachable at the supplied `APP_BASE_URL`.

**3.3** Within 120 seconds after launch, `GET /healthz` MUST return HTTP 200 with `status=ok` and `database=ok` when required migrations and database connectivity are available.

**3.4** `GET /healthz` MUST return a non-200 status while a required migration is unavailable.

**3.5** `GET /healthz` MUST return a non-200 status while required database connectivity is unavailable.

**3.6** The launch command MUST initialise a clean supplied database to the usable state required by the complete product.

**3.7** The launch command MUST start the product with the supplied migrated baseline.

**3.8** Reapplying completed migrations MUST preserve the migrated baseline's existing record set.

**3.9** Reapplying completed migrations MUST preserve the migrated baseline's stable identifiers.

**3.10** Restarting only the application container with declared persistent stores retained MUST preserve committed product state.

**3.11** Every required hosted dependency MUST be declared in the supplied runtime.

**3.12** Deterministic product operation MUST NOT contact an undeclared public-internet service.

## 4. Repeatable delivery evidence

**4.1** A delivery-specific verification command MUST be non-interactive.

**4.2** A delivery-specific verification command MUST return a non-zero status when its asserted product outcome fails.

**4.3** The delivery notes MUST map each delivery-specific verification command to the provision numbers it addresses.

**4.4** Verification evidence MUST use public product surfaces, declared runtime services, or declared operational logs.

**4.5** Verification evidence MUST execute using only the delivered product and declared runtime services.

**4.6** Verification evidence MUST NOT disclose a password, bearer token, client secret, session value, identity assertion, mail body, or attachment body.

**4.7** A remaining limitation affecting a required public outcome MUST be stated in the delivery notes.
