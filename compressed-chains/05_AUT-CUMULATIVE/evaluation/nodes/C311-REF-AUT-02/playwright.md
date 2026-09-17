# AUT-02 Playwright plan

**AUT02-WF-01:** As an authorized workflow designer, create a request-created workflow, save it inactive, cause the trigger, and confirm no configured effect; activate it and repeat, then deactivate and repeat. Use only the workflow definition and request surfaces named by 12.2.1 / 7.3.1. Assert activation gating and the visible domain result.

**AUT02-WF-02:** Open execution history as authorized designer and verify the source-required fields in 7.3.4; after deactivation, verify prior history remains. Attempt access as unauthorized staff and expect access denial per 4.3.3. Do not assume a particular graph editor, endpoint, execution ID format, or error code. Restart persistence is a runtime check, not a browser-only assertion.
