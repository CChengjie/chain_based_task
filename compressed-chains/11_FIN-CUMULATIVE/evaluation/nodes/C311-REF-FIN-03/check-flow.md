# FIN-03 Check Flow

1. Pin assembled candidate revision, Compose configuration, fixture versions, benchmark clock, and seed. Run first against an empty database.
2. Start using the documented root command; assert public readiness, database readiness, and successful automatic/non-interactive migrations within §13.1 limits.
3. Execute the FIN-03 cross-component scenarios listed in `playwright.md`; assert the additional composed outcome (for example, a user action, its durable CRM state, and its required fixture side effect agree). Reuse component-level results from the owning OPS/feature nodes rather than scoring those component assertions again.
4. Restart only the application container and replay the FIN-03 persistence/integration-recovery scenarios needed to prove composed continuity. Record the scenario ID, state mode, source clause, and evidence bundle.
5. Restore the supplied migrated baseline in a separate isolated project and execute only the migration/regression assertions assigned to FIN-03; link any reused OPS-03 evidence when the commit, fixture, and run state match exactly.
6. Retain this node's runtime/deployment and cross-component evidence as a prerequisite package for FIN-04. Do not run the entire final suite here; FIN-04 owns the single assembled-candidate suite result.
7. Keep UI/API/runtime/fixture evidence separate; stop only the named isolated projects.
