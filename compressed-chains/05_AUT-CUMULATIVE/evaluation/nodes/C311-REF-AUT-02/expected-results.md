# AUT-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| AUT02-WF-01 | Workflow behavior is gated by explicit activation; later deactivation stops its effects. | Inactive workflow changes a request or active workflow never executes. |
| AUT02-WF-02 | Authorized designer sees all 7.3.4 fields; history persists after deactivation and app-only restart. | Required execution evidence missing, history erased, or unauthorized access succeeds. |

Source does not prescribe graph-editing UX, workflow DSL, execution endpoint, or error codes. A lower-level graph parser/session test is `PREREQUISITE`, not a customer score. Conditional actions are `MAY`. Include behaviors in `Customer-system integrations`; persistence in `Runtime and preservation`.
