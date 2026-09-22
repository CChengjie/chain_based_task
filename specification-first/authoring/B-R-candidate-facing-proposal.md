# Candidate-Facing B and R

## Purpose

This document describes how background material B and the current delivery request R are presented to an implementation agent. It is for benchmark-author use. It does not itself define benchmark provisions.

It supersedes the earlier informal proposal. Three decisions since that draft changed the model: episodes are consolidated one per cumulative chain; the consolidated list of inherited requirements is withdrawn from candidate input; and allocation to a chain is separated from instantiation in an episode.

The governing decision is unchanged: no benchmark-wide or long-term specification document is supplied to implementation agents. Each episode is independent and self-contained. The agent receives the repository state and everything needed to understand, implement, and be assessed on that episode.

Benchmark authors maintain a durable system specification and companion contracts internally. Those documents provide consistency, traceability, and advance interface design across the sequence. They are construction sources, not candidate authority.

## Status and task ownership

The episode exemplars and their reference-answer commits are provisional benchmark-author material. They demonstrate the specification system and may be revised when the task-allocation owner settles a boundary. A reference commit does not create, alter, or approve a task split.

The chain requirements tables remain the authority for task allocation and are maintained by the task-allocation owner. Specification authors consume that allocation; they do not infer a replacement split from the shape of the development reference repository or from a provisional reference answer.

Each task is committed as a self-contained package. Its commit includes the complete candidate-facing B, R, runtime material, and annexes, together with the author-side records and reference answer needed to review that task. A later task carries its own baseline snapshot. Reviewing, building, or packaging one task must not require checking out the reference commit for another task.

## Episode Granularity

One episode corresponds to one cumulative chain. `C311-REF-FND` consolidates FND-01..05; `C311-REF-SYS` consolidates SYS-01..05. The former node divisions survive only for allocation and traceability, in the author-only record.

The chain requirements tables in `chain_based_task` own the task split. Specification authors follow them and do not change them. Consolidation statements in a provisional exemplar describe the allocation consumed at the time of construction; they do not settle future separation work.

## Contract Model

### Author-only durable model

The authoring model describes the intended City311 product across the benchmark, in the semi-legal form of the implementer specification: definitions, ordinary explanatory prose, numbered sections, atomic provisions, and keyed normative tables.

Its purposes are to keep recurring product outcomes and interfaces consistent, identify dependencies before episodes are split, distinguish customer-supported commitments from benchmark-authored instantiations, map assertions to an adopted basis, and detect accidental change between episodes.

It may describe future capabilities. That future material is withheld from the candidate until an episode needs it. Reference-repository paths, source correlations, scoring rules, task-decomposition explanations, and reference-development history remain author-only.

### Author-only companion contracts

Authors maintain exact shared boundaries separately: APIs, events, runtime inputs, external protocols, controlled vocabularies, and role terminology. A boundary is settled before the first episode that implements or consumes it.

That master is never candidate-facing. For a dependent episode, authors either incorporate the applicable boundary into R, or ship the interface as an episode-local annex and cite it from R. Repeated text is checked against the master to avoid drift.

Internal package boundaries, helper APIs, database layout, and algorithms remain implementation choices unless the episode supplies an independent reason to constrain them.

### Allocation and instantiation

The chain tables *allocate* a provision to a chain. A provision is *instantiated* in an episode when the product surface it depends on exists there. Contract ownership says where a provision is defined, not which task must instantiate it.

An allocated provision that cannot yet be instantiated is deferred explicitly, and the author-side provision is retained for the delivery that introduces its surface. A deferred provision is never dropped silently. Each episode's record carries the deferral forward until it is instantiated.

Every allocated provision carries one of five dispositions in the author-only record:

| Disposition | Meaning |
| --- | --- |
| Instantiated | Specified in this work order and exercisable in this episode |
| Partly instantiated | Part of the allocated scope is specified here; the remainder is deferred |
| Observation-only | Present as a stated fact, not independently exercisable until a later surface exists |
| Deferred | Dependent surface absent; retained for the delivery that introduces it |
| Excluded as author-derived | Not traceable to a governing contract; excluded unless a contract adopts it |

## Candidate-Facing B

B answers one question: what system has the City supplied?

