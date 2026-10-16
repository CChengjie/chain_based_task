# Foundation probe calibration

The probe was run against a source-built isolated reference deployment and a
separate temporary source copy containing two deliberate faults:

1. Every startup replaces the identifiers of already-provisioned accounts.
2. SIGTERM closes HTTP connections immediately instead of calling Shutdown.

The temporary copy's files are identified in negative-source-sha256.json. The
real reference and B were not changed to create these variants. images.json
records the measured Docker image IDs.

- Positive persistence, recovery and shutdown runs passed all twelve checks.
- The identity replacement variant failed both restart/recreate record hash
  preservation checks while retaining schema and public content.
- The immediate-close variant failed in-flight completion, while still satisfying
  the exit deadline and rejecting new connections.

The PostgreSQL probe discovers base tables and hashes actual rows containing a
public account ID and a committed random display name. It does not assert table
names, column names or a JSONB shape. Readable synthetic relational, differently
named and nested-JSON layouts are covered by unit tests. This is not evidence
that an entirely independent second implementation passed the whole work-order.
Opaque/encrypted layouts without a discoverable row produce a probe error and an
explicit gap. Initial unobservable data is distinguished from a record lost after
restart: the latter is a product failure.

The shutdown probe holds an evaluator-controlled table lock, sends a complete
request to the real language preference endpoint, and observes a PostgreSQL lock
wait before SIGTERM. It tests both releasing the lock for graceful completion and
retaining it while observing the ten-second total exit deadline. No test-only
product endpoint is used.

These checks prove persistence of the observed committed account record. They do
not independently prove preservation of every provisioned directory/content row,
all possible concurrent traffic, or outbound connection restrictions. Those need
separate observations before their Contracts can become active.
