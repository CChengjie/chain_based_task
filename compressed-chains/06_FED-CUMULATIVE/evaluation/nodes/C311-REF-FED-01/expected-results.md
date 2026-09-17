# FED-01 expected results

| Scenario | Pass boundary | Fail boundary |
|---|---|---|
| FED01-PREREQ-01 | Platform work can be recorded as a build prerequisite with no City311 customer score. | Claiming node registration/trust/data federation satisfies OIDC or SAML requirements. |
| FED01-C311-ID-01 | Identity behavior is tested and scored at C311-04 against 7.5/11.3. | Duplicated or conflated federation-node test is counted as customer identity coverage. |

**Playwright:** not applicable to this node's delta. Generic routes, peer protocols, trust states and permission schemas are unspecified and must not be invented as pass oracles. Final reference suite includes identity only through its owning C311 node.
