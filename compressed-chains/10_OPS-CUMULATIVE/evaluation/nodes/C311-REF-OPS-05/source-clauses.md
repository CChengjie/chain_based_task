# OPS-05 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 6.2.1-6.2.5 | Required viewport classes, no document overflow, usable controls/actions, server-saved account/records/drafts across supported devices, responsive web delivery. | INHERITED browser behavior from C311-11/CMP-03; verify it in the release matrix without rescoring the behavior. |
| 6.3.1-6.3.2 | Listed minimum browser families/versions complete same workflows with equivalent server-visible outcomes. | INHERITED final compatibility gate from C311-11/WEB-05; the matrix/report is evaluation evidence, not a new customer feature score. |
| 6.3.3 | Newer family versions SHOULD remain compatible. | SHOULD; report separately. |
| 6.4.1-6.4.4 | Four named journeys meet WCAG 2.2 AA keyboard, labels/errors, focus, and announcements. | INHERITED from C311-11/CMP-03; record final evidence against the owning behavior contracts. |
| 12.5.1-12.5.3 | Named controls are keyboard-operable; dialog focus and route-change focus behavior. | INHERITED from WEB-01/CMP-03; not a second score in OPS-05. |
| 14.2.1-14.2.4 / 14.3.2 | Regression and public operations are repeatably executed and evidenced. | INHERITED. |
| 2.3.3 | Long-duration 24x7 availability measurement is explicitly out of scope. | Boundary: do not add uptime score. |

CI vendor, workflow syntax, test framework version, and screenshot styling are not customer requirements. Playwright WebKit alone does not prove Safari/iOS support.
