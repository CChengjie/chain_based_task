# FED-03 check flow

## FED03-PREREQ-01 — generic discovery index/feed
- **Source/status:** NO DIRECT SOURCE CLAUSE.
- **Actor/seed/actions:** none specified by City311 spec; no customer-facing check is defined.
- **Oracle:** none. Do not invent a discovery resource or use an internal index as a substitute for the source-defined request queue/search results.
- **Side effects/cleanup:** no customer data or fixture mutation.
- **Final ref:** excluded from customer score.

## FED03-C311-SEARCH-01 / FED03-C311-MAP-01 — owner-node references
At C311-05/11 test role-scoped request filters and public history; at C311-07 test recognized/canonical map fixture addresses, whitespace/case normalization, unknown address 404 and controlled 503. These are separate source behaviors, not federation discovery. No duplicate scoring here.
