# C311-REF-FND-01 check flow

## FND01-PR-01 — declared clean launch prerequisite

- **Source/status:** 13.1.1, 13.5.2 — PREREQUISITE.
- **Actor/seed:** release evaluator; empty isolated workspace and empty database; no City311 business seed is assumed at this node.
- **Setup:** pin candidate revision, Compose/runtime versions, environment file, and network policy. Allocate unique project name, ports, and volumes. Fixture services remain local; disable public egress.
- **Actions:** from repository root, execute the exact `docker compose up --build -d` command required by 13.1.1; wait on the public application base URL and health operation specified in 13.1.2-13.1.3. Do not substitute a staged adapter URL.
- **External oracle:** app and declared database are available; health reports ready only when dependencies needed by the source contract are usable. Record command, exit status, endpoint response, and redacted service logs.
- **Negative/control:** omit a required dependency in a separate isolated run; the product must not be reported ready when a required runtime dependency is unavailable (13.1.3). This is limited to the health behavior defined by that clause.
- **Side effects:** image build and isolated containers/volumes only; no public service or customer data touched.
- **Cleanup:** stop and remove only this uniquely named project and its volumes; retain redacted logs and runtime version evidence.
- **Final suite:** `FIN-03-CLEAN-START`, `FIN-04-OPS-REGRESSION`; prerequisite evidence only, excluded from customer-feature scoring.

## FND01-PR-02 — runtime dependency declaration

- **Source/status:** 13.5.2 — PREREQUISITE.
- **Actor/seed:** release evaluator; same pinned clean candidate and isolated runtime.
- **Setup/actions:** start from the same launch command and enumerate services visible to the runtime harness; exercise readiness for each required dependency through public health/operations where defined.
- **External oracle:** every dependency required by the running product is declared and available in the supplied evaluation environment. A Compose text match alone is insufficient; observe service availability.
- **Negative/control:** withhold one required fixture in a separate run and confirm that dependent behavior is unavailable or retryable as specified, not silently simulated as success.
- **Side effects/cleanup:** isolated containers only; tear down only the assigned project.
- **Final suite:** `FIN-03-CLEAN-START`; prerequisite, not requirement coverage.

## FND01-PR-03 — evidence handover

- **Source/status:** 14.3.2 — PREREQUISITE.
- **Actor/seed:** independent evaluator; pinned candidate and its delivered run instructions.
- **Actions:** follow declared startup and health operations without developer-local state; compare observed behavior to the corresponding suite IDs.
- **External oracle:** required behavior is demonstrated through declared public product surfaces and operations. Presence of undocumented routes or code markers is not evidence.
- **Negative/control:** instructions that only work with undeclared local files/secrets do not pass reproducibility handover.
- **Side effects/cleanup:** retain command transcript and redacted result; remove isolated runtime.
- **Final suite:** `FIN-03-CLEAN-START`, `FIN-04-EVIDENCE`; prerequisite/documentation evidence only.
