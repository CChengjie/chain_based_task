# OPS-01 Check Flow

1. Start an isolated clean database, declared persistent volumes, deterministic fixtures, `BENCHMARK_NOW`, and runtime-provided credential set.
2. Run the specified launch/seed path; observe health becoming ready within the source limit and verify that the run begins from the §15.2 public seed (§3.4.1(a)-(b), §13.3.3).
3. Through Playwright API and role-appropriate UI, collect all specified seed entities and controlled values; compare counts, public identifiers, request statuses, and audit presence with §15.2.
4. Run the seed/start action again without clearing the database; collect the same public observations.
5. Perform one valid request creation at the specified benchmark instant; record its returned/public request number. Verify the number uses the seeded next value and the displayed time follows America/New_York.
6. Save redacted requests, responses, fixture configuration identifier, visible values, and before/after entity summaries. Reuse the AUT-03/C311-02 13.4 regression evidence only when revision, seed, clock, and run inputs match; otherwise record the rerun as inherited regression, not a second delta score.
7. Tear down only the isolated run and its named volumes.
