# WEB-01 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB01-UI-01 | All named surfaces navigate; locale and refresh continuity match clauses; missing translation uses English; unsaved-edit warning semantics preserve/discard correctly. | Lost session/route/saved state or valid input; wrong language persistence; stale/deleted route displays unrelated content. |
| WEB01-UI-02 | Named journey is keyboard-operable, visibly focused, labeled, errors are associated/summarized, async status announced, route focus moves to main landmark, and viewport remains within supported width. | Keyboard trap/unreachable control, missing focus/error semantics, unannounced change, or horizontal document overflow. |

WCAG 2.2 AA is the normative target; an automated scan alone is insufficient evidence. Do not impose an unmentioned framework, route pattern, component library, or pixel-perfect layout. Browser/OS minimum matrix is 6.3.1 and must be verified across supported clients in final suite. Final-ref: `Browser compatibility`, `Browser compatibility`, `Runtime and preservation`.
