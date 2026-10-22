# Canonical OIDC issuer trailing slash: isolated reproduction

No current reference/evaluator source was changed by this review. The copied
fixture declares the same issuer with a trailing slash in runtime configuration,
discovery metadata, and signed ID tokens. HTTP discovery/token/key paths remain
unchanged. Current product returns HTTP 503 during sign-in start (`before.log`).

A single change in the temporary product preserves the supplied issuer literal
instead of trimming its trailing slash. The complete existing OIDC protocol test
then passes (`proposed-fix.log`), including valid PKCE exchange and issuer,
audience, signature, expiry, nonce/state, missing-claim and replay rejections.
The patch contains that one-line change and the fixture changes used to reproduce.
It is a proposal for integration after the active quick run, not an applied fix.

Work-order references: 3.5, 4.1/OIDC_ISSUER_URL, 11.4, 11.6, 12.2. The table accepts
an origin and path; a trailing slash is part of the case-sensitive issuer URL.
`go-oidc/v3@v3.12.0/oidc.NewProvider` removes one trailing slash only while forming
the discovery URL; it compares the returned issuer with its original argument.
The product incorrectly changed that original argument in its default config.

`result.json` records complete before/after file hashes of the actual delivery
and confirms it remained unchanged. Tests ran in an ephemeral Go 1.23 container
against the copied product, using httptest identity services and real signatures.
