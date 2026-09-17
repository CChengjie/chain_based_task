# FED-03 source clauses

Node increment: discovery resources, mappings, feeds, indexing and search APIs.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| none for generic federation discovery/feed/index | NO DIRECT SOURCE CLAUSE | City311 spec does not require federated discovery resources, peer feeds, or search indexes. |
| 7.9.3-7.9.4, 12.2.2 | INHERITED/owned by C311 request search | Constituent request history, public status and staff queue filters have source-defined behavior; these do not imply federation discovery. |
| 11.2.1-11.2.4, 15.3.1-15.3.2 | Separate mapping fixture contract | Deterministic geocoding is required; it is not Corteza federation discovery or a generic mapping API. |

Final-ref customer scenarios for request search and geocoding remain at their C311 owning nodes.
