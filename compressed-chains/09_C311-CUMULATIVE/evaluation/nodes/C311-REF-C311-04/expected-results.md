# C311-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31104-ID-01 | Valid provider login maps correct local actor; invalid claims leave account set unchanged; linking requires explicit confirmation; session lifetime/logout follow fixed limits. | Silent account takeover/link, invalid identity creates account, wrong role, or local session survives logout. |
| C31104-ACCT-01 | Forgot reply is uniform; one valid reset mail; token one-use/expiry/errors and password policy exact; sessions/audit/security mail and identifier collision outcomes match source. | Account enumeration via reply, token reused, wrong error class, weak password accepted, or collision partially changes state. |
| C31104-LOCALE-01 | Language persists in session and constituent account; current page/server state/valid values survive locale switch. | Lost preference or work, or selector unavailable before/after login. |

Exact identity fixture claims and runtime credentials must come from the task fixture, never hardcoded. No SCIM requirement or guessed account endpoint. Preserve secrets and PII in evidence. Final-ref: `Authentication and role scope`, `Browser compatibility`, `Authentication and role scope`, `Reports, exports, audit and privacy`.
