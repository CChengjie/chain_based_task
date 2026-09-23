# DATA package freeze manifest

Audience: benchmark authors only
Candidate distribution: excluded

Freeze: DATA work order 2026.5
Frozen: 2026-09-21

## Candidate package

The candidate package consists only of `B/`, `R/`, `runtime/`, and `annexes/`.

- File count: 42
- Aggregate SHA-256: `41601c7b75d0c3b1f9c29f21aaf26612662abe8a0a3129dc0590731fe14f883e`

## Starting product tree

`B/customer-system/` is the frozen predecessor supplied to the implementer.

- File count: 30
- Aggregate SHA-256: `670f6afb03657b73e6f8b35b13700f127def723293a656974ab67fd8ab3e2804`
- Source selected: the intended SYS reference answer present in this repository at freeze time, including the accepted directory-decoding correction

## Author-only reference answer

`ref-answer/customer-system/` is excluded from candidate input.

- File count: 47
- Aggregate SHA-256: `8f9dac76d526a12ab7d4cf04db8acbff54cc6dfce84aeaaeacccba8cf0a39340`
- Purpose: a conforming witness for the DATA contract, not a complete reconstruction of the development reference repository

## Digest method

For each tree, files are sorted by their path relative to the episode directory. SHA-256 is calculated for each file. SHA-256 is then calculated over lines of the form `<digest><two spaces><relative path><newline>`. Generated build output and Git metadata are absent from all three trees.

Any candidate-facing edit invalidates the candidate-package digest. Any edit under either product tree invalidates that tree's digest. Replace this manifest as part of a deliberate re-freeze; do not edit a digest in isolation.
