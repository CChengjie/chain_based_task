# AUT-03 check flow

## AUT03-REM-01 — reminder lifecycle and deterministic time
- **Source/status:** 10.4.1-10.4.3, 13.4.1 DELTA; reminder authorization inherited from 4.3.
- **Actor/seed:** authorized staff; seeded visible request; fixed `BENCHMARK_NOW`; local mail/in-app fixture.
- **Actions:** create one reminder, snooze to later due_at, inspect history; advance fixture time to old then new due time; complete/cancel and repeat terminal action.
- **Oracle:** due time/history/state match 10.4; no premature notice; at due time exactly one email capture or in-app notice despite retries; repeated complete/cancel is idempotent.
- **Negative/side effects:** unauthorized staff cannot mutate; one reminder cannot create multiple effects. Ensure test clock is deterministic.
- **Cleanup:** reset only isolated reminders and fixture messages. Final ref: `Staff request lifecycle`, `Runtime and preservation`.

## AUT03-MAIL-01 — bounded mail retry (if first implemented here)
- **Source/status:** 10.6.1-10.6.3 DELTA; 11.5.3-11.5.6 INHERITED/fixture contract.
- **Actions/oracle:** fixture returns retryable then accepts; observe immediate attempt, attempts after 1 and 5 seconds, no fourth attempt, one capture with stable delivery key. Permanent fixture response terminates immediately; exhaustion leaves visible terminal-failure record.
- **No invented route.** Use configured mail fixture and public communication surface; cleanup fixture run. Final ref: `Customer-system integrations`.
