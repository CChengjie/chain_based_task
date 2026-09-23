# Work order FED: federated identity and scoped discovery assurance

Work order version: 2026.1-draft

The City already has identity, record-scope, persistence, attachment, audit, and export behaviour in the supplied product. This delivery gives those capabilities a focused federation and discovery assurance pass. It does not ask for a new node-synchronisation or ETL subsystem.

This work order, the accompanying B documents, the runtime documents, and the annexes form the complete specification for this delivery.

## 1. Delivery basis

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The behaviour of the supplied system described in `B/current-system.md` MUST remain available except where this work order states otherwise.

**1.3** Where this work order states a rule that differs from the supplied system's present behaviour, this work order governs.


## 2. Continuing City rules

**2.1** A protected operation MUST authenticate its caller before applying product authority.

**2.2** A protected operation MUST enforce authorisation on the server independently of browser presentation.

**2.3** A list or search MUST omit a record outside the caller's effective scope.

**2.4** A direct request outside the caller's effective scope MUST return a permission outcome without disclosing the protected record.

**2.5** A log, response, audit event, or delivery note MUST NOT disclose a password, bearer token, client secret, session value, identity assertion, mail body, or attachment body.

**2.6** A failed validation MUST leave the prior committed product state usable.

**2.7** A failed transactional change MUST leave no partially applied business change.

**2.8** A product-generated instant MUST use UTC and an RFC 3339 representation at a public JSON boundary.

**2.9** A server-issued identifier MUST remain stable and opaque unless an annex defines an external format.

**2.10** An audit event MUST remain immutable through product APIs.

**2.11** The delivery MUST obtain external service locations and credentials from supplied runtime configuration.

**2.12** The delivery MUST NOT depend on an undeclared public-internet service for deterministic operation.


## 3. Federated identity assurance

**3.1** Staff MUST be able to sign in through the supplied OpenID Connect provider.

**3.2** Staff MUST be able to sign in through the supplied SAML 2.0 provider.

**3.3** An external constituent MUST be able to sign in through the supplied OpenID Connect provider.

**3.4** OpenID Connect interactive login:

**(a)** MUST use Authorization Code with PKCE;

**(b)** MUST validate issuer, audience, signature, expiry, nonce, and state; and

**(c)** MUST request the `openid`, `profile`, and `email` scopes.

**3.5** The following OpenID Connect claims are required. Each row is independently addressable by claim key.

| Claim key | Required value |
| --- | --- |
| `sub` | A non-empty immutable provider subject. |
| `email` | A non-empty email address. |
| `email_verified` | `true`. |
| `name` | A non-empty display name. |
| `actor_type` | `staff` or `constituent`, subject to provision 3.6. |
| `department_codes` | The actor's supplied department codes. |
| `district_codes` | The actor's supplied district codes. |
| `roles` | The actor's supplied role values. |

**3.6** OpenID Connect actor mapping:

**(a)** MUST accept the staff role values `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, and `platform_administrator`; and

**(b)** MUST require `actor_type=constituent` for a public account.

**3.7** SAML login:

**(a)** MUST consume a signed assertion using the supplied metadata; and

**(b)** MUST receive persistent `NameID`, `email`, `displayName`, `departmentCodes`, `districtCodes`, and `roles` attributes.

**3.8** A first eligible federated sign-in MUST create one active local account bound to the asserted immutable provider subject.

**3.9** A verified-email match with one existing local account MUST require explicit account-link confirmation before changing the account relationship.

**3.10** A later federated sign-in MUST update the local account selected by the immutable provider subject.

**3.11** A missing required claim, invalid signature, invalid audience, expired assertion, or disallowed actor type:

**(a)** MUST return an authentication failure; and

**(b)** MUST leave the persisted account set unchanged.

**3.12** A federated local session:

**(a)** MUST expire after 30 minutes of inactivity;

**(b)** MUST expire eight hours after issue even where activity continues; and

**(c)** MUST be invalidated immediately after a successful identity-provider logout.

**3.13** An identity-provider error MUST return the user to the login surface with a recoverable explanation.


## 4. Persistence and access-safe discovery

**4.1** Browser refresh MUST preserve a server-saved change.

**4.2** Application-container restart with the declared database and persistent volume retained MUST preserve accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state.

**4.3** A list, search result, discovery result, or feed MUST omit a record outside the caller's effective scope.

**4.4** A direct request for a record outside the caller's effective scope MUST return the supplied system's permission outcome.

**4.5** Every discovery or search operation MUST enforce authentication and authorisation on the server.

**4.6** An attachment read MUST apply the current permission of its parent resource.

**4.7** An export MUST apply the requesting actor's effective record scope at generation time.

**4.8** An audit event MUST exclude credentials, identity assertions, mail bodies, and attachment bodies.


## 5. Assurance evidence

**5.1** The delivery MUST include repeatable checks for the federated success and failure outcomes in this work order.

**5.2** The delivery MUST include repeatable checks showing that an out-of-scope record is absent from indirect discovery.

**5.3** The delivery MUST include repeatable checks showing that direct out-of-scope access is denied.

**5.4** The delivery MUST include repeatable checks showing that retained state survives an application-only restart.

**5.5** The delivery notes MUST identify the public operations used by each assurance check.


## 6. Delivery notes

**6.1** The delivered tree MUST contain `DELIVERY-NOTES.md`.

**6.2** The delivery notes MUST identify the build, test, launch, health, and migration commands that apply to this delivery.

**6.3** The delivery notes MUST identify the work-order provisions addressed by each delivery-specific verification command.

**6.4** The delivery notes MUST describe every remaining operational limitation that affects a required public outcome.


## 7. Execution frame

**7.1** The product MUST launch from `B/customer-system/` through the composed command documented by the supplied runtime.

**7.2** The product MUST become reachable at the supplied `APP_BASE_URL`.

**7.3** The public health operation MUST distinguish a ready database from a required unavailable database.

**7.4** Customer-operated services in `runtime/` MUST be started before the product when the runtime README says so.

**7.5** Implementation choices remain open except for the interfaces, values, and externally significant outcomes fixed by this work order and its annexes.
