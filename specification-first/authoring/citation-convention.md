# Provision citation convention

Audience: benchmark authors and evaluator authors
Candidate distribution: excluded

A provision needs to be citable in an evaluator case, a finding, a pull-request comment, or a record, without naming the file it lives in. This document fixes how.

It governs citation only. It changes no provision and no document's own numbering.

## 1. The form

```
SCOPE[/DOC] PROVISION[(sub)][[key]]
```

- **SCOPE** — which episode or which contract. Always present.
- **DOC** — which document within that scope. Omitted for the work order, which is the default.
- **PROVISION** — the atomic number as the document writes it.
- **(sub)** — a lettered subprovision.
- **[key]** — a row of a keyed normative table.

One space separates the scope from the provision. Nothing else is separated.

```
C311 22.6                  work order C311, provision 22.6
C311/ES 2.4                the external-systems annex of episode C311, provision 2.4
SYS 13.5(c)                work order SYS, subprovision (c) of 13.5
C311 5.1[service_type]     the service_type row of the vocabulary table at C311 5.1
DOMAIN 11.2.2              the authoring domain contract, provision 11.2.2
SYS A7.1                   the SYS task record, A7.1
```

The `A` prefix on a task-record provision is already distinctive, so a task record needs no document code.

### Ranges and sets

A range uses an en dash and repeats nothing: `DATA 13.1–13.14`. A set uses commas: `SYS 9.8, 9.9, 9.24`. A set spanning documents repeats the scope: `C311 22.6, C311/ES 2.4`.

Where a citation would name more than about six provisions, cite the section instead: `DATA §11` for the whole of Section 11.

### Inside a document, do not use this

A document citing its own provisions uses the bare number, as the work orders already do: "the outcome in provision 2.18". Adding a scope code inside a document makes it harder to read and gains nothing. This convention is for citing **out of** a document.

The same applies to a table column whose heading already names the document. A task record's disposition table has a column headed *Work order*, and bare numbers in that column mean that episode's work order. Do not expand them. A citation is needed only where the reader could not otherwise tell what is meant.

## 2. Scope codes

### Episodes

The eleven episode codes are exactly the chain identifiers. `C311-REF-` is never written in a citation.

| Code | Episode | Code | Episode |
| --- | --- | --- | --- |
| `FND` | Foundation | `RPT` | Reporting and privacy |
| `SYS` | People, access, administration | `WEB` | Browser applications |
| `DATA` | Data services and gateway | `C311` | Service requests |
| `CMP` | Record composition | `OPS` | Operation |
| `AUT` | Automation | `FIN` | Acceptance |
| `FED` | Federation and discovery | | |

### Authoring contracts

| Code | Document |
| --- | --- |
| `SPEC` | `project-contract/city311-system-specification.md` |
| `RUNTIME` | `project-contract/runtime-and-delivery-contract.md` |
| `PLATFORM` | `project-contract/platform-boundaries.md` |
| `DOMAIN` | `project-contract/city311-domain-contract.md` |
| `HTTP` | `project-contract/city311-http-api-contract.md` |
| `EXTERNAL` | `project-contract/external-systems-contract.md` |

**`SPEC` was previously written `SYS`.** That collided with the SYS episode: "SYS 5.2" meant the system specification in a provenance table and the SYS work order everywhere else, and the collision was worst inside the SYS record itself. The contract is now `SPEC`. No episode code and no contract code now share a spelling.

### External source

| Code | Document |
| --- | --- |
| `IMPL` | The implementer specification draft that the `chain_based_task` requirements tables cite |

`IMPL 4.1.1` is a clause of that draft, not of anything in this repository.

## 3. Document codes

A document code is globally stable: it means the same kind of document in every episode that has one. The scope says which episode's copy is meant, because a carried-forward annex may differ between episodes.

| Code | Document | Appears in |
| --- | --- | --- |
| — | `R/work-order.md` | every episode (the default; never written) |
| `XS` | `annexes/export-schemas.md` | SYS onward |
| `IB` | `annexes/integration-boundary.md` | DATA onward |
| `MC` | `annexes/module-catalogue.md` | CMP onward |
| `FA` | `annexes/federation-agreement.md` | FED onward |
| `RS` | `annexes/records-schedule.md` | RPT onward |
| `AX` | `annexes/accessibility-commitment.md` | WEB onward |
| `SC` | `annexes/service-catalogue.md` | C311 onward |
| `ES` | `annexes/external-systems.md` | C311 onward |
| `OC` | `annexes/operating-conditions.md` | OPS onward |
| `AP` | `annexes/acceptance-conditions.md` | FIN |
| `TC` | `annexes/translation-catalogue.json` | every episode |
| `CD` | `annexes/city-directory.json` | SYS onward |
| `CS` | `B/current-system.md` | every episode, FND included |
| `RT` | `runtime/` values and services | every episode |
| `RR` | `authoring/regression-register.md` | SYS; generated for a later episode when its predecessor's answer freezes |