B is written descriptively. `current-system.md` records the supplied repository, how it is built and launched, how it behaves, its data and fixture state, its compatibility boundaries, and its limitations. `B/customer-system/` is the accepted answer to the preceding episode. R's delivery-basis provision incorporates the behavior described in B as the preservation obligation; B does not independently introduce a new feature merely by mentioning it.

**There is no candidate-facing consolidated list of inherited requirements.** The earlier model supplied `B/effective-requirements.md`; it is withdrawn. Two reasons. A consolidated schedule of already-accepted requirements is not an artefact any customer produces, so it fails the naturalness rule the work orders are held to. And inferring the implicit contract of an existing system is a substantial part of the work being measured; supplying that contract as a checklist turns regression avoidance into reading comprehension.

The inherited obligations are therefore split three ways:

| Destination | Contents | Candidate sees it |
| --- | --- | --- |
| `B/current-system.md` | Every discoverable positive behavior of the accepted delivery, as description | Yes |
| `R/work-order.md`, standing-rules section | The City's prohibitions and redaction rules | Yes |
| `authoring/regression-register.md` | Every inherited provision, numbered, with changed ones marked | No |

The carve-out is not a convenience. A prohibition cannot be recovered from source: reading a delivery end to end does not reveal that omitting cookie values from logs was required rather than incidental, because absence of a thing is not evidence of a rule against it. Scoring a candidate against an undiscoverable rule it was never given is an authoring defect, not a candidate failure. Prohibitions and redaction rules are therefore restated in R, in the customer's voice, as standing commitments.

Descriptive prose carries no provision numbers. Its account of accepted behavior is binding only through R's general preservation provision. Where the work order changes an inherited behavior or needs a more exact rule than the description supplies, it states the complete rule itself rather than citing an unavailable historical provision.

For later episodes the repository in B is the canonical answer to the preceding node, not a prior submission by a tested agent. Cumulative acceptance packages produced under the older packaging do not determine this baseline.

### B at a greenfield episode

A product-greenfield episode has nothing accepted before it. Its product tree contains no Corteza or City311 implementation; a repository README and housekeeping files may be present. Its R carries every binding provision, and it has no regression register.

## Candidate-Facing R

R is the current delivery instruction. It contains every binding rule needed for implementation and assessment in this episode, and names no document the candidate does not hold.

A useful form is:

1. delivery basis;
2. continuing City rules, being the standing prohibitions and redaction rules;
3. current functional and operational obligations;
4. exact interfaces, values, and side effects needed now;
5. delivery notes; and
6. the execution frame, stating how the delivery is launched and observed.

Binding effects use stable, episode-local atomic `x.y` provisions. Independently satisfiable effects receive separate provisions or lettered subprovisions. Numbering does not encode task divisions or evaluator cases.

### Atomicity and addressability

Atomicity follows the outcome an assessor can accept or reject independently, not the number of grammatical sentences. A numbered provision may introduce a related group, but each independently falsifiable rule in that group is a lettered subprovision. A normative table is atomic by its declared row key, and the work order says that those rows are independently addressable. A citation to the parent provision means the complete group; a citation to `x.y(a)` or `x.y[key]` selects one assessable rule.

A field list may remain one atom where the only meaningful outcome is whether one representation has the declared shape. It is split where fields carry independent behavior, authority, lifecycle, error, or side-effect rules. Explanatory consequences and examples remain unnumbered so that they do not appear to be additional obligations.

Before release, authors inspect every use of multiple normative verbs, every semicolon joining outcomes, and every normative table. `tools/verify-work-order-atomicity.mjs` enforces the mechanical part of that review: one normative verb per prose atom, contiguous lettered subprovisions, and explicit row addressability for normative tables. This is a drafting check rather than an evaluation change: evaluator authors remain free to combine atoms in a case, but they need not infer how to divide a compound provision.

Where this delivery changes something the accepted system already does, **R states the new rule positively rather than citing a superseded clause.** With the inherited list withdrawn, a citation would point at a document the candidate does not hold. This is also the more natural form: a customer says what it now wants, not which clause of a previous contract it is amending. The author-only register marks the changed provisions so that a required change is not read as a regression.

R states externally significant outcomes and constraints. It does not prescribe directories, packages, functions, tables, algorithms, or reference-implementation structure unless one is a genuine supplied or public interface.

R closes by saying that implementation choices are open except where it fixes an interface, a value, or an observable outcome. It does not enumerate the aspects it declines to constrain.

