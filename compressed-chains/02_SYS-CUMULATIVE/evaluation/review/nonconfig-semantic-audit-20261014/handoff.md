# READY_TO_FREEZE

Owned sources have finished editing. Root owns cases/manifest/bindings and the final freeze.

38 owned tests passed; all 5 new faulty Go variants compile in Docker. These are not final runtime calibration evidence.

## Changed sources

- `runtime/publication_matrix.py`
- `runtime/identity_matrix.py`
- `tools/calibrate_publication.py`
- `tools/certify_publication.py`
- `tools/calibrate_identity.py`
- `tools/certify_identity.py`
- `tools/extend_publication_cases.py`
- `tools/extend_identity_cases.py`
- `tools/test_publication_matrix.py`
- `tools/test_publication_enhancement.py`
- `tools/test_identity_matrix.py`
- `tools/test_matrix_authoring.py`

## Root authoring commands

These historical positive receipts supply only the pre-existing check inventory. The generators add new authored check IDs to definitions; they do not rewrite receipts or claim that new checks ran.

```bash
python3 tools/extend_publication_cases.py --initial-receipt review/publication-runtime-v4-a-20261014/positive/initial.json --lifecycle-receipt review/publication-runtime-v4-a-20261014/positive/lifecycle.json
python3 tools/extend_identity_cases.py --positive-receipt review/identity-final-positives-20261014/positive-matrix/identity-matrix.json
```

No new assertions/observables: add these 18 named checks to the existing group predicates. The history IDs belong to sys-publication-history.13-13; the four identity IDs belong to sys-federated-signout.11-21.

- `lifecycle.branding.brand.history-keeps-metadata`
- `lifecycle.content.HOME.history-keeps-metadata`
- `lifecycle.content.SERVICE_CATALOGUE.history-keeps-metadata`
- `lifecycle.content.HELP.history-keeps-metadata`
- `lifecycle.content.FOOTER.history-keeps-metadata`
- `lifecycle.content.TERMS.history-keeps-metadata`
- `lifecycle.help.public_request_submission.history-keeps-metadata`
- `lifecycle.help.anonymous_status_lookup.history-keeps-metadata`
- `lifecycle.help.staff_triage.history-keeps-metadata`
- `lifecycle.help.reassignment.history-keeps-metadata`
- `lifecycle.help.bulk_update.history-keeps-metadata`
- `lifecycle.help.workflow_authoring.history-keeps-metadata`
- `lifecycle.help.report_creation.history-keeps-metadata`
- `lifecycle.help.branding_publication.history-keeps-metadata`
- `oidc.old-cookie-visitor`
- `oidc.old-cookie-protected-denied`
- `saml.old-cookie-visitor`
- `saml.old-cookie-protected-denied`

## Certification exclusion

`certify_identity.SCENARIOS` includes only SYS-FEDERATED-SIGNOUT. `EXCLUDED` explicitly removes SYS-OIDC-FLOW from any reused output and reports the independent City code-redemption/PKCE evidence gap. The runtime receipt records that limitation separately from infrastructure errors.

## Required new controlled negative variants

- publication: `history-rewrites-older-actor`, `history-rewrites-older-time`, `denied-patch-applies-body`, `conflict-patch-applies-body`.
- identity: `signout-only-profile-denied`.

No new Docker calibration has run. All prior calibration stays historical; do not reuse it under the next evaluator source hash.
