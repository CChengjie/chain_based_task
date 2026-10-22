# Interrupted frozen calibration

This batch was safely interrupted with SIGINT at the parent task's request. Shutdown and packet-capture observation fixes require a new full evaluator snapshot. Completed receipts are retained against the old frozen snapshot; they cannot certify a changed evaluator.

The interrupted variant is `history-discards-older-payload` and has `INFRA_ERROR`, not a detected product fault. Its finally block completed Docker Compose volume/container cleanup and network removal. A separate inventory found no remaining containers, networks or volumes for either interrupted batch. See `interruption.json` and the per-variant cleanup logs. The batch must be rerun into a new directory after the next final freeze.