There is no requirement that every provision be observable. A work order stands in for a customer specification and may carry explanatory prose. Working around that is the evaluator's task, not a reason to strip the prose.

## Episode-Local Runtime and Annexes

Runtime material supplies the executable environment and values, and the City's own external services where the episode depends on them. A service the City already operates is supplied as the City's; the candidate is not asked to build one. The runtime states how those services are reached, and the execution frame in R states what is running before launch.

Annexes carry City-supplied reference material and exact interface artefacts: catalogues, directories, schemas. **An annex is normative material and uses the same atomic numbering as R**: numbered `x.y` provisions, unnumbered explanatory prose, and normative table rows addressable by their natural key. R cites annex provisions by number.

A complete interface document is not the default. An annex is added where an interface the episode instantiates would otherwise be under-specified, and it fixes only shapes the work order already requires. It introduces no interface for a deferred capability.

Structured formats remain appropriate where the artefact is itself consumed by the system or the environment: Compose files, schemas, environment values, protocol fixtures, seed data. Each is copied into the episode that relies on it.

## Fairness and Interpretation

Every behavior that can cause a candidate to fail needs a reasonable basis in that episode's R, runtime, annexes, or the supplied repository as described in `current-system.md`.

An inherited provision is scorable only where it is described in `current-system.md` or restated in R's standing-rules section. Anything in the register meeting neither test is not scorable at that node. This keeps the description from silently falling behind the register as the sequence lengthens.

Exact routes, fields, ports, values, and protocols are stated when another component, the supplied runtime, or an external party depends on them. Where an exact choice exists only to simplify assessment, authors use a less prescriptive observation or record an independent reason.

Ambiguity must not arise from an omitted external contract, an unresolved cross-episode reference, or contradictory copies. Before release, authors verify the candidate package in isolation, with no authoring source present.

## Candidate Package

```text
B/
  customer-system/               # the canonical answer to the preceding episode
  current-system.md              # descriptive; creates no obligation

R/
  work-order.md                  # the whole current delivery; cites nothing external

runtime/
  compose.env or episode values
  the City's own services, where the episode depends on them

annexes/                         # episode-local, atomically numbered
  catalogues, directories, schemas
```

Author-only material sits outside the package:

```text
authoring/
  task-record.md                 # construction, dispositions, deferrals, decisions
  regression-register.md         # inherited provisions, with changed ones marked
  manifests
```

Reference answers, evaluation programs, authoring specifications, source correspondence, and future task material are excluded from the package. Evaluation results, scoring material, and harness records are author-side only and do not appear in specification deliverables.

## Stability and Amendments

The author-only master remains the consistency baseline across episodes. Candidate authority is episode-local.

Where an episode changes an accepted obligation, its R states the complete new rule and the author-only register marks the changed provision. The next episode's register incorporates the replacement and drops the superseded text. Earlier episodes remain governed by their own supplied material.

Where an episode defers an allocated provision, its record states the governing contract clauses, the blocking surface, and the delivery expected to instantiate it. The later episode's record restates the deferral until it is discharged.

## Citing a provision

Provisions are cited without naming the file they live in. The scheme is fixed in `specification-first/authoring/citation-convention.md`: a scope code, an optional document code, and the provision, as in `DATA 13.11`, `C311/ES 2.4`, `SPEC 5.4`, `SYS A7.1`.

Three points matter to this document. The work order is the default document, so an episode code and a number is the common case and the shortest. A document carries on citing its own provisions bare; the scheme is for citing out of a document. And `B/current-system.md` is citable but evidential only — the obligation to preserve inherited behaviour comes from R's delivery-basis provision, so a finding that rests on it cites both.

The authoring system specification is cited `SPEC`. It was formerly `SYS`, which collided with the SYS episode.

Every candidate-facing document carries a version line — `Work order version:`, `Description version:`, or the annex's own — incremented whenever a provision changes. A candidate cannot build against a specification that moves under them, and an assessor cannot tell which version a delivery was built against.

## Open Questions

- What mechanism detects a deferred provision that is never instantiated? Nothing in the current material would catch a silent loss.
- How is `current-system.md` kept from falling behind the register as the sequence lengthens, given that scorability now depends on it?
- When is an interface small enough to state in R, and when should it be an annex?
- Should a closed vocabulary carry values no surface in that episode can produce?
