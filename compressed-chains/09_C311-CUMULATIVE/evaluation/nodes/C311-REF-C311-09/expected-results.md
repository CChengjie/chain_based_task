# C311-09 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31109-CONFIG-01 | Preview/publication/history/rollback and public content visibility follow source; non-admin denied. | Draft becomes live, rollback fails, required settings unavailable or unauthorized edit. |
| C31109-CFG-02 | Category cardinality/in-use behavior; field validation and presence across form/search/detail/report/CSV/API; old values/audit retained. | Duplicate/missing category, in-use category disabled, field absent from a named surface, or historic values lost. |
| C31109-HELP-01 | Each fixed key has specified surface/English text; localized/versioned admin help opens contextually, preserves work and returns focus. | Missing key/text, work loss, or focus not returned. |

### Exact initial help oracle from Table 15.4.1-A

| Key | Surface | Initial English content |
| --- | --- | --- |
| `public.request.submit` | Public request submission | Describe the issue, choose its type, and provide the location where City service is needed. |
| `public.request.lookup` | Anonymous status lookup | Enter the request number and the email used when the request was submitted. |
| `staff.request.triage` | Staff triage | Confirm the service type, owning department, location, priority, and possible duplicate group. |
| `staff.request.reassign` | Reassignment | Choose an authorised primary assignee and explain why responsibility is changing. |
| `staff.request.bulk-update` | Bulk update | Review the selected requests and confirm that the same change should apply to every eligible record. |
| `admin.workflow.author` | Workflow authoring | Choose a trigger, add conditions and actions, test the workflow, then activate it. |
| `staff.report.create` | Report creation | Choose a report, apply filters, grouping, and sorting, then save or export the result. |
| `admin.branding.publish` | Branding publication | Preview mobile, tablet, and desktop views before publishing the new brand version. |

Do not invent category code beyond Table 9.6.1, field types beyond 9.6.2/15.1.1, or default/error messages. The initial help copy is a normative table cell, not a suggestion. Final ref: `Configuration and administration`, `Configuration and administration`, `Configuration and administration`, `Browser compatibility`.
