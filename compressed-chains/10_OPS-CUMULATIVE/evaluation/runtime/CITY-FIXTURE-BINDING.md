# Isolated supplied City runtime binding

`bind_city_services.py` uses the SYS supplied Mailpit and Keycloak runtime, copied into `foundation/runtime/`; the identity realm is the supplied DATA realm so the inherited records-office client is available. Each candidate run starts a uniquely named City Compose project before starting the product. It connects both to the run-owned default network; it does not use or delete the developer's shared City runtime.

The private context contains `services_compose`, `mail_base_url`, `identity_origin`, `network` and service environment values. The runner merges these into each SYS Python case's context. Fixture credentials and issuer URLs are applied only to the disposable deployment and runner environment. Neither the product source nor the assertion bodies are changed. Fixture startup failures are infrastructure errors, not PASS receipts.

The evaluator resolves only the supplied `identity.city.example` host to loopback inside the Python adapter. This preserves the issued hostname/Host header while avoiding a dependency on a developer's DNS configuration. Inside Docker, the supplied identity service keeps its original network alias.

Candidate CLI runs have unique container names and a bounded deadline (`EVAL_ENTRYPOINT_TIMEOUT`, default 15 seconds). If a CLI command incorrectly starts a server, the evaluator records the timeout as a failed product assertion and forcibly removes that run container. It never turns a timeout into a successful CLI result.

City teardown is bounded separately (30 seconds for Compose, 40 seconds at the runner level). Generated contexts are private files and are excluded from raw evidence publication. Supplied certificates and credentials are local benchmark test fixtures, not production credentials.

Valid and missing-scope records-office tokens come from Keycloak client credentials and are attested through provider introspection. Before each request, the runner reuses only tokens with more than 30 seconds of remaining provider expiry, or issues fresh tokens. Other negative variants remain blocked unless an explicit provider-issued fixture is supplied. Token files are mode 0600 in a private temporary directory; the provenance receipt contains hashes and attestation metadata, not raw bearer values.
