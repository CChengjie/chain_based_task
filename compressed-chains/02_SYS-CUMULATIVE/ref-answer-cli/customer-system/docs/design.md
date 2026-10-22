# SYS implementation decisions

The existing Go HTTP service, foundation migrations and public interfaces remain. SYS adds transactional PostgreSQL JSONB aggregate storage (sys_state, migration 003). A row lock serializes concurrent SYS updates, including token consumption, version checks and mail idempotency. Session authorization reloads the account on every request. Product data is never reconstructed from runtime defaults after initial provisioning.

This simple single-deployment design favors correctness over throughput. Attachments are stored as bytes within the aggregate and bounded to 10 MiB. There is no object-storage connection, expression interpreter, template code execution, or future CivicWorks integration.

Profiles expose a projection, never the storage record. Local passwords use salted PBKDF2-HMAC-SHA256 with 120,000 iterations; opaque session, reset, link and attachment token values are stored only as SHA-256 hashes. Session cookies contain random values and are indexed server-side. Email registration is the account-entry operation specified in section 6; the work order does not supply a separate verification-confirmation interface. No additional verification workflow is invented.

Draft records use language keys EN/ES/VI. Absent translations remain absent so the EN fallback is visible. PATCH accepts that object directly or under draft; draft PATCH increments the concurrency version. Published history is append-only; rollback adds a new version based on the immediately preceding published state.

Account authority administration is available at GET /api/v1/admin/accounts, GET/PATCH /api/v1/admin/accounts/{actor_id} for platform administrators. PATCH accepts roles, department_codes, district_codes, and active. Existing sessions immediately see changes. A resident with no department assignment has no department-manager contact-export scope; administrators may export that resident if not opted out.

Identity PATCH accepts provider enabled flags and role_mappings (City role to City role). Endpoint addresses and client identifiers remain deployment inputs, avoiding an administrative SSRF path. Role mappings apply on initial federated provisioning; later logins preserve administratively maintained local authority. Account linking preserves existing local authority.

Integration rotation issues a product-managed integration credential once and stores only its hash. It does not claim to change the City's SMTP password or identity-client secret; those remain the City-controlled process-start inputs. Secret values are absent from integration reads and audit.

SMTP uses the supplied public certificate as its trust anchor, authenticates after STARTTLS, and uses a stable Message-ID. A persisted queue schedules immediate, +1s and +5s attempts. Each network attempt has a 2s deadline. Product APIs never expose message bodies from stored deliveries. Replay responses preserve the original accepted result; GET returns current progress. After SMTP returns, a transient database outage retries persistence of that result without resending from the running process. A process crash in the narrow interval between SMTP acceptance and persistence of that outcome cannot be made atomically exactly-once by ordinary SMTP; this crash window is not claimed as verified.

Audit CSV uses Go's RFC 4180 CSV writer with CRLF, and JSON objects use deterministic lexicographic member order. Audit queries accept entity_type, event_type, actor_id, from/to (or start_time/end_time), page sizes 1–100 and opaque cursor tokens. Records sort by UTC instant and event ID. Export POST may contain these filters directly or under filters.

All implementation choices above concern this delivery only. No service request, workflow execution, reporting engine, SCIM or CivicWorks feature is implied.
