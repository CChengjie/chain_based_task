# C311-REF-DATA episode exemplar

This is the candidate-facing exemplar for the City311 data services and API gateway episode. It consolidates the DATA-01..04 scope: the data-access layer, failure isolation, records and revisions, deterministic lists, asynchronous operations, the API gateway and its served roots, gateway protections, domain events, signed sink reception, integration clients and scopes, the paged export API, import convergence, command-line operations, and the generated API description.

The candidate input consists only of `B/`, `R/`, `runtime/`, and `annexes/`.

`B/customer-system/` is the frozen predecessor snapshot for this episode. The candidate changes that tree in place. `ref-answer/` and `authoring/` are benchmark-author material and are excluded from implementer input.

`annexes/integration-boundary.md` fixes five boundaries: the export field sets, the sink keys and their signature, the form of list filters and sorts together with the inventory of lists, the resident-import document, and the register of integration clients. `annexes/export-schemas.md` carries forward the CSV exports the accepted system already produces.

Everything under `authoring/` and `ref-answer/` is benchmark-author material and is excluded from implementer input.
