# Historical v3 calibration

The v3 whole evaluator snapshot completed three publication positives: original reference, 204 write responses, and legal history aliases. Each passed 177 initial and 3211 lifecycle assertions with successful Docker cleanup.

The parent requested a pause before fixing startup-variant log sourcing. The top-level process was interrupted after the third result and Docker cleanup were written. SIGINT interrupted temporary-source deletion, which was completed separately after verifying the remaining source matches the recorded variant hash. No owned containers, networks or volumes remain. See interruption.json.

These receipts are historical diagnostics for the v3 snapshot. They cannot certify a subsequent evaluator version. Identity calibration was not started.
