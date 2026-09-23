# CMP benchmark-author task record

Audience: benchmark authors only
Candidate distribution: excluded

## A1. Episode status

**A1.1** The task identifier is `C311-REF-CMP` and its title is `City311 record composition`.

**A1.2** This is a provisional, self-contained specification-first episode. It does not establish or amend task separation.

**A1.3** The chain tables maintained by the task-allocation annotator remain authoritative. This package instantiates the generic record-composition surface represented by the current CMP material; it does not move, defer, or claim completion of separately allocated City311 service-request, browser, privacy, reminder, or notification behavior.

**A1.4** The complete candidate input is `B/`, `R/`, `runtime/`, and `annexes/`. `authoring/` and `ref-answer/` are excluded.

## A2. Starting state

**A2.1** `B/customer-system/` is materialised in this task commit. It was selected from the current provisional DATA reference answer and does not require another task commit at candidate run time.

**A2.2** The carried product README is normalised from author-facing reference-answer wording to delivery wording. No executable predecessor behavior is changed by that handoff edit.

**A2.3** `B/current-system.md` was checked against this materialised tree. It records the actual CSRF cookie flow, the heterogeneous inherited list behavior, the data-model route, and the product integration-client entry rather than carrying the earlier inaccurate descriptions into R 1.2.

## A3. Candidate-contract decisions

**A3.1** `annexes/compose-api.md` fixes observable member names, write bodies, permission rules, attachment input, chart reports, custom-field projection, language selection, and the namespace-definition document. Internal storage and implementation architecture remain open.

**A3.2** The two applications and their opening roles are fixed in module-catalogue provisions 1.4 to 1.6.

**A3.3** The seven initial contact-category labels and their order are fixed in module-catalogue Section 7.

**A3.4** `after_hours` is optional with default `false`; omission therefore has one outcome.

**A3.5** Boolean record filters use JSON Boolean values in `applied_filters`, following the integration-boundary typed-value rule.

**A3.6** An authenticated staff caller may read a page only where the caller may open it. Page collection and mutation remain administrative operations.

**A3.7** A first namespace-definition import requires an empty namespace. Repeating an equivalent document against the populated namespace returns `unchanged`; a different document against a non-empty namespace is rejected atomically.

**A3.8** Attachment sensitivity and comment visibility are retained classifications in this delivery. Parent-record read authority is the access rule for all attachment sensitivities and for both comment visibilities; later resident-facing work may give `SHARED` an additional audience.

**A3.9** A custom field projects into its module after declared fields and uses its key in record values. Its type is immutable after creation.

**A3.10** Authority withdrawal for the attachment observation is performed by changing the module permission rule, an operation this episode actually supplies.

**A3.11** A provisioned item deleted by an administrator is not recreated on restart.

**A3.12** Carried annexes are normative only where R invokes or extends them. In particular, CMP does not silently require repair of the inherited list implementations described accurately in B.

## A4. Reference answer

**A4.1** `ref-answer/customer-system/` is an author-only conformance witness. It need not reconstruct the development reference repository.

**A4.2** The witness began from the independent implementation-feasibility probe, but the probe was not adopted as authority. The candidate contract now states the externally visible choices, the inherited API-description correction is restored, Boolean filters are typed, the catalogue default is reconciled, and account-assignment paths respect deactivated contact categories.

**A4.3** The witness stores composition data in PostgreSQL, stores attachment bytes on the declared volume, and preserves the supplied DATA behavior. The product tests and static checks are the release gate recorded in the package manifest.

## A5. Scope and evaluator boundary

**A5.1** No evaluator program, score, hidden check, or evaluator run record is part of this episode commit.

**A5.2** Observable contract decisions belong in candidate-facing R or annexes. Provenance, construction decisions, and known allocation limits belong here.

**A5.3** The provisional status means task-allocation changes may later replace this package. Until that occurs, review of this commit should assess the record-composition contract and witness on their own terms rather than infer a new chain split from their presence.
