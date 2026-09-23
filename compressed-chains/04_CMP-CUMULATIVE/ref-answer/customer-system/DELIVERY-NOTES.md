```yaml
launch_command: "go run ./cmd/app"
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - HTTP_ADDR
  - ATTACHMENT_STORE_PATH
  - ATTACHMENT_MAX_BYTES
test_command: "node ../../evaluation/run-external-integration.mjs"
served_roots:
  - compose
provisioned_modules: []
provision_evidence:
  - provisions: "3.1-3.6"
    evidence: "cmd/app/main.go validates and creates the attachment store before ListenAndServe."
  - provisions: "7.6,13.5-13.11"
    evidence: "cmd/app/11_cmp.go validates attachment metadata before request persistence and calls the object boundary."
```
