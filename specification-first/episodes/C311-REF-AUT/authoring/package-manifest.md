# AUT package freeze manifest

Audience: benchmark authors only
Candidate distribution: excluded

Freeze: AUT work order 2026.5

Frozen: 2026-09-22
Status: provisional candidate-contract freeze

## Candidate package

The candidate package consists only of `B/`, `R/`, `runtime/`, and `annexes/`.

- File count: 75
- Aggregate SHA-256: `44ffbfcdb4d78ec3f1ac7c483234f02f67954aa1721077de13ee1687712df409`

## Starting product tree

`B/customer-system/` is the predecessor supplied to the implementer.

- File count: 53
- Aggregate SHA-256: `0e14b7044aaa4281dbf8b7f39682b4339b81668e116817ae745b236538fb0736`
- Source selected: the provisional CMP reference answer at commit `c5c757b`
- Executable-source changes from the selected CMP answer: none
- Candidate-handoff changes: the product README is candidate-facing and comments referring to unavailable feasibility documents are normalised

## Reference-answer boundary

Reference-answer construction and matching are owned by a separate annotator. No AUT reference answer is frozen or included by this task commit.

## Verification

- `go test ./...` from `B/customer-system/server`: passed
- `go vet ./...` from `B/customer-system/server`: passed
- Candidate JSON documents: parsed successfully
- Candidate and project-contract YAML documents: parsed successfully
- Effective-slice selectors: every selector matched and no provision acquired two owners
- Relation endpoints: every selected source and target provision matched the declared source or target owner
- Evaluator-owned files: unchanged

## Digest method

For each tree, files are sorted by path relative to the episode directory. SHA-256 is calculated for each file. SHA-256 is then calculated over lines of the form `<digest><two spaces><relative path><newline>`. Generated build output and Git metadata are absent.

Any candidate-facing edit invalidates the candidate-package digest. Any edit under `B/customer-system/` invalidates the starting-tree digest. Replace this manifest as part of a deliberate re-freeze; do not edit a digest in isolation.
