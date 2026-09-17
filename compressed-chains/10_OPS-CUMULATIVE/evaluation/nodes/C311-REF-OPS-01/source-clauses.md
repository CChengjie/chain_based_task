# OPS-01 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 13.1.1-13.1.4 | Documented clean Compose startup, public health/readiness, migrations. | DELTA: clean operational start. |
| 13.2.1-13.2.3 | Runtime inputs are read/applied; malformed required inputs block readiness; fixture addresses/secrets come from runtime config. | DELTA where provisioning supplies config; exact fixture contracts remain separate. |
| 3.4.1(a)-(b), 13.3.3(a)-(b) | Each run starts from the public seed; seed application installs the §15.2 dataset once and is idempotent on rerun; product behavior derives from that seed and actions in that run. | DELTA. |
| 15.1.1 | Controlled vocabularies use the specified values. | DELTA for seeded vocabulary and externally visible selections. |
| 15.2.1(a)-(b), Tables 15.2.1-A and 15.2.1-B | Clean seed includes the exact department/service pairs and districts listed in both normative tables. | DELTA. |
| 15.2.2 | Seed includes an active account per staff role, two constituents, requests in each required non-draft status, a saved draft, and an audit trail. | DELTA. Credentials are runtime-supplied, not invented. |
| 15.2.3 | Next request number for the specified 2026 benchmark instant is `SR-2026-00041`. | DELTA. |
| 13.4.1-13.4.3 | Supplied `BENCHMARK_NOW` drives scheduled behavior; user-visible times use America/New_York; generated identifiers remain unique/stable; request numbers start at the seeded next value and are assigned transactionally under concurrent submissions. | INHERITED regression: scheduling is owned by AUT-03 and request-ID/number behavior by C311-02; OPS-01 checks only the seed's §15.2.3 starting-value consequence, not an additional feature score. |
| 14.1.1 / 14.2.3-14.2.4 | Evaluation can observe seed effects through public product/API/declared evidence surfaces. | INHERITED acceptance method. |

Provisioning internals/seed command layout are not source requirements. Score externally visible seeded records and exact values, not a particular loader implementation.
