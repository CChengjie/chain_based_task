# C311-10 Playwright plan

**C31110-UI-01:** As authorized manager, run each required report and export eligible contact addresses, scoped records and audits; verify contents, filters, counts and exact CSV. As authorized staff, preview/send rich HTML communication and observe delivery or terminal failure; create/due/snooze/complete/cancel reminders and observe exactly one effect.

**APIRequestContext:** Test 11.7 export endpoint pagination, stable IDs, filters, authorization and errors; inspect mail capture API as specified. Negative cases include opt-out/unverified contacts, cross-scope rows, unsafe HTML, retryable/permanent mail responses, repeated reminder transition, and bulk export with zero rows. Never query internal SQL as sole oracle.
