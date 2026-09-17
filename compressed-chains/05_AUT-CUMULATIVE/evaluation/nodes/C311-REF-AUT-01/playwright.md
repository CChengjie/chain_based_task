# AUT-01 Playwright plan

**Scenario AUT01-WF-01 (DELTA, conditional).** Actor: workflow designer; seed: one authorized designer and one disposable service request. Through the workflow-definition surface named in 12.2.1, configure a request-created or status-changed trigger and an observable action permitted by 7.3.2, explicitly activate it, then perform the matching public request operation. Assert the exposed execution/result and resulting request-visible state, not a registry name or script file.

If the workflow surface/action is not yet present at this node, mark the browser scenario deferred; do not invent a setup page or route. APIRequestContext may call only a documented public operation. No City311 workflow-definition endpoint is specified here.
