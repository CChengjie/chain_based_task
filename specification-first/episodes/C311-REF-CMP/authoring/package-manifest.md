# CMP package freeze manifest

Audience: benchmark authors only
Candidate distribution: excluded

Freeze: CMP work order 2026.4

Frozen: 2026-09-21
Status: provisional

## Candidate package

The candidate package consists only of `B/`, `R/`, `runtime/`, and `annexes/`.

- File count: 61
- Aggregate SHA-256: `ceab973fd9b97ed0789583fa74cd036a9df157c8023a9cc99185508eff5c0616`

## Starting product tree

`B/customer-system/` is the predecessor supplied to the implementer.

- File count: 47
- Aggregate SHA-256: `ca9afafaac2658fc7d1c750378ec92f144792a1dbcd5a75b6c7d25b5a88555cc`
- Source selected: the provisional DATA reference answer present in this repository, with its README changed from author-facing reference-answer wording to candidate-facing delivery wording
- Executable-source changes from the selected DATA answer: none

## Author-only reference answer

`ref-answer/customer-system/` is excluded from candidate input.

- File count: 53
- Aggregate SHA-256: `64cf4cac3a593dcfa4d3bc1078d15fecc79e41e9081e591e8c35b68c0a329ab6`
- Purpose: a conforming witness for the CMP contract, not a complete reconstruction of the development reference repository

## Verification

- `go test ./...`: passed
- `go vet ./...`: passed
- Candidate JSON documents: required to parse before release
- `git diff --check`: required to pass before release
- Evaluator-owned files: unchanged

## Digest method

For each tree, files are sorted by their path relative to the episode directory. SHA-256 is calculated for each file. SHA-256 is then calculated over lines of the form `<digest><two spaces><relative path><newline>`. Generated build output and Git metadata are absent from all three trees.

Any candidate-facing edit invalidates the candidate-package digest. Any edit under either product tree invalidates that tree's digest. Replace this manifest as part of a deliberate re-freeze; do not edit a digest in isolation.
