# OPS-05 Expected Results

- Each minimum supported client completes the same named workflows with equivalent server-visible records/statuses.
- Mobile/tablet/desktop widths meet the applicable behavior in §6.2.1-6.2.3 without document-level horizontal overflow.
- The inherited §6.2.4 contract's cross-device result is recorded; OPS-05 does not count it again as a new feature.
- Report exact viewport samples and tested client families; breakpoint sampling does not support a claim that every possible width or unrun client was tested.
- The four specified journeys meet required keyboard focus, labels, error summary/association, announcement, and focus-order behavior.
- Any automated/manual finding affecting a MUST criterion fails that criterion; automated scanner success alone is insufficient.
- Report exact tested browser/OS/version. Chromium/Firefox/WebKit cannot be reported as proof of Safari/iOS Safari/Android Chrome unless executed or covered by an approved equivalence protocol.
- Do not score 24x7 uptime or treat SHOULD compatibility as a MUST failure.
