# Quoted MAIL_SENDER regression and namespace probe application

Work-order 4.1 accepts an address in the city.example domain. Go net/mail removes quoting from the parsed Address, so comparing that field with the supplied string incorrectly rejected valid quoted local parts. The same comparison also rejected the sender in mail preview/send.

The repair parses a single mailbox, rejects CR/LF injection, preserves the configured From header, and serializes a correctly quoted address for SMTP MAIL FROM and RCPT TO. Configuration still requires the exact city.example domain (case-insensitive). Invalid domains, multiple addresses, malformed quotes and injected headers remain rejected.

`before-test.log` records failing tests against the frozen product with only new regressions added. `product.patch` contains the applied fix and regressions. `after-postgresql-full-test.log` and `after-postgresql-race-test.log` each contain 69 passing top-level tests with no skips; both used real isolated PostgreSQL and mandatory STARTTLS/AUTH Mailpit. `smtp-envelope-header-observations.json` retains actual received sender observations. SMTP tests additionally assert the raw From header, parsed sender, envelope ReturnPath and exactly one delivery per unique recipient.

The two previously reviewed namespace probe drafts were applied after parent unfreeze. Their 23 regression tests passed; see `namespace-probe-tests.log` and the existing shutdown namespace experiment/v2 draft evidence. This replaces ambiguous host proxy observations with one bounded, timestamped sample in the original application namespace. A scheduling-window overrun remains a probe error, not a product pass or failure.

All dedicated test containers, network and cache volume were removed successfully. Existing source, runtime and history hashes are retained in `source.json` and `applied-hashes.json`; the product changed, so previous certification snapshots require recalibration.
