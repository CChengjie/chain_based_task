# WEB-01 Playwright plan

**WEB01-UI-01:** Anonymous visitor navigates between the named public surfaces (12.1.1), switches language before sign-in, follows keyboard focus, and changes language while a valid form value exists. Then sign in as a seeded constituent, switch language, refresh, and reopen on another supported context. Assert page/state/input and language persistence per 6.7/7.2/8.4.

**WEB01-UI-02:** Run source-named login and status journey with keyboard only; force one validation failure and one async status/error. Assert labels, error association/summary, visible focus, announcement semantics, route-change focus, and no viewport overflow at supported widths. Automated accessibility scans supplement but do not replace manual WCAG checks. Do not infer shared component internals.
