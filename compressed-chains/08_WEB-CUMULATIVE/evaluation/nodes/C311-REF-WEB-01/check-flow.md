# WEB-01 check flow

## WEB01-UI-01 — navigation, locale, continuity
- **Source/status:** 8.1.1, 12.1.1, 6.7.1-6.7.3, 7.2.1-7.2.3, 8.4.1 DELTA; role/account behavior inherited.
- **Actor/seed:** anonymous visitor then seeded constituent; EN/ES/VI catalog, server-saved draft/value, deterministic locale fixture.
- **Actions:** visit named public surfaces, change language pre-login, enter valid form value, switch language, sign in, set preference, refresh and sign in in another supported browser context.
- **Oracle:** languages/default/fallback and selector availability/persistence meet clauses; current page, saved state and valid input are preserved as required; refresh retains session/route/server-saved state.
- **Negative:** language missing key falls back English; deleted/unauthorized route yields corresponding state; unsaved navigation cancel retains and confirm discards edits.
- **Cleanup:** clear test draft/locale account change via supported UI; isolate seed. Final ref: `Browser compatibility`, `Runtime and preservation`.

## WEB01-UI-02 — keyboard/a11y smoke
- **Source/status:** 6.4.1-6.4.4, 12.5.1-12.5.3 DELTA.
- **Actions/oracle:** keyboard-only login/status journey; force validation and asynchronous error; assert logical order, visible focus, programmatic labels/error association/form summary, status announcement and main landmark focus after route change. Test widths 360, 767, 768, 1023, 1024, 1920.
- **Side effect:** no persistent mutation except isolated invalid test submission; final ref `Browser compatibility`.