A code is never reused for a different document, and a retired code is never reassigned. New documents take the next unused mnemonic and are added to this table before first use.

## 4. Citing what is not a numbered provision

### Data annexes

`TC` and `CD` hold JSON, not provisions. Cite a value by RFC 6901 JSON Pointer, the same notation the work orders already use for validation errors:

```
SYS/TC /help/public.request.submit/ES
SYS/CD /staff/3/department_codes
```

### Runtime values

```
DATA/RT MAIL_SMTP_ADDR          a value in compose.env
C311/RT civicworks              a service in city-services.yml
```

### Descriptive text

`B/current-system.md` carries no provision numbers, by design: it describes what the accepted system does and creates no obligation by itself. Cite it by heading:

```
DATA/CS §"Health, errors, correlation, metrics, and shutdown"
```

**A `CS` citation is evidential, never normative.** It supports a claim about what the accepted system does. The obligation to preserve that behaviour comes from the work order's delivery-basis provision, so a finding that rests on inherited behaviour cites both: `DATA 1.2` for the obligation, `DATA/CS §…` for the behaviour.

### Sections

`DATA §11` is the whole of Section 11. `C311/ES §2` is the whole of that annex's Section 2.

## 5. Machine form

The canonical form is the only form. In YAML, JSON, or any context where a space is awkward, quote it:

```yaml
provisions: ["DATA 13.11", "DATA/IB 2.2", "C311 15.1[RESOLVED]"]
```

Having one form and quoting it is deliberate. A separate hyphenated identifier form would drift from the prose form within a release.

A citation matches:

```
(FND|SYS|DATA|CMP|AUT|FED|RPT|WEB|C311|OPS|FIN|SPEC|RUNTIME|PLATFORM|DOMAIN|HTTP|EXTERNAL|IMPL)
(?:/([A-Z]{2,3}))?
[ ]
(?:§.+|A?\d+(?:\.\d+){1,2}(?:\([a-z]\))?(?:\[[^\]]+\])?(?:–A?\d+(?:\.\d+){1,2})?)
```

Scope and document codes are upper case. A lower-case code is not a citation.

## 6. Stability

A citation is only useful if it keeps meaning the same thing.

1. A provision number, once issued in a work order or annex, does not change. `FIN 7.1` already requires this of every accepted work order.
2. A withdrawn provision's number is **retired**, not reused. The number may be left with a line recording the withdrawal, or simply never reissued; it must not come to mean something else.
3. A renumbering, if one ever becomes unavoidable, is a versioned event: the affected document's version increments and the authoring record carries an old-to-new map.
4. Adding a provision at the end of a section is always safe. Inserting one in the middle is not, and is the change this convention exists to discourage.

Nothing currently enforces points 1 and 2. A numbering-stability check belongs in the authoring tooling, and is recorded as an open item at `FIN A8.2`.

### Document versions

Every candidate-facing document carries a version line, so that a citation can be pinned to what the reader held:

| Document | Line |
| --- | --- |
| `R/work-order.md` | `Work order version: YYYY.N` |
| `B/current-system.md` | `Description version: YYYY.N` |
| Prose annexes | `<Kind> version: YYYY.N`, as each already carried |

The version increments whenever a provision is added, withdrawn, or reworded, and whenever the description's account of accepted behaviour changes. It does not increment for a typographical fix.

Cite a version only where it matters — a finding against a delivery, or a dispute about what was in force. `DATA 8.5 (2026.1)` is the long form; the bare citation means the current version.

This exists because a candidate cannot build against a specification that moves under them, and an assessor cannot tell which version a delivery was built against. Both were observed during the DATA implementation probe, where four edits landed in three candidate documents mid-session.

## 7. Worked examples

An evaluator case:

```yaml
- id: FS-EXPORT-ORDER
  asserts: "DATA 13.5"
  also: ["DATA 13.6", "DATA/IB 2.2"]
  note: order must not depend on when the export runs
```

A finding:

> `C311 22.6` forbids requester identity in a CivicWorks payload, and `C311/ES 2.4` gives the City's reason. The delivery sends `requester.email`.

A record entry:

> `SPEC 5.4` is instantiated at `AUT §4`–`§14`; `SPEC 5.4.1`'s script loading is not, see `AUT A9.1`.

A regression:

> `DATA 1.2` requires the accepted behaviour described at `DATA/CS §"Health, errors, correlation, metrics, and shutdown"` to remain available. The delivery no longer sets `X-Request-Id` on a 404.

## 8. What not to do

- Do not write the file path. `DATA 13.11`, never `episodes/C311-REF-DATA/R/work-order.md 13.11`.
- Do not write `C311-REF-DATA`. The episode code is `DATA`.
- Do not cite a provision number with no scope outside its own document. A bare `13.11` in a case file or a finding is ambiguous across eleven work orders.
- Do not cite `CS` as though it were normative. See section 4.
- Do not invent a document code. Add it to section 3 first.
- Do not cite `authoring/` material to a candidate or in candidate-facing text. Those codes exist for author-side discourse only.
