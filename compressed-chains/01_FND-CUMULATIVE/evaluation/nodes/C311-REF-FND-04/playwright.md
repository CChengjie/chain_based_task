# C311-REF-FND-04 Playwright plan

## UI Playwright

**N/A for migration/store primitives in this node.** A browser cannot establish database migration idempotence or rollback by itself. When a domain UI later performs a versioned update, that UI journey is tested in its owning node and reused for final regression.

## Playwright APIRequestContext

- `FND04-REV-01`: use the source-defined versioned public resource API. Two independent contexts read the same version; the first updates successfully; the second submits the stale version. Assert HTTP 409, `VERSION_CONFLICT`, current version, and unchanged committed first update, as required by 10.7.2.
- `FND04-TX-01`: only exercise atomicity through a real source-defined multi-effect domain operation (e.g. applicable batch operation after it exists); observe public record and audit/fixture effects. Do not use adapter-only `/api/v1/store/transaction` routes.
- Migration outcomes are observed through the public app and available supported resource reads after runtime migration; no private migration route is assumed.

## Runtime harness

Use separate disposable copies of the fixed baseline database for clean-start, first migration, repeated migration, failure/recovery, and restart. Compare stable public identifiers and supported domain reads before/after. Any SQL-level snapshot is supplementary and limited to checking exact preservation where no supported public read surface exists.

Execution note (2026-09-16): the staged evaluator only checks a custom transaction route and does not execute `FND04-REV-01`; its adapter score is therefore incomplete until a source-defined versioned resource is tested with two independent Playwright contexts.
