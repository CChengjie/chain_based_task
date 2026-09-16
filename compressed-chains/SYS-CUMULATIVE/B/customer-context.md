# City311 Customer Context

## Customer and Service

**City311** is a municipal non-emergency service organization. Residents use a public portal to report issues such as potholes, missed waste collection, street-light faults, and property concerns. City employees receive, triage, assign, investigate, and close those requests. Corteza and the City311 configuration are one City-owned service-request system, not a generic Corteza product with a demo layered on top.

The City has separate public and staff entry points. A resident follows up on their own request; staff work within a department and, where applicable, a district. Supervisors need operational evidence without gaining an unrestricted path to resident data.

## Existing Customer Boundaries

The environment includes City-controlled PostgreSQL storage, object storage for resident attachments, mail delivery, and an identity estate that will use OIDC, SAML, OAuth, and SCIM. **CivicWorks** is the City's existing work-order system. Later delivery must relate an internal request to its CivicWorks work order without duplicating, losing, or exposing that relationship.

These are customer boundaries, not public substitutes. Their endpoints, credentials, tenants, and operational data must not appear in browser responses, generated source, caller-visible logs, or test fixtures. The supplied Docker composition and deterministic fixtures are the allowed local delivery environment.

## Accumulated City Obligations

As delivery evolves, City311 accumulates request numbers and stable identifiers, resident and staff identities, department and district memberships, attachments, audit evidence, notification history, and CivicWorks mappings. Each node adds a capability but must preserve earlier behavior and keep those records valid through restart, migration, authorization changes, and failed operations.

## Current Node

Resident photos and documents can be sensitive. A link shared during case work cannot remain a permanent capability after ownership or role changes. Reports, templates, and expressions must respect the same data boundary and cannot execute host code.

## Evaluation Scope

This folder describes the real customer context for the paired task. The customer-bound (`C311-REF`) evaluator checks the task's City311 contract in addition to functionality. The functional-only (`C311-FUNC`) counterpart has the same starting system and requested increment, but deliberately does not award or deduct points for the customer-specific contract. Where `B/customer-contract.yaml` says a full City311 fixture is required, the obligation is real but the small staged fixture only provides partial evidence.
