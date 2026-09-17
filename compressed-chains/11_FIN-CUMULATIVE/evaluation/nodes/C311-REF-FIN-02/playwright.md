# FIN-02 Playwright Specification

## Applicable user-visible checks

- **FIN02-PW-01 Locale outcome:** select EN/ES/VI on public surfaces; verify translated visible labels/status/error/help and safe English fallback for a deliberately missing translation; preserve valid form state when switching language as required.
- **FIN02-PW-02 Published configuration:** as platform administrator, preview/publish an allowed branding/content version; as a public visitor observe no live change before publication, the new version after publication, and the prior version after rollback.
- **FIN02-PW-03 Help content and continuity:** for every §15.4.1 entry, assert the exact key is available at its specified surface and the initial English text matches the fixed source text; then open/close it with entered form data and verify continuity and focus return. Check translations/fallback separately under FIN02-PW-01; do not invent translations not fixed by the source.

| Help key | Source-defined surface | Fixed initial English text |
| --- | --- | --- |
| `public.request.submit` | Public request submission | Describe the problem, select its type, and provide the location where city service is needed. |
| `public.request.lookup` | Anonymous status lookup | Enter the request number and the email used to submit the request. |
| `staff.request.triage` | Staff triage | Confirm service type, owning department, location, priority, and possible duplicate group. |
| `staff.request.reassign` | Reassignment | Choose an authorized primary assignee and explain why responsibility is changing. |
| `staff.request.bulk-update` | Bulk update | Review selected requests and confirm the same change should apply to every eligible record. |
| `admin.workflow.author` | Workflow authoring | Choose a trigger, add conditions and actions, test the workflow, then activate it. |
| `staff.report.create` | Report creation | Select a report, apply filters, grouping, and sorting, then save or export the result. |
| `admin.brand.publish` | Brand publication | Preview mobile, tablet, and desktop views before publishing a new brand version. |

Generated assets/codegen outputs have no Playwright user behavior oracle. Do not test or score them in this file.
