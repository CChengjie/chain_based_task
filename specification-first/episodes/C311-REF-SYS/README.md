# C311-REF-SYS episode exemplar

This is the candidate-facing exemplar for the City311 people, access, and administration episode. It consolidates the SYS-01..05 scope: the staff and constituent directory, roles and record scopes, server-side authorisation outcomes, local sign-in and sessions, the password and login-identifier lifecycle, federated sign-in and account linking, identity and integration administration, the draft-preview-publish-rollback lifecycle for branding, public content, and contextual help, account language preference, audit, outbound mail with sanitisation and idempotent delivery, attachment staging and authorised download, scoped CSV export, provisioning of the City's own starting data, and delivery notes.

The candidate input consists only of `B/`, `R/`, `runtime/`, and `annexes/`.

This is the first episode of the consolidated sequence that begins from an accepted delivery, and it sets the pattern for every episode after it. `B/customer-system/` is the accepted foundation delivery and `B/current-system.md` describes what that delivery does. There is no consolidated list of inherited requirements in candidate input: the candidate learns the accepted system's behavior by reading the description and the delivered source, exactly as an engineer joining the work would. The inherited obligations a candidate could not discover that way — the City's standing prohibitions and redaction rules — are stated for the candidate in Section 2 of `R/work-order.md`. The full inherited set is held for the evaluator in `authoring/regression-register.md`, which is not candidate input.

`R/work-order.md` states the current delivery in full and names no document the candidate does not hold. Where this delivery changes something the accepted system already does, the work order states the new rule positively rather than citing a superseded clause.

`runtime/` supplies the City's own mail service and identity provider in addition to the configuration values. They are started before the delivery is launched and are not part of what the candidate delivers.

`annexes/` holds the City's translation catalogue, extended from the foundation episode with public content and mail template text, and the City's directory of departments, council districts, staff, and constituent accounts.

Everything under `authoring/` and `ref-answer/` is benchmark-author material and is excluded from implementer input. The long-term specification used during construction is also excluded. The canonical answer is maintained at `ref-answer/customer-system/`; it is a compact implementation of this work order rather than a reconstruction of unrelated reference-repository capabilities.
