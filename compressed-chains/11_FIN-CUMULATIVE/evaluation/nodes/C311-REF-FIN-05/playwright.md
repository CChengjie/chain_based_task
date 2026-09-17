# FIN-05 Playwright Specification

No Playwright behavior can establish byte-for-byte source equivalence. FIN-05 consumes the complete behavioral suite from `final-ref-suite.md` and the FIN-04 ledger for the exact pinned reference inputs; if a reference-specific rerun is necessary, it reuses stable scenario IDs and is qualification evidence, not another candidate score. It adds no implementation-specific UI assertions. Candidate code is judged by specified public behavior and runtime contracts, not by similarity to the reference implementation.
