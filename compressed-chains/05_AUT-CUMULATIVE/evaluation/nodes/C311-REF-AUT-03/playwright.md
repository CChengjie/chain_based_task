# AUT-03 Playwright plan

**AUT03-REM-01:** Authorized staff create a reminder with EMAIL or IN_APP recipient/channel and a due time around injected `BENCHMARK_NOW`. Snooze it to a later time, inspect history, then advance deterministic time; verify state and exactly one channel effect. Complete/cancel and repeat the same terminal action; assert no duplicate effect.

**AUT03-MAIL-01:** Cause a source-defined mail action against the local mail fixture configured for retryable failure, then recovery. Observe the public delivery status/message capture and bounded attempts; never call an invented CRM endpoint or inspect worker internals. UI steps use the reminder/communication surface; if not present in this node, retain a runtime-fixture scenario and defer UI realization.
