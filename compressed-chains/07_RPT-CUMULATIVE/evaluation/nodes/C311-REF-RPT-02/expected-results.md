# RPT-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| RPT02-PRIV-01 | Login credentials/profile values anonymized; request, audit and legally retained references remain non-identifying; audit cannot be edited by manager/admin. | Profile remains identifying, request/audit is physically lost, legal reference is broken, or audit mutates. |
| RPT02-RET-01 | Closed records retain seven-year retention metadata and stay present for benchmark observation. | Retention metadata absent or record removed during required interval. |

The source does **not** define a privacy-request submission workflow, downloadable subject-access package, or legal-hold management UI/API. Those are `NO DIRECT SOURCE CLAUSE`, not requirements. Deletion operation availability/details are a `SOURCE GAP` if the supported account surface lacks an observable route. Final suite membership: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.
