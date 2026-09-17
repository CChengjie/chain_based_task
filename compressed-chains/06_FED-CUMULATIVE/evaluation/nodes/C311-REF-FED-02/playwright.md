# FED-02 Playwright plan

**UI/API: N/A for this node's federation-sync delta.** There is no source-defined user workflow or HTTP route for cross-node data sync, conflict resolution, or resumable jobs. Do not invent a peer setup wizard, sync endpoint, or conflict UI.

City311 persistence can be verified through public product operations after creating a request/draft and restarting the application (3.4.2/13.3.2), but that is not evidence of federation sync. Keep this check with C311-02/OPS-02 and include it once in the final suite.
