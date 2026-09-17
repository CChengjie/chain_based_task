# C311-07 source clauses

Node increment: mapping, CivicWorks, mail, calendar and integration-configuration boundaries.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.4.1-7.4.4, 11.5.1-11.5.8, 11.2.1-11.2.4, 15.3.1-15.3.2 and Table 15.3.1-A | DELTA | ICS exchange and fixed UID/time behavior; outbound mail fixture authentication/capture/sanitization/retry; geocode fixed coordinates, canonical addresses, normalization, and errors from the normative fixture table. |
| 7.3.5, 11.4.1-11.4.5 | DELTA | Workflow HTTP uses configured OAuth 2.0 client credentials; public target response/errors; admin can revoke/replace and saved secret is masked. |
| 11.1.1-11.1.3, 10.2.1-10.2.5 | SOURCE GAP for external CivicWorks protocol details | CRM behavior is required, but 11.1.1 names an authoritative companion contract not included in the two source docs here. Do not invent endpoint/signature/body/retry values; verify only non-conflicting CRM outcomes and defer protocol-specific oracle. |
| 13.2.1-13.2.3, 6.5.4 | DELTA | Runtime config applies fixture hosts/tokens/secrets; missing/malformed required inputs fail readiness diagnostically; secrets remain server-side. |
| Generic integration settings UI fields beyond named connections | NO DIRECT SOURCE CLAUSE | UI details only scored where clause states them. |

Final-ref: `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`.
