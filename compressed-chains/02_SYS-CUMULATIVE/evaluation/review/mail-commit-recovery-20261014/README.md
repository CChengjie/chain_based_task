# SMTP acceptance followed by failed terminal commit

Requirement: 02 work-order 16.26. This review fixes a reproduced same-process defect; it does not certify the entire Contract.

## Reproduction

The regression uses isolated PostgreSQL 16 and Mailpit with required STARTTLS and SMTP authentication. A PostgreSQL CHECK constraint rejects only terminal mail audit events, allowing the initial delivery and attempt to commit before SMTP accepts the message. The original worker restored the committed PENDING record after the terminal transaction failed, then sent again.

`before.log` records `accepted_messages=2 want=1 other_messages=0 want=0`. `before-source.json` binds the tested source. `before-validation.json` records the expected failing test and successful resource cleanup. No test was skipped.

## Repair and verification

The worker retains one completed SMTP result in memory while its result/audit transaction awaits persistence. Later worker invocations retry that transaction before selecting another delivery. Database operations continue using the existing three-second cancellable operation context; no unbounded retry loop or product test interface was added.

`TestMailAcceptanceIsNotRetriedAfterTerminalCommitFailure` verifies:

- SMTP acceptance followed by failed terminal persistence does not send again.
- Another due delivery waits until the previous result commits.
- A cancelled context does not block the retry.
- Recovery stores ACCEPTED with one attempt and one terminal audit event.
- The next queued delivery resumes, and the accepted record survives database reload.

`postgresql-full-test.log`: 73 PASS, 0 FAIL, 0 skipped.
`postgresql-race-test.log`: 73 PASS, 0 FAIL, 0 skipped.
`after-validation.json` includes command results, log hashes and successful cleanup of every owned container, network and cache volume. `after-source.json` is the exact test-start snapshot. `final-source.json` additionally includes the resulting requirement-checklist update; product Go files are unchanged from the tested snapshot.

An intermediate regression used overlapping recipient strings. Mailpit's substring search then counted the separately queued recipient as part of the first query after successful recovery. That observer mistake and all logs are preserved in `observer-substring-overlap*`; the final regression uses distinct, nonoverlapping recipient strings. The original red result is unaffected because it recorded two messages for the first recipient and zero for the other.

## Remaining boundary

The retained result is process memory, not a distributed transaction with SMTP. A process crash after SMTP acceptance but before the result commits can still lose that result and leave a durable PENDING delivery that may be resent after restart. This repair does not solve or certify that crash window, and it must not be used alone to promote the whole 16.26 obligation to active.
