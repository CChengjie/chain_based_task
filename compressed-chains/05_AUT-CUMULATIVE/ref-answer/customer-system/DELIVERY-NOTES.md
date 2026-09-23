```yaml
launch_command: "go run ./cmd/app"
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - HTTP_ADDR
  - WORKFLOW_OAUTH_TOKEN_URL
  - WORKFLOW_API_BASE_URL
  - WORKFLOW_CLIENT_ID
  - WORKFLOW_CLIENT_SECRET
  - SCHEDULER_TICK_SECONDS
  - BENCHMARK_NOW
test_command: "node ../../evaluation/run-external-integration.mjs"
served_roots:
  - automation
action_kinds:
  - HTTP_CALL
  - SEND_MAIL
provision_evidence:
  - provisions: "3.1-3.6"
    evidence: "cmd/app/main.go validates all AUT runtime inputs before ListenAndServe."
  - provisions: "7.1-7.8"
    evidence: "cmd/app/12_aut.go exposes inactive/active workflow operations and persisted execution counters."
  - provisions: "12.1-12.7"
    evidence: "cmd/app/12_aut.go obtains client-credentials tokens with workflow.execute and calls only WORKFLOW_API_BASE_URL."
```
