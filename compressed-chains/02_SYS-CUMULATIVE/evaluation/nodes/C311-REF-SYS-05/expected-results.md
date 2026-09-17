# C311-REF-SYS-05 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS05-01` / `7.7.1` | Portal, staff and API submissions support the same Chapter 9 attachment contract. | Any path bypasses validation or association rules. |
| `BE-SYS05-02/03` / `9.4.1`-`9.4.2` | Up to five files, each <=10 MiB; only listed MIME types accepted. | Sixth/oversize/disallowed type accepted or allowed boundary rejected. |
| `BE-SYS05-04` / `9.4.3` | Path components stripped before 1-120-character filename check; validation precedes request creation; invalid input leaves request count unchanged. | Path trick bypasses length, request created before validation, or count changes on invalid attachment. |
| `BE-SYS05-05` / `9.4.4(a)`, Chapter 4 | Download permission exactly follows request view permission, including direct URL and current authorization at download time. | Unauthorized actor receives bytes or in-scope actor is incorrectly denied. |
| `BE-SYS05-05` / `9.4.4(b)`, `11.1.3` | External payload contains attachments only when companion contract explicitly requires; otherwise only named allowed fields are visible. | Unrequested attachment bytes or disallowed sensitive fields leak. |
| `BE-SYS05-06/07` / `7.10.3`, `6.5.3`, `11.5.7` | Authorized template preview/send works; sanitization preserves allowed tags/attributes and removes content outside listed allowlist before store/render. | Unauthorized send, script/unsupported markup executes/renders, or required allowed markup is lost. |
| `BE-SYS05-08/09` / `7.12.1`, Table `9.8.1-A` | All five minimum reports are available with exactly the required fields below and role-based access. | Missing report/field, substituted field semantics, or unauthorized data. |
| `BE-SYS05-10/14` / `9.8.2`, `9.8.6` | Date/vocabulary filters, multi-sort, one group, saved definitions, entity/field coverage and stated column/group/sort limits work. | Filter/sort/export does not match visible report, limits violated, or save/reopen loses definition. |
| `BE-SYS05-11` / `9.8.3` | Saved report belongs to creator; sharing scope is equal or narrower than creator's current record scope. | Share broadens scope or another actor gains unshared report/data. |
| `BE-SYS05-12` / `9.8.4` | Contact export has exact required fields and only verified email, `opt_out=false` rows. | Any unverified/opted-out row or missing field. |
| `BE-SYS05-13` / `9.8.5` | UTF-8 CSV, header, comma delimiter, RFC 4180 quoting, CRLF and ISO 8601 timestamps. | Encoding, quoting, line ending, header or timestamp deviation. |
| `BE-SYS05-15` / `9.6.4`-`9.6.5` | Active custom field appears in all named surfaces; edits/deactivation retain old stored values and audit history. | Surface omission, value loss, or history loss. |

### Exact minimum-report field oracle from Table 9.8.1-A

| Required report | Required field(s) |
| --- | --- |
| Request volume | Count by created date, service type, department, district, source channel, and origin class. |
| Request status and age | Request number, service type, department, status, created time, last update, and age. |
| Assignment workload | Primary assignee, collaborator count, active request count, and overdue reminder count. |
| Resolution performance | Request number, service type, submitted time, resolved time, elapsed duration, and reopened flag. |
| Follow-up activity | Request number, action type, actor, time, visibility, and department. |

## Negative/control cases

- Test exact and just-over limits separately: 5 vs 6 files; 10 MiB vs >10 MiB; filename 1/120 vs 0/121 chars after stripping path.
- Attempt download anonymously, as authenticated unrelated scope, and after permission is revoked; compare bytes unavailable on denied paths.
- CSV data includes commas, quotes, CR/LF, Unicode and timestamp values so RFC 4180/UTF-8/CRLF is genuinely exercised.
- Email export includes verified opted-in, verified opted-out, unverified opted-in, and no-email contacts.
- Report creator with narrow scope shares to equal/narrower and attempts broader scope; broadening must be prevented.
- Rich HTML fixture includes every allowed tag/attribute and representative disallowed tags/attributes. Do not expand the allowlist beyond `11.5.7`.

## Permitted variation and prohibited inference

Exact UI labels, report visual layout, storage backend, attachment identifier format, and expression language are not prescribed. Do not score generic “sensitivity level” CRUD or arbitrary host-code sandbox as customer behavior: node plan has `NO DIRECT SOURCE CLAUSE` for these. Authorization/data-minimization outcomes are scored under explicit clauses above. Don't substitute SQL, object-store metadata, source code, a staged adapter, or fixed canned CSV for actual public product interactions.

## Incremental and final acceptance

SYS-05 reference must pass applicable attachment/template/report deltas while preserving auth, audit, mail and persistence behaviors inherited from SYS-01..04. The exact Table 9.8.1-A cells are transcribed above. Final suite must run against the actual assembled City311 reference and public seed, with real UI journeys plus API/runtime oracles; deduplicate shared authorization, mail and audit assertions. Do not claim full source coverage until every applicable Chapter 9 MUST has an executable oracle and runtime evidence.
