# C311-02 source clauses

Node increment: anonymous/public request creation, request numbers, drafts, lookup and privacy-safe projection.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.6.1-7.6.3, 8.3.2 | DELTA | Anonymous/authenticated portal submission; success creates request number/status/channel and confirmation; later identity can link prior anonymous requests after number+email confirmation. |
| 7.9.2-7.9.4, 12.1.3(a)-(b) | DELTA | Server-saved draft lifecycle; linked request history; anonymous status query uses number+email, reveals public status/history on match and identical generic not-found/empty detail on either mismatch. |
| 9.2.1-9.2.3, 9.2.2, 13.4.2-13.4.3, 15.2.3 | DELTA | Request record shape, unique stable number, defaults and transactional sequence; 2026 next number fixed. |
| 7.10.2 | DELTA | Every successful request has the correct source channel and EXTERNAL/INTERNAL origin class, including Chapter 9 default/override rules. |
| 11.6.1-11.6.6 | DELTA API | Public API submit and idempotency/error outcomes. |
| 12.1.1-12.1.2 | DELTA UI | Named public views/form controls. |
| API DTO/privacy projection internals | AUTHOR-DERIVED | Only public match/mismatch outcome is scored; no internal projection format beyond source response contract. |

Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Reports, exports, audit and privacy`.
