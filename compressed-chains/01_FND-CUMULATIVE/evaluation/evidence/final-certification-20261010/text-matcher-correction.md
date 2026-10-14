# Text matcher correction: real false pass

The production `assert_text` function previously matched the literal string `{{generated.build_version}}` without expanding its runtime binding. An `absent` assertion therefore passed even when the response disclosed the actual build identity.

Before correction, the `healthy-build-leak` source mutant added compiled `buildVersion` to the healthy `/healthz` response. Evidence `../20261010101259-98908-3113225605-candidate/requests/23.json` contains `"build":"city311-development"`. The summary nevertheless recorded `base.healthy-build-identity` as PASS with expected `absent {{generated.build_version}}`. The retained frozen-batch1 source result is `NOT_CERTIFIED`; it must not be counted as a successful behavioral negative.

The runner now expands text pattern runtime/saved bindings before matching and reports missing bindings as infrastructure errors. The same compiled-build mutation then produced a real FAIL for `base.healthy-build-identity` with successful build and transport: `../20261010102205-95071-97794291-candidate`. The source mutation and runner hashes are retained in calibration evidence.

A separate intermediate mutant injected `s.config.Build`, which is empty in the supplied runtime. Its `NOT_CERTIFIED` result is retained for transparency and is not evidence of a build-identity leak or successful calibration.

The calibration harness now extracts the production `expand_saved` and `expand_runtime_value` functions along with production matchers. Plain text PASS/FAIL smoke tests passed. Fixture matchers containing typed template bindings remain explicitly uncalibrated; the build-identity claim is supported by the real source-mutant runner observation, not by inventing fixture binding values.
