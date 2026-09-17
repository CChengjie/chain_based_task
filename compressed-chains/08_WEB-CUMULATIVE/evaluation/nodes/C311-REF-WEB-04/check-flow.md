# WEB-04 check flow

## WEB04-WF-01 — workflow authoring and execution view
- **Source/status:** 7.3.1, 7.3.3-7.3.4, 12.2.1 DELTA; 4.3/6.5 INHERITED.
- **Actor/seed:** workflow designer; isolated request and workflow; non-designer control account.
- **Actions/oracle:** create inactive workflow, trigger and verify no effect; activate and trigger; inspect each 7.3.4 history field; deactivate and confirm history remains.
- **Negative/side effects:** unauthorized user cannot manage/read restricted workflow; no effect before/after active interval. Cleanup deactivates/removes test workflow.
- **Final ref:** `Customer-system integrations`, `Authentication and role scope`.

## WEB04-WF-02 — authenticated HTTP target
- **Source/status:** 7.3.5, 11.4.1-11.4.5 DELTA.
- **Actor/seed:** authorized admin/designer; local workflow target fixture; dummy runtime credential.
- **Actions/oracle:** trigger action and observe fixture's 202/execution outcome in the workflow execution log; test missing scope, invalid client/token, outage; rotate/revoke config and inspect masked secret after saving.
- **Negative/atomicity:** fixture failure appears as response/connection failure in log and must not expose secrets. Cleanup fixture + test connection.
- **Final ref:** `Customer-system integrations`, `Reports, exports, audit and privacy`.

## WEB04-PREREQ-01 — Discovery UI
NO DIRECT SOURCE CLAUSE. No customer check; do not invent a discovery page/API.
