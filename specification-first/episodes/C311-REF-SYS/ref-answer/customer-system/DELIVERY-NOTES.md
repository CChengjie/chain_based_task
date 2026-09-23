# City311 people, access, and administration delivery notes

The declaration below is the machine-readable delivery record for the consolidated SYS episode.

```yaml
launch_command: docker compose --env-file ../../runtime/compose.env up --build -d
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - APP_BASE_URL
  - HTTP_ADDR
  - DATABASE_URL
  - LOG_LEVEL
  - HTTP_METRICS
  - HTTP_METRICS_NAME
  - HTTP_METRICS_USERNAME
  - HTTP_METRICS_PASSWORD
  - SESSION_SECRET
  - SEED_STAFF_PASSWORD
  - MAIL_SMTP_ADDR
  - MAIL_SMTP_USERNAME
  - MAIL_SMTP_PASSWORD
  - MAIL_SENDER
  - OIDC_ISSUER_URL
  - OIDC_CLIENT_ID
  - OIDC_CLIENT_SECRET
  - SAML_METADATA_URL
  - SAML_ENTITY_ID
test_command: make test
seed_accounts:
  - login_identifier: streets.agent
    roles: [service_agent]
  - login_identifier: sanitation.agent
    roles: [service_agent]
  - login_identifier: streets.supervisor
    roles: [supervisor]
  - login_identifier: publicworks.manager
    roles: [department_manager]
  - login_identifier: platform.admin
    roles: [platform_administrator]
  - login_identifier: workflow.designer
    roles: [workflow_designer]
  - login_identifier: rosa.alvarez
    roles: [constituent]
  - login_identifier: linh.tran
    roles: [constituent]
provision_evidence:
  - provisions: ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10", "2.11", "2.12", "2.13"]
    evidence: Dockerfile; server/app/server.go; server/app/logger.go; server/app/metrics.go
  - provisions: ["3.1", "3.2", "3.3", "3.4", "3.5", "4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "5.1", "5.2", "5.3", "5.4"]
    evidence: docker-compose.yml; mail-trust.crt; server/app/config.go; server/app/server.go
  - provisions: ["6.1", "6.2", "6.3", "6.4", "6.5", "6.6", "6.7", "6.8", "6.9", "6.10", "6.11", "6.12", "6.13"]
    evidence: server/app/city_state.go; server/app/city_http.go
  - provisions: ["7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "7.7", "7.8", "7.9", "7.10", "7.11", "7.12", "7.13", "8.1", "8.2", "8.3", "8.4", "8.5", "8.6", "8.7", "8.8", "8.9", "8.10"]
    evidence: server/app/city_http.go; server/app/city_audit_attachment.go
  - provisions: ["9.1", "9.2", "9.3", "9.4", "9.5", "9.6", "9.7", "9.8", "9.9", "9.10", "9.11", "9.12", "9.13", "9.14", "10.1", "10.2", "10.3", "10.4", "10.5", "10.6", "10.7", "10.8", "10.9", "10.10", "10.11", "10.12", "10.13", "10.14", "10.15", "10.16", "10.17", "10.18", "10.19", "10.20", "10.21", "10.22", "10.23", "10.24", "10.25", "10.26", "10.27"]
    evidence: server/app/city_http.go; server/app/city_mail.go
  - provisions: ["11.1", "11.2", "11.3", "11.4", "11.5", "11.6", "11.7", "11.8", "11.9", "11.10", "11.11", "11.12", "11.13", "11.14", "11.15", "11.16", "11.17", "11.18", "11.19", "11.20", "11.21", "11.22", "11.23", "11.24", "11.25", "11.26", "11.27", "11.28", "11.29", "11.30", "11.31", "11.32"]
    evidence: server/app/city_federation.go; server/app/city_http.go
  - provisions: ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7", "12.8", "12.9", "12.10", "12.11", "12.12", "12.13"]
    evidence: server/app/city_admin.go; server/app/city_state.go
  - provisions: ["13.1", "13.2", "13.3", "13.4", "13.5", "13.6", "13.7", "13.8", "13.9", "13.10", "13.11", "13.12", "13.13", "13.14", "13.15", "13.16", "13.17", "13.18", "13.19", "13.20", "13.21", "13.22", "13.23", "13.24", "13.25", "13.26", "13.27", "13.28", "13.29", "13.30", "13.31", "13.32", "13.33", "13.34", "13.35", "13.36", "13.37", "13.38", "13.39", "13.40", "14.1", "14.2", "14.3", "14.4", "14.5", "14.6", "14.7", "14.8"]
    evidence: server/app/city_admin.go; server/app/public.go; server/app/sysdata/translation-catalogue.json
  - provisions: ["15.1", "15.2", "15.3", "15.4", "15.5", "15.6", "15.7", "15.8", "15.9", "15.10", "15.11", "15.12", "15.13", "15.14", "15.15", "15.16"]
    evidence: server/app/city_state.go; server/app/city_audit_attachment.go
  - provisions: ["16.1", "16.2", "16.3", "16.4", "16.5", "16.6", "16.7", "16.8", "16.9", "16.10", "16.11", "16.12", "16.13", "16.14", "16.15", "16.16", "16.17", "16.18", "16.19", "16.20", "16.21", "16.22", "16.23", "16.24", "16.25", "16.26", "16.27", "16.28", "16.29", "16.30", "16.31", "16.32", "16.33", "16.34", "16.35", "16.36"]
    evidence: server/app/city_mail.go; server/app/sysdata/translation-catalogue.json
  - provisions: ["17.1", "17.2", "17.3", "17.4", "17.5", "17.6", "17.7", "17.8", "17.9", "17.10", "17.11", "17.12", "17.13", "17.14", "17.15", "17.16", "17.17", "17.18", "17.19", "17.20", "18.1", "18.2", "18.3", "18.4", "18.5", "18.6", "18.7", "18.8", "18.9", "18.10", "18.11", "18.12", "18.13", "18.14", "18.15"]
    evidence: server/app/city_audit_attachment.go
  - provisions: ["19.1", "19.2", "19.3", "19.4", "19.5", "19.6", "19.7", "19.8", "19.9", "19.10", "19.11", "19.12", "19.13", "20.1", "20.2", "20.3", "20.4", "20.5", "20.6", "20.7", "20.8", "20.9", "20.10", "21.1", "21.2", "21.3", "21.4", "21.5", "21.6", "21.7", "21.8", "21.9", "21.10", "21.11", "21.12"]
    evidence: server/app/city_state.go; server/app/sysdata/city-directory.json; docker-compose.yml; DELIVERY-NOTES.md
```

`launch_command` is intended to run from the delivered `B/customer-system/` directory beside the work order's supplied `runtime/` directory. The mail trust certificate is the public certificate supplied in that runtime and is mounted read-only into the application.
