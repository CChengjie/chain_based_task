# Independent persistence probe calibration

The evaluator-owned `evaluation/lib/fnd_persistence_probe.py` ran against isolated Compose projects, each removed with its volume after validation. No current evaluation project was modified.

| Candidate | Expected | Observed |
| --- | --- | --- |
| Current corrected reference, TEXT containing JSON language map | PASS | PASS |
| Alternate generated implementation, different `city311_help` table and JSONB language map | PASS | PASS |
| Reference mutation replacing existing help at every provisioning run | FAIL | FAIL |
| Reference mutation truncating help records at every migration/startup | FAIL | FAIL |

Every run restarted the application, force-recreated its container while retaining PostgreSQL, and repeated startup. Full discovered-row snapshots include record identity, contents, version, timestamps and count. Both mutants retain eight context keys, but fail contents/metadata and post-restart API binding. Original records were restored in all four runs.

The helper accepts only controlled deployment bindings; PostgreSQL object names/types/unique identities come from pg_catalog and all SQL operations are evaluator-owned. It supports unambiguous single-row-per-context TEXT, JSON encoded in TEXT, JSON and JSONB structures. Unknown/normalized/ambiguous structures produce probe_error, not a product failure. Immediate SQL edit reflection is informational: startup-loaded record caches are allowed.

This evidence covers the discovered help-record set, not all arbitrary product tables or future schema migration design. It cannot independently certify provisions 11.2 and 11.3 or all of the work order. Each result binds its probe and catalogue SHA256.
