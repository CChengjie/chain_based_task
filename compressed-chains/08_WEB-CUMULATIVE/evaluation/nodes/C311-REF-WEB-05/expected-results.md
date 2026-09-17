# WEB-05 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB05-UI-01 | Supported clients complete same supported workflows with equivalent server-visible outcomes; viewport/keyboard constraints hold; fixed labels and vocabulary match. | Any client cannot complete workflow, server result diverges, overflow/hide blocks action, or status/API values differ. |
| WEB05-UI-02 | Brand/content preview-publish-rollback and language behavior match source; required translations/fallback and status values correct. | Draft leaks live, rollback fails, missing translation has no English fallback, or wrong source-fixed label. |
| WEB05-RT-01 | App is publicly reachable after declared startup and required health contract passes. | Browser app unavailable or readiness false. Bundler/assets topology alone is not scored. |

Do not claim matrix coverage for browsers/devices not actually executed. Newer browser compatibility in 6.3.3 is SHOULD. No particular static server, console branding, font rendering engine, build identity, or file path is mandated. Final ref: `Browser compatibility`, `Configuration and administration`, `Browser compatibility`, `Runtime and preservation`.
