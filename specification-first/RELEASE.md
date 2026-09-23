# Provisional specification-first reference cut through the CMP record-composition exemplar

Release record version: 2026.2

Audience: benchmark authors and reviewers

Candidate distribution: excluded

Status: provisional benchmark-author material

This record does not establish or amend task separation. The responsible annotator's chain tables remain authoritative. Each task is committed as a complete package so that its candidate input, author record, baseline snapshot, and reference answer can be reviewed without checking out another task commit.

## 1. Included episodes

This provisional reference cut contains `C311-REF-FND`, `C311-REF-SYS`, `C311-REF-DATA`, and the provisional `C311-REF-CMP` record-composition exemplar.

FND, SYS, and DATA were constructed from the corresponding current cumulative allocations. CMP materialises a coherent record-composition contract for review without amending, replacing, or claiming completion of the CMP allocation maintained by the task-allocation annotator.

For each episode, candidate input is exactly `B/`, `R/`, `runtime/`, and `annexes/`. The adjacent `authoring/` and `ref-answer/` directories are excluded from candidate input.

## 2. Release boundary

CMP is the last episode included because its record-composition package meets the provisional reference conditions used here:

1. the predecessor product tree is materialised under `B/customer-system/`;
2. B describes that frozen tree;
3. R and every normative annex are self-contained and versioned;
4. an author-side reference answer exists and conforms to the published candidate specification;
5. an author manifest records the relevant product states; and
6. known specification contradictions found in review have been resolved.

Episodes after CMP are excluded. Their presence elsewhere in the research workspace does not make them part of this release.

## 3. Reference-answer policy

The reference answers are compact conformance witnesses. They must satisfy the candidate-facing specification and preserve the predecessor behavior incorporated by the work order. They need not reproduce unrelated source, architecture, or functionality from the development reference repository.

The reference answers and manifests are author material. A candidate receives no reference answer, provenance map, evaluator case, score, or hidden-test description.

## 4. Evaluation boundary

This reference cut does not modify `compressed-chains/*/evaluation/` or settle evaluator-owned scoring. It records behavior to be implemented; evaluator construction, provision selection, blind runs, and score calibration remain a separate workstream.

## 5. Existing material replaced or superseded

The specification-first FND files already present on the pull-request branch have been updated from the reviewed source package. The obsolete empty `B/effective-requirements.md` has been removed because the candidate-facing inherited-requirements checklist was withdrawn. FND is product-greenfield, so its work order carries every binding obligation.

The FND S1 manifest and delta previously carried an older hash for `DELIVERY-NOTES.md`. They have been re-frozen to the file that is actually present in the FND reference answer and the byte-identical SYS baseline.

The specification-first episodes do not replace or silently rewrite the older cumulative B, reference-answer, or evaluation trees under `compressed-chains/`. Where those older packages differ, the episode task records identify the specification-first baseline and scope.

The provisional CMP package replaces no evaluator material. Its starting tree is selected from the DATA reference answer, with the carried README normalised from author-facing witness wording to supplied-delivery wording. Its reference witness began as an independent feasibility implementation and was revised against the published CMP contract; the feasibility implementation itself is not treated as specification authority.

## 6. Release checks

- The FND reference answer is byte-identical to the SYS candidate baseline.
- The SYS reference answer is byte-identical to the DATA candidate baseline.
- The delivered Go tests and `go vet` pass for the FND, SYS, DATA, and CMP reference answers.
- The FND and SYS manifests match their product trees.
- All DATA and CMP digests reproduce from the method in their package manifests.
- Every JSON file under this release parses successfully.
- The contract-slice verifier passes for 986 uniquely annotated provisions.
- `git diff --check` is clean.
- No evaluator-owned path is changed, and `ambiguity-decision.md` is absent.

## 7. Provisional contract-slice verifier state

Integration of the newer PR tip exposed provisions that had been annotated in the durable contracts but omitted from the machine-readable owner map. To keep the verifier usable for reviewing these exemplars, the provisional map currently associates them with the first chain responsible for the corresponding product surface. This is not a task-separation decision and may be replaced by the responsible annotator:

- FND owns the composed-deployment and uptime exclusions, delivery notes, execution-frame rules, and the initial published-help seed;
- SYS owns seeded accounts, constituents, audit history, and seed credentials;
- WEB owns the native-mobile exclusion and supported-browser boundary; and
- C311 owns survey and CivicWorks exclusions, custom fields on City311 entities, and service-request seed records and numbering.

The selector verifier now distinguishes exact IDs from wildcard prefixes. Previously it removed the last character from every selector, causing an exact selector such as `SYS-2.4.1` to match the entire neighbouring section.
