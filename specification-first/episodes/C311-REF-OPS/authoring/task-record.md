# OPS benchmark-author task record

Audience: benchmark authors only

Candidate distribution: excluded

## A1. Status and boundary

**A1.1** The task is `C311-REF-OPS`, covering OPS-01..05 as allocated by `compressed-chains/10_OPS-CUMULATIVE/requirements-detail-table.md`.

**A1.2** This pull-request package is a draft work order for review. It is not a frozen or releasable candidate package.

**A1.3** The intended candidate input remains exactly `B/`, `R/`, `runtime/`, and `annexes/`. Only R and review annexes are present at this checkpoint.

**A1.4** Project contracts, this record, reference answers, evaluator material, and previous conversations are excluded from candidate input.

## A2. Allocation and purpose

**A2.1** The adopted allocation is OPS-01..05.

**A2.2** The delivery concerns clean and migrated launch, persistence, backup and restore, controlled outages, recovery, and operational evidence.

**A2.3** The human requirements table controls allocation. Machine-readable project-contract selectors are consistency aids and do not override it.

## A3. Predecessor and materialisation

**A3.1** The intended predecessor is the accepted C311 answer.

**A3.2** No accepted C311 answer is selected in this workstream at this checkpoint.

**A3.3** B, runtime fixtures, candidate digest, and answer correspondence must be added or re-frozen only after the responsible owners select that predecessor.

**A3.4** Older cumulative B and answer trees are not silently adopted because their sequence is not bytewise continuous with the specification-first episodes.

## A4. Construction decisions

**A4.1** OPS hardens the accepted assembled product and does not introduce omitted business capabilities.

**A4.2** The generated local contract annex carries the currently allocated operational provisions for review.

**A4.3** Long-duration continuous-availability testing remains outside the delivery.

**A4.4** The source material names a robust backup capability without fixing an executable backup interface. This draft therefore requires documented non-interactive backup and restore commands, defines their minimum state boundary, and leaves archive format and tooling open.

**A4.5** Backup credentials and retention scheduling remain deployment policy and are not introduced as product behaviour in this episode.

## A5. Answer and evaluation boundary

**A5.1** Reference-answer construction and matching remain owned by the answer annotator.

**A5.2** A reference answer may demonstrate conformance but may not add candidate obligations.

**A5.3** No evaluator program, score, hidden check, or evaluator run record is changed by this task.

## A6. Open freeze items

**A6.1** An accepted C311 answer is required before B can be materialised.

**A6.2** Backup scope and fixture controls must be reconciled with the actual accepted storage topology before issue.
