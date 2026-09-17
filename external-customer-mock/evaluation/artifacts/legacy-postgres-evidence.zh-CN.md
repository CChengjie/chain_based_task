# Legacy PostgreSQL 验证

项目 `city311-legacy-74412`：clean seed、迁移重放、仅重启 PostgreSQL。

| 场景 | 结果 |
|---|---|
| LEGACY-PG-01-clean-seed | PASS（预期 one legacy request, one user, migration 001，实际 {"before":"legacy-request-001|C311-LEGACY-0001|SUBMITTED|legacy-city311|NORMAL","users":"1","version":"001_legacy_city311"}） |
| LEGACY-PG-02-migration-replay | PASS（预期 1|1 rows after second migration，实际 "1|1"） |
| LEGACY-PG-03-restart-retention | PASS（预期 COMPLETED|HIGH，实际 "COMPLETED|HIGH"） |
