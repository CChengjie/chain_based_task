# WEB-05 check flow

## WEB05-UI-01 — browser/client matrix
- **Source/status:** 6.2, 6.3.1-6.3.2, 6.4, 8.4.2-8.4.3, 12.5, 15.1.1 INHERITED requirements / DELTA final delivery.
- **Actor/seed:** resident, staff and admin accounts from runtime; seeded request in each required status; pinned browsers/versions and isolated data.
- **Actions/oracle:** execute same representative public submit/lookup, staff update and admin view on minimum supported clients; compare server-visible domain outcome; sweep specified viewport boundaries; keyboard-operate/focus-test controls.
- **Negative:** overflow, hidden/unusable controls, wrong vocabulary or differing server outcomes fail. Record unavailable client as unverified, not pass.
- **Cleanup:** reset browser context and disposable seed. Final ref: `Browser compatibility`, `Browser compatibility`.

## WEB05-UI-02 — brand/locale final presentation
- **Source/status:** 7.1, 6.7, 8.4.1, 12.4.1-12.4.2 INHERITED.
- **Actions/oracle:** preview is not live; publish changes it; rollback restores prior live view; locale selection/fallback and API vocabulary remain exact. Cleanup restores previous published version.
- **Final ref:** `Configuration and administration`, `Browser compatibility`.

## WEB05-RT-01 — production browser delivery
Use declared `docker compose up --build -d`; APP_BASE_URL/browser smoke and source-defined health. Build/static file internals are PREREQUISITE unless their public availability fails. Final ref: `Runtime and preservation`.
