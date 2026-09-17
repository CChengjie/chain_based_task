# FIN-03 Expected Results

- Clean and already-migrated deployments start through the documented command and reach specified health readiness.
- All applicable source-backed user journeys and domain/fixture side effects pass against the assembled runtime.
- App-only restart preserves every introduced server-saved state type; migration replay leaves baseline record set/IDs/relationships intact.
- Invalid/unauthorized/replayed/failed operations retain the source-defined no-change, generic-response, atomicity, or retry outcome.
- A staged adapter pass is insufficient; only the assembled product run counts for this node.

FIN-03 scores only its uniquely identified deployment/integration-composition assertions. OPS/feature component assertions reused here remain attributed to their owner and are not additional FIN-03 points. FIN-04 may consume the same evidence only when candidate revision, fixtures, state mode, and client match; reused evidence is never counted twice.
