# C311-02 check flow

## C31102-PORTAL-01 — submit and stable number
- **Source/status:** 7.6.1-7.6.2, 8.3.2, 9.2.1-9.2.3, 13.4.2-13.4.3, 15.2.3, 12.1.2 DELTA.
- **Actor/seed:** anonymous constituent, plus authenticated constituent control; deterministic 2026 run seed whose next number is `SR-2026-00041`; mail fixture.
- **Actions:** submit one valid request from each channel; observe confirmation/captured message; repeat concurrent API requests only in the API contract scenario.
- **Oracle:** one request per successful action, generated unique stable number, status `SUBMITTED`, correct source channel/origin default and confirmation email. First seeded next number matches 15.2.3.
- **Negative/atomicity:** invalid input leaves no partial request; cleanup test requests/mail via isolated reset.
- **Final ref:** `Resident request lifecycle`, `Runtime and preservation`.

## C31102-DRAFT-01 — saved draft lifecycle
- **Source/status:** 7.9.2, 3.4.2, 13.3.2 DELTA; 12.1.2 UI.
- **Actor/seed:** authenticated constituent, one disposable saved draft.
- **Actions/oracle:** save, refresh, reopen; verify owner and authorized staff visibility, edit then submit and verify draft obtains request number; verify draft still accessible before edit/submit/delete.
- **Negative:** anonymous user cannot create the authenticated save-draft behavior; unauthorized staff cannot inspect; no number while still DRAFT (9.2.1). Cleanup via supported delete/reset.
- **Final ref:** `Resident request lifecycle`, `Runtime and preservation`.

## C31102-LOOKUP-01 — privacy-safe status inquiry
- **Source/status:** 7.9.3-7.9.4, 12.1.3, 12.3.3 DELTA.
- **Actor/seed:** anonymous; one request with public history and fixed email.
- **Actions/oracle:** exact credential pair shows public status/history/action/time/department; wrong ID and wrong email both return same generic not-found with empty detail.
- **Side effects/cleanup:** read-only; final ref `Resident request lifecycle`, `Reports, exports, audit and privacy`.
