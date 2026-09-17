# C311-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31103-ATT-01 | Source limits/MIME enforced; validation precedes request creation; invalid submit count unchanged; valid files attach to request. | Partial request, disallowed/oversized file accepted, invalid filename accepted, or valid form values lost on failure. |
| C31103-ATT-02 | Authorized users download correct bytes; unauthorized users cannot; bytes/metadata persist through app-only restart. | Cross-scope download, wrong/missing bytes, or restart loss. |
| C31103-SOURCE-GAP-01 | Receipt expiry/cleanup is explicitly unscored until specification adds values. | Any assumed expiry duration or internal object deletion rule used as a customer MUST. |

Supported MIME values are exactly the five in 9.4.2. External payload may include attachment bytes only if a companion contract requires it (9.4.4(b)); this PDF/DOCX do not set that requirement. Final ref: `Resident request lifecycle`, `Runtime and preservation`, `Authentication and role scope`.
