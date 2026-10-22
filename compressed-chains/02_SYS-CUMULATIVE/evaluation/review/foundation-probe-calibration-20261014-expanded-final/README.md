# Fixed foundation probe calibration, 2026-10-14

The helper archived here is byte-identical to the runtime helper used in these
runs. Its SHA-256 and each source tree's file hashes are recorded. The source
snapshot predates subsequent legacy authorization/password-audit fixes; these
probes use canonical session/profile/content/preferences endpoints and do not
observe those later fixes. Final combined-image acceptance remains separate.

| Run | Result | Actual observations |
|---|---|---|
| initialization-gate positive | PASS, 7 checks | Existing startup relation lock; independent empty database DDL lock; ready only after release; schema and persisted account present; temporary resources removed |
| provisioned-persistence positive | PASS, 104 checks | Eight accounts, four departments, three districts, branding, five content and eight help records preserved after restart and recreation |
| shutdown positive | PASS, 5 checks | Entered preference transaction completed when unblocked; persistent block bounded; new requests refused; both exits under 10 seconds |
| early-ready negative | FAIL | Both existing and empty database no-early-health checks rejected HTTP 200 before initialization |
| reseed-content negative | FAIL | 56 row and public-state comparisons rejected replacement branding/content/help records |
| omit-migrations negative | FAIL, product_assertion | Seeded database remains operable; fresh database never healthy within the real 120-second window; three required empty-database checks absent |

`check-bindings.json` gives the exact runtime check IDs. Require the complete
expected set and true values, not an `all()` over whatever checks happened to
exist. Also require a successful probe status. The omitted-migration negative
illustrates why missing checks cannot count as success.

`sys_foundation_mutants.py` is the one-defect source generator. It refuses an
existing destination or a changed/ambiguous reference mutation anchor. Build
each generated copy in its own Compose project and PostgreSQL volume. The
omitted-migrations variant first starts the positive image on its isolated
volume, then replaces only the application image; its new-database subprobe is
therefore able to distinguish missing startup migration from existing data.
No B product, acceptance source, or original work order is modified.

Boundaries:

- The startup probe isolates initial DDL and existing-database startup, not the
  first content-seeding operation independently. The product's real PostgreSQL
  advisory-lock test separately observes the provisioning commit barrier.
- Public account names are deliberately changed before persistence observation.
  All matched rows include identity, timestamps, values and versions. Changed
  passwords and changed draft/published values are not deliberately created by
  this external probe, so §§19.10–19.11 still need separate external evidence.
- Catalog matching supports flat records and individual nested JSON records.
  Opaque/encrypted/split records and a single row spanning multiple product
  families produce an explicit probe gap rather than a product PASS.
- Shutdown uses actual database lock wait to establish request-handler entry.
  An implementation without this observable transaction requires an adapter.
- Every negative deployment and its named data volumes was removed. The positive fixture and owned external network were also removed; see
  `positive-final-cleanup.json`. No unrelated resources were removed.

A final helper revision changes failed temporary-resource cleanup to a probe
infrastructure error while retaining the false cleanup observation. The prior
calibration helper/source receipts above remain preserved. The revision's hash,
9 passing helper unit tests (including cleanup failure), and a repeated 7-check
initialization positive are recorded in `cleanup-revision.json`; see the archived
`sys_foundation_probe_cleanup_revision.py`. Gate and persistence observations are
unchanged by this classification correction.
