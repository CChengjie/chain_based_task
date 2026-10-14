# Product regression evidence

The product tests run from `ref-answer/customer-system` with `go test -race -count=1 ./...`. Database tests require `DATABASE_TEST_URL`; without it they explicitly skip and are not evidence of database behavior.

For the retained runs, dedicated disposable PostgreSQL containers used fresh databases and a dedicated Docker network. The Go test process connected to that isolated PostgreSQL through `DATABASE_TEST_URL`. These PostgreSQL containers and networks were removed after the runs. No B database or evaluator database was reused.

- `fnd-reference-go-negative.log`: a temporary copy `/tmp/fnd-reference-migration-regression-negative` deliberately replaced `migrateAndProvision` with a no-op. `TestStartupMigrationAndProvisionPreserveRecords` failed because the required runtime-record migration was missing. This is a deliberately broken regression mutant, **not evidence that the original restored product failed this exact newly written test**.
- `fnd-reference-go-positive.log`: the corrected product passed the database regression suite with the race detector in a fresh isolated database.
- `fnd-help-before-fix.log`: the newly added `TestHelpUsesStoredProvisionedContent` failed on the pre-fix product. The database held previously provisioned JSON help text, but the HTTP handler returned catalogue English instead of the stored text.
- `fnd-help-after-fix.log`: after binding help responses to stored provisioned content, the complete product suite passed with the race detector (`cmd/app`, 1.087 seconds).

The database regression checks startup-created runtime tables, idempotent migration/provisioning, product ID/value preservation, help count/content/timestamps, attachment-backed translated content, and stored-help language fallback. This test suite supplements evaluator observations; it does not claim to verify every work-order MUST.
