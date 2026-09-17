# FED-01 source clauses

Node increment: federation node registration, trust handshake and node permissions.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| none for Corteza federation-node registration/trust | NO DIRECT SOURCE CLAUSE | City311 spec does not require Corteza-to-Corteza federation nodes, trust handshakes, or federation node permissions. |
| 7.5.1-7.5.4, 11.3.2-11.3.8 | Separate customer identity behavior; not this node's federation-node mechanism | City311 requires OIDC/SAML sign-in, validated claims, explicit account-link confirmation, safe failure, local session expiry/logout. Do not map these to generic data federation. |
| 4.3.3, 6.5.1 | PREREQUISITE/security constraint | Any exposed operation remains server-authorized independently of UI. |

No direct City311 behavior is scored for node handshake, remote-node trust, or generic federation ACL. Final ref retains identity-provider scenarios under the C311 identity node, not FED-01.
