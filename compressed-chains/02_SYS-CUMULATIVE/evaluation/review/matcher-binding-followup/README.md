# Redacted matcher certification binding (not integrated)

The frozen runner safely redacts public matcher fields, but build_projection.py compares them with the original declaration. Actual PASS receipts can therefore be rejected because their matcher has become <REDACTED>. This was observed in the current diagnostic for URL, cookie, audit and secret-exclusion assertions.

This draft adds matcher_sha256 to actual runner assertion records before public redaction. Both producer and verifier use UTF-8 JSON with sorted keys and compact separators. The gate accepts an unchanged matcher or a digest equal to the current matcher definition; a present but incorrect digest is rejected. All existing assertion identity, owner, applicability, outcome, receipt hash, raw-observation hash and probe-check validations remain in force.

Apply the three .patch files after the current diagnostic completes. They modify only the matcher record/gate and its regressions. Source hashes are retained in source-hashes.json. Do not copy the entire draft run.sh over a newer runner, and do not retrofit matcher digests into historical receipts. New valid evidence must come from a new execution of the affected assertions.

Run draft regressions:

    python3 -m unittest discover -s evaluation/review/matcher-binding-followup -p 'test_*.py'

Nineteen tests pass, including missing/incorrect digests, redacted matchers with correct digests, modified observations, and producer/verifier agreement for nested Unicode and JSON escapes.
