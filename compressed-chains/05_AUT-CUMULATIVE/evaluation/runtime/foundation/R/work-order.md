# Work order SYS: City311 people, access, and administration

Status: current delivery

Work order version: 2026.2

The City has accepted the server foundation and now requires the layer on which every later City311 capability depends: the City's staff and the residents who hold accounts, the roles and scopes that decide who may do what, the ways people sign in and look after their credentials, the administrative control of the public brand, content, and help, the record of who changed what, the City's outbound mail, and the handling of files people attach.

This work order, the accompanying B documents, the runtime documents, and the annexes form the complete specification for this delivery.

The City operates its own mail service and its own identity provider. Both are supplied with this delivery in `runtime/`. The City has also supplied its directory of departments, council districts, staff, and resident accounts as `annexes/city-directory.json`, and its translation catalogue, extended with the City's public content and message wording, as `annexes/translation-catalogue.json`. The exact shape of the City's exports is fixed in `annexes/export-schemas.md`.

## 1. Delivery basis

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The behavior of the supplied system described in `B/current-system.md` MUST remain available except where this work order states otherwise.

**1.3** Where this work order states a rule that differs from the supplied system's present behavior, this work order governs.

## 2. Continuing City rules

These are standing City rules. The supplied system already observes them, and the City expects it to go on doing so. They are set out here because they are commitments the City holds its supplier to rather than features that can be read off the delivered source, and because this delivery introduces material they must now also cover.

**2.1** The source build MUST NOT obtain a prebuilt City311 or Corteza product executable as a substitute for compiling the delivered product source.

**2.2** The server image build MUST NOT read files outside the delivered tree.

**2.3** Configuration for a capability scheduled after this delivery MUST NOT prevent the server from becoming healthy.

**2.4** `GET /healthz` MUST NOT return HTTP 200 before migrations and provisioning have completed.

**2.5** Public health responses MUST exclude build identity.

**2.6** A health response reporting a dependency outage MUST exclude database credentials and connection strings.

**2.7** A public error MUST exclude runtime credentials, connection strings, stack traces, and absolute server file paths.

**2.8** Ordinary logs MUST exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces, and absolute server file paths.

**2.9** A metrics `path` label:

**(a)** MUST use a bounded route value; and

**(b)** MUST NOT contain a query string or an unmatched caller-supplied path.

**2.10** Metric names, values, and labels MUST exclude runtime credentials, connection strings, request bodies, cookie values, authorization values, and constituent-supplied data.

**2.11** Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace provisioned content.

**2.12** The startup diagnostic MUST exclude the input value and every runtime credential value.

**2.13** The exclusions in provisions 2.7, 2.8, and 2.10 MUST also cover the personal details, message bodies, and file contents introduced by this delivery.

## 3. Composed deployment and City services

The City's mail service and identity provider run outside the product. The City starts them before the product is launched and reaches them on a shared network.

**3.1** The `application` service MUST join the external network named by the supplied `CITY_NETWORK` value.

**3.2** The `application` service MUST receive every active input named in provision 4.1.

**3.3** The composed deployment MUST NOT define a mail service or an identity provider of its own.

**3.4** The application MUST reach the City's mail service at the supplied `MAIL_SMTP_ADDR` value.

**3.5** The application MUST reach the City's identity provider at the supplied `OIDC_ISSUER_URL` and `SAML_METADATA_URL` values.

## 4. Startup configuration

**4.1** The application MUST read the following active inputs when its process starts. Each row is independently addressable by input name.

| Input | Required form |
| --- | --- |
| `APP_BASE_URL` | An absolute `http` or `https` origin with a host and without user information, query, or fragment. |
| `HTTP_ADDR` | A TCP host-and-port listen address whose port is between 1 and 65535. |
| `DATABASE_URL` | An absolute `postgres` or `postgresql` URL containing a host and database name. |
| `LOG_LEVEL` | One of `debug`, `info`, `warn`, or `error`. |
| `HTTP_METRICS` | The Boolean value `true`. Any other value is malformed in this delivery. |
| `HTTP_METRICS_NAME` | A non-empty service label. |
| `HTTP_METRICS_USERNAME` | A non-empty metrics credential. |
| `HTTP_METRICS_PASSWORD` | A non-empty metrics credential. |
| `SESSION_SECRET` | A non-empty session-signing secret of at least 32 characters. |
| `SEED_STAFF_PASSWORD` | A non-empty initial password for each provisioned City account. |
| `MAIL_SMTP_ADDR` | A TCP host-and-port address whose port is between 1 and 65535. |
| `MAIL_SMTP_USERNAME` | A non-empty mail credential. |
| `MAIL_SMTP_PASSWORD` | A non-empty mail credential. |
| `MAIL_SENDER` | An address in the `city.example` domain. |
| `OIDC_ISSUER_URL` | An absolute `http` or `https` origin and path identifying the City's OIDC issuer. |
| `OIDC_CLIENT_ID` | A non-empty client identifier. |
| `OIDC_CLIENT_SECRET` | A non-empty client secret. |
| `SAML_METADATA_URL` | An absolute `http` or `https` URL serving the City's SAML metadata. |
| `SAML_ENTITY_ID` | A non-empty service-provider entity identifier. |

**4.2** The application MUST complete syntactic validation of every active input before opening its HTTP listener.

**4.3** A missing or malformed active input MUST cause the application process to exit with a non-zero status.

**4.4** The diagnostic for a missing or malformed active input MUST be one JSON object containing `level` with value `error`, `component` with value `bootstrap`, `event` with value `config_invalid`, and `input` naming the invalid input.

**4.5** Failure to reach the City's mail service or identity provider MUST NOT prevent the application from becoming healthy.

**4.6** Failure to reach the City's mail service or identity provider MUST NOT terminate the running process.

## 5. Outbound connections and operational boundaries

**5.1** During normal execution, the application MUST make no network connection other than:

**(a)** its connection to the supplied `postgresql` service;

**(b)** its connection to the supplied mail service; and

**(c)** its connection to the supplied identity provider.

**5.2** A stored secret MUST NOT appear in a response of any product API except in the one-time issuance responses expressly required by provisions 11.25, 12.11, and 17.8.

**5.3** A stored secret MUST NOT appear in an ordinary log, a metric, or an audit record.

**5.4** In this work order, a stored secret means a password, a password hash, a session-signing secret, a mail credential, an identity client secret, an identity assertion, a reset token, a verification token, an account-link token, or an attachment token.

## 6. The City's people

The City's staff are listed in `annexes/city-directory.json`. Residents create their own accounts.

**6.1** The application MUST hold an account record for each person who can sign in.

**6.2** An account MUST carry:

**(a)** an opaque, immutable account identifier;

**(b)** an actor type with value `staff` or `constituent`;

**(c)** for a local account, a login identifier of 3 to 64 letters, digits, dots, underscores, or hyphens;

**(d)** a verified email address;

**(e)** a display name;

**(f)** a preferred language that is `EN`, `ES`, or `VI`;

**(g)** an active state; and

**(h)** a creation instant.

**6.3** A local login identifier MUST be unique across accounts.

**6.4** A local login identifier MUST be stored and compared in lowercase.

**6.5** A constituent account MUST also carry a contact category from the `contact_category` vocabulary in provision 19.4 and an email opt-out value.

**6.6** The application MUST expose public `POST /api/v1/accounts` accepting a JSON body containing `email`, `login_identifier`, `display_name`, and `password`.

**6.7** Registration MUST return the same HTTP 202 response whether the address is new or already belongs to a verified account.

**6.8** Registration MUST create an account only when neither the verified email nor the login identifier already belongs to an account.

**6.9** A registration body with a missing or malformed field, or with a password failing Section 10, MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.

**6.10** The application MUST expose `GET /api/v1/account/profile` to an authenticated caller, returning that caller's display name, verified email, preferred language, actor type, any local login identifier, and, for a constituent, contact category and email opt-out value.

**6.11** The application MUST expose `PATCH /api/v1/account/profile` to an authenticated caller, updating the supplied editable fields and retaining the omitted ones.

**6.12** The editable profile fields MUST be display name, preferred language, and, for a constituent, contact category and email opt-out value.

**6.13** A profile update MUST NOT change the login identifier.

## 7. Roles, departments, and districts

**7.1** The application roles and their record scopes MUST follow this table. Each row is independently addressable by its role key.

| Role key | Record scope | Principal authority in this delivery |
| --- | --- | --- |
| `public_visitor` | Public reads | Use public content, help, vocabulary, and account-entry operations. |
| `constituent` | Own account | Maintain own profile, credentials, language, and staged attachments. |
| `service_agent` | Assigned department and permitted council districts | Read scoped audit history and use the City's mail operations. |
| `supervisor` | Service-agent scope plus supervised staff | Service-agent authority within the supervisor's department. |
| `department_manager` | All records in the manager's department | Inspect and export audit events and contact addresses within the department. |
| `platform_administrator` | All departments and districts in the deployment | Administer branding, public content, contextual help, identity configuration, and integrations, and inspect and export deployment-wide audit events. |
| `workflow_designer` | Workflow definitions | No authority in this delivery beyond an authenticated session. Any staff authority comes from a separately held staff role. |

**7.2** Authority from one role MUST combine with authority from another role only where the table in provision 7.1 states that combination.

**7.3** A staff account MUST carry at least one role key from the `actor_role` vocabulary in provision 19.4.

**7.4** A staff account MUST carry at least one department code.

**7.5** A staff account MAY carry council district codes.

**7.6** A constituent account MUST carry the `constituent` role and no other role.

**7.7** A staff account's department membership MUST constrain the records that account can read.

**7.8** A staff account's district membership MUST constrain the records that account can read within the account's role.

**7.9** A list or search MUST omit a record outside the caller's effective scope.

**7.10** A direct read of the same out-of-scope record MUST return the outcome in provision 8.3.

**7.11** Changing an account's roles, department membership, district membership, or active state MUST take effect on the next authorisation check, including a check made through a session established before the change.

**7.12** A deactivated account MUST NOT establish a new session.

**7.13** An existing session of a deactivated account MUST fail its next authorisation check.

## 8. Authorisation outcomes

The City requires the server to make every authorisation decision when the operation is attempted. Hiding a control in an interface is a convenience, not a protection.

**8.1** The application MUST decide authority on the server when the corresponding operation is attempted.

**8.2** A protected operation attempted without a valid session or token MUST return HTTP 401 with `error` value `UNAUTHENTICATED`.

**8.3** A protected operation attempted by an authenticated caller without the required authority MUST return HTTP 403 with `error` value `FORBIDDEN`.

**8.4** A denied operation MUST change no stored record.

**8.5** An authenticated read of a record that does not exist MUST return HTTP 404 with `error` value `NOT_FOUND`.

**8.6** The application MUST expose `GET /api/v1/session` accepting an optional session.

**8.7** With a valid session, the response MUST use HTTP 200 and contain `actor_id`, `display_name`, `application_roles`, `department_codes`, `district_codes`, and `capabilities`.

**8.8** Without a valid session, the response MUST use HTTP 200 and contain the public-visitor projection.

**8.9** The `capabilities` value MUST list the stable capability names the caller may currently use.

**8.10** The `capabilities` value MUST NOT be the means by which authority is enforced.

## 9. Local sign-in and sessions

**9.1** The application MUST expose public `POST /api/v1/session` accepting a JSON body containing `login_identifier` and `password`.

**9.2** For local sign-in:

**(a)** the `login_identifier` value MAY be either the account's local login identifier or its verified email; and

**(b)** valid credentials for an active account MUST establish an authenticated session and return HTTP 200 with the projection in provision 8.7.

**9.3** An unknown login identifier and an incorrect password for a known account MUST produce the same public response.

**9.4** That response MUST use HTTP 401 with `error` value `UNAUTHENTICATED`.

**9.5** A session MUST be carried by the `city311_session` cookie.

**9.6** The `city311_session` cookie MUST use `Path=/`, `HttpOnly`, and `SameSite=Lax` or a stricter same-site value.

**9.7** The `city311_session` cookie MUST use the `Secure` attribute when `APP_BASE_URL` is an `https` origin.

**9.8** The `city311_session` cookie value MUST NOT disclose the login identifier, the account identifier, or a stored secret.

**9.9** A session MUST expire after 30 minutes without an authenticated request.

**9.10** A session MUST expire eight hours after it was established, whether or not it has been used.

**9.11** The application MUST expose `DELETE /api/v1/session` to an authenticated caller.

**9.12** Sign-out MUST revoke the supplied session.

**9.13** A revoked or expired session MUST be treated as absent by provision 8.2.

**9.14** Sign-out MUST NOT revoke another session of the same account.

## 10. Password and identifier lifecycle

**10.1** A password MUST contain 12 to 128 characters.

**10.2** A password MUST contain characters from at least three of uppercase letters, lowercase letters, digits, and symbols.

**10.3** A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is:

**(a)** `TOO_SHORT` for a password shorter than 12 characters;

**(b)** `TOO_LONG` for a password longer than 128 characters; and

**(c)** `INVALID_VALUE` for a password failing provision 10.2.

**10.4** A password MUST be stored so that the stored form cannot be used in place of the password.

**10.5** The application MUST expose `POST /api/v1/account/password` to an authenticated caller, accepting `current_password` and `new_password`.

**10.6** A password change MUST require the current password.

**10.7** A successful password change MUST make the superseded password unusable.

**10.8** A successful password change MUST revoke every other session of that account.

**10.9** A successful password change MUST retain the calling session.

**10.10** The application MUST expose public `POST /api/v1/auth/password-reset/request` accepting a JSON body containing `email`.

**10.11** That operation MUST return HTTP 202 with the same response for every address.

**10.12** An address belonging to an active account MUST receive one reset message.

**10.13** An address not belonging to an active account MUST receive no message.

**10.14** A reset token MUST be usable once.

**10.15** A reset token MUST expire 15 minutes after it is issued.

**10.16** Issuing a newer reset token for an account MUST make that account's earlier reset tokens unusable.

**10.17** The application MUST expose public `POST /api/v1/auth/password-reset/confirm` accepting `token` and `new_password`.

**10.18** An unrecognised token MUST return HTTP 422 with `error` value `INVALID_RESET_TOKEN`.

**10.19** A recognised but expired token MUST return HTTP 422 with `error` value `EXPIRED_RESET_TOKEN`.

**10.20** A successful reset MUST revoke every session of that account.

**10.21** A successful reset MUST send a security notification to the account's verified email.

**10.22** The application MUST expose `POST /api/v1/account/login-identifier` to an authenticated caller, accepting `login_identifier` and `current_password`.

**10.23** A login-identifier change MUST require the current password.

**10.24** A successful login-identifier change MUST retain the calling session and revoke every other session of that account.

**10.25** A successful login-identifier change MUST send a security notification to the account's verified email.

**10.26** A new login identifier already belonging to another account MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry with `code` value `DUPLICATE`.

**10.27** The failure in provision 10.26 MUST leave the login identifier and every session of that account unchanged.

## 11. Federated sign-in and account linking

The City's identity provider is the City's own. It is supplied with this delivery and it is the only identity provider this delivery uses.

**11.1** The application MUST expose public `GET /api/v1/auth/{provider}/start` for provider values `oidc` and `saml`.

**11.2** The application MUST expose public `GET /api/v1/auth/oidc/callback`.

**11.3** The application MUST expose public `POST /api/v1/auth/saml/callback`.

**11.4** OIDC sign-in MUST use the Authorization Code flow with PKCE.

**11.5** OIDC sign-in MUST request the scopes `openid`, `profile`, and `email`.

**11.6** OIDC sign-in MUST validate the issuer, the audience, the signature, the expiry, the nonce, and the state before any account is created or located.

**11.7** The required OIDC claims MUST be `sub`, `email`, `email_verified`, `name`, `actor_type`, `department_codes`, `district_codes`, and `roles`.

**11.8** An assertion whose `email_verified` claim is not true MUST NOT establish a session.

**11.9** SAML sign-in MUST consume signed assertions issued under the metadata at `SAML_METADATA_URL`.

**11.10** The required SAML attributes MUST be a persistent `NameID`, `email`, `displayName`, `actorType`, `departmentCodes`, `districtCodes`, and `roles`.

**11.11** A federated staff role value MUST be one of `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, or `platform_administrator`.

**11.12** A federated account whose `actor_type` is `constituent` MUST hold the `constituent` role and no other role.

**11.13** A first eligible federated sign-in MUST create one active account bound to the provider and the immutable subject.

**11.14** A later sign-in MUST locate that account by provider and subject.

**11.15** An invalid signature, issuer, audience, expiry, required claim, or actor type MUST leave the set of accounts unchanged.

**11.16** An invalid assertion MUST NOT establish a session.

**11.17** A verified federated email matching exactly one existing account MUST require an explicit confirmation before the identities are joined.

**11.18** Before that confirmation, the existing account and the federated identity MUST remain separate.

**11.19** Declining that confirmation MUST leave both accounts unchanged and establish no session.

**11.20** Confirming MUST bind the federated identity to the matched account and create no second account.

**11.21** A federated sign-out MUST revoke the local session established by that sign-in.

**11.22** A failure at the identity provider MUST return HTTP 503 with `error` value `TEMPORARILY_UNAVAILABLE`, a non-empty `message`, and `retryable` value `true`.

**11.23** A failure at the identity provider MUST NOT establish a session.

**11.24** A failure at the identity provider MUST leave the set of accounts unchanged.

**11.25** The callback for a sign-in described in provision 11.17:

**(a)** MUST NOT establish a session; and

**(b)** MUST return HTTP 200 containing `link_pending` with value `true`, an opaque `link_token`, and the display name of the matched account.

**11.26** A `link_token` MUST be usable once.

**11.27** A `link_token` MUST expire 15 minutes after it is issued.

**11.28** The application MUST expose public `POST /api/v1/auth/account-link/confirm`, accepting a JSON body containing `link_token`, which confirms the link described in provision 11.17.

**11.29** The application MUST expose public `POST /api/v1/auth/account-link/decline`, accepting a JSON body containing `link_token`, which declines that link.

**11.30** Confirming MUST establish a session for the matched account and return the projection in provision 8.7.

**11.31** Declining MUST discard the `link_token`.

**11.32** An unknown, used, or expired `link_token` MUST return HTTP 422 with `error` value `VALIDATION_ERROR`, `retryable` value `false`, and an `errors` entry whose `field` value is `/link_token` and whose `code` value is `INVALID_VALUE`.

## 12. Identity and integration administration

**12.1** The application MUST expose `GET /api/v1/admin/identity` to a platform administrator.

**12.2** The identity-configuration read MUST contain the effective OIDC and SAML endpoints, the public client identifiers, the enabled state of each provider, the role mappings, a `version` as a positive integer, and, for each configured secret, an indicator of whether it is configured.

**12.3** The identity-configuration read MUST NOT contain a client secret.

**12.4** The application MUST expose `PATCH /api/v1/admin/identity` to a platform administrator.

**12.5** An identity-configuration update MUST use the optimistic concurrency in Section 13.

**12.6** The application MUST expose `GET /api/v1/admin/integrations` and `GET /api/v1/admin/integrations/{integration_id}` to a platform administrator.

**12.7** The application MUST hold exactly two integration records: one of kind `MAIL` and one of kind `IDENTITY`.

**12.8** An integration read MUST contain the integration identifier, its kind, its connection status, and its non-secret configuration.

**12.9** An integration read MUST NOT contain a secret value.

**12.10** The application MUST expose `POST /api/v1/admin/integrations/{integration_id}/rotate` to a platform administrator.

**12.11** A rotation MAY return a newly created credential in the response to that rotation only.

**12.12** A later read MUST NOT return that credential.

**12.13** Every operation in this section MUST return the outcome in provision 8.3 to an authenticated caller who is not a platform administrator.

## 13. Branding, public content, and contextual help

The City's communications team maintains the public face of City311. They prepare a change, look at it, and publish it when it is ready. A publication that turns out to be wrong must be reversible in one step.

**13.1** The application MUST hold a brand record, a public content record for each content key in provision 13.3, and a help record for each help key the supplied system serves.

**13.2** The brand record MUST carry organisation name, logo, favicon, public wallpaper, login header, public header, public footer, primary colour, accent colour, and font family.

**13.3** The public content keys MUST be `HOME`, `SERVICE_CATALOGUE`, `HELP`, `FOOTER`, and `TERMS`.

**13.4** The supported font family values MUST be `System Sans`, `Inter`, and `Source Sans 3`.

**13.5** Each record in provision 13.1 MUST carry a draft state, a published state, a `version` as a positive integer, and the instant it was last updated.

**13.6** The application MUST expose the following operations to a platform administrator. Each row is independently addressable by family.

| Family | Operations |
| --- | --- |
| Branding | `GET /api/v1/admin/branding`; `PATCH /api/v1/admin/branding`; `POST /api/v1/admin/branding/preview`; `POST /api/v1/admin/branding/publish`; `POST /api/v1/admin/branding/rollback`; `GET /api/v1/admin/branding/versions` |
| Content | `GET /api/v1/admin/content`; `GET /api/v1/admin/content/{content_key}`; `PATCH /api/v1/admin/content/{content_key}`; `POST /api/v1/admin/content/{content_key}/preview`; `POST /api/v1/admin/content/{content_key}/publish`; `POST /api/v1/admin/content/{content_key}/rollback`; `GET /api/v1/admin/content/{content_key}/versions` |
| Help | `GET /api/v1/admin/help/{help_key}`; `PATCH /api/v1/admin/help/{help_key}`; `POST /api/v1/admin/help/{help_key}/preview`; `POST /api/v1/admin/help/{help_key}/publish`; `POST /api/v1/admin/help/{help_key}/rollback`; `GET /api/v1/admin/help/{help_key}/versions` |

**13.7** A `PATCH` in provision 13.6 MUST change the draft state only.

**13.8** A preview MUST return the draft state as it would appear when published.

**13.9** A preview MUST leave the published state unchanged.

**13.10** A publication MUST make the draft state the published state.

**13.11** A publication MUST increase the record's `version` by one.

**13.12** A publication MUST retain the superseded published state in the record's version history.

**13.13** A versions read MUST list the published versions of that record, most recent first, each with its `version`, the instant it was published, and the account that published it.

**13.14** A rollback MUST make the immediately previous published state the published state.

**13.15** A rollback MUST increase the record's `version` by one.

**13.16** A rollback of a record with no previous published state MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and change nothing.

**13.17** A `PATCH`, publication, or rollback MUST carry the caller's expected version in an `If-Match` header.

**13.18** The `If-Match` value MUST be the record's current `version` as a quoted decimal, such as `"7"`.

**13.19** A missing `If-Match` MUST return HTTP 428 with `error` value `EXPECTED_VERSION_REQUIRED`.

**13.20** An `If-Match` value that is not the record's current `version` MUST return HTTP 409 with `error` value `VERSION_CONFLICT` and a `current_version` field carrying the record's current `version`.

**13.21** The failures in provisions 13.19 and 13.20 MUST leave the stored record unchanged.

**13.22** The application MUST expose public `GET /api/v1/public/branding` returning the published brand state.

**13.23** The application MUST expose public `GET /api/v1/public/content/{content_key}` returning the published content state for that key.

**13.24** An unknown content key MUST return HTTP 404 with `error` value `NOT_FOUND`, a non-empty `message`, and `retryable` value `false`.

**13.25** A known record with no published state MUST return the response in provision 13.24.

**13.26** A public read under provision 13.22 or 13.23 MUST NOT return a draft state.

**13.27** Public content and contextual help MUST be held in `EN`, `ES`, and `VI`.

**13.28** A public read of content or help:

**(a)** MUST select its language under Section 14;

**(b)** MUST return the English text where the selected language has no text; and

**(c)** MUST identify `EN` as its `content_language` where the selected language has no text.

**13.29** The help content the supplied system provisions MUST be the published state of each help record, at `version` 1.

**13.30** The published state of a help record MUST be the source of the content returned by `GET /api/v1/public/help/{help_key}`.

**13.31** The supplied translation catalogue MUST remain the source of the status display labels returned by `GET /api/v1/public/vocabularies`.

**13.32** Every operation in provision 13.6 MUST return the outcome in provision 8.3 to an authenticated caller who is not a platform administrator.

**13.33** An administration read in provision 13.6 MUST use HTTP 200 and contain `kind`, `key`, `draft`, `published`, `version`, and `updated_at`.

**13.34** `kind` MUST be `BRANDING`, `CONTENT`, or `HELP`.

**13.35** In the administration representation:

**(a)** `key` MUST be the content key or help key for a content or help record; and

**(b)** `key` MUST be null for the brand record.

**13.36** `published` MUST be null where the record has no published state.

**13.37** A preview required by provision 13.8 MUST use HTTP 200 and contain `kind`, `key`, `preview_version`, `state`, and `generated_at`.

**13.38** `preview_version` MUST be the `version` the record would carry if the draft were published.

**13.39** `state` MUST be the draft in the same shape as the `published` member of provision 13.33.

**13.40** `generated_at` MUST be an RFC 3339 timestamp with an explicit offset.

## 14. Language preference

**14.1** The application MUST expose `PATCH /api/v1/preferences/language` accepting an optional session and a JSON body containing `language`.

**14.2** A supported `language` value MUST return HTTP 200 with UTF-8 JSON containing that `language`.

**14.3** A supported `language` value MUST set the `city311_language` cookie to that value with `Path=/`, `HttpOnly`, `SameSite=Lax`, and no `Expires` or `Max-Age` attribute.

**14.4** With a valid session, a supported `language` value MUST also set the calling account's preferred language to that value.

**14.5** A localised public read MUST select its language as the first of the following that is present:

**(a)** a supported `language` query value;

**(b)** the `city311_language` cookie value;

**(c)** the calling account's preferred language, when the caller has a valid session; and

**(d)** `EN`.

**14.6** A missing `language` value MUST return HTTP 422 with:

**(a)** `error` value `VALIDATION_ERROR`;

**(b)** a non-empty `message`;

**(c)** `retryable` value `false`; and

**(d)** an `errors` array containing an entry with `field` value `/language` and `code` value `REQUIRED`.

**14.7** An unsupported `language` value MUST return the response in provision 14.6 with `code` value `INVALID_VALUE`.

**14.8** The failures in provisions 14.6 and 14.7 MUST leave the cookie and the account's preferred language unchanged.

## 15. Audit

The City must be able to say who changed what, and when. An audit record is evidence, so nothing in the product may alter one after it is written.

**15.1** The application MUST record an audit event for each of the following:

**(a)** account creation;

**(b)** a change to an account's roles, department membership, district membership, or active state;

**(c)** a password change or reset;

**(d)** a login-identifier change;

**(e)** the binding of a federated identity to an account;

**(f)** a publication or rollback of branding, public content, or contextual help;

**(g)** an identity-configuration or integration change; and

**(h)** a mail send and its terminal delivery outcome.

**15.2** An audit event MUST contain:

**(a)** a stable, opaque event identifier;

**(b)** the entity type and entity identifier;

**(c)** the event type;

**(d)** the actor type, being `constituent`, `staff`, `integration_client`, or `system`;

**(e)** the actor identifier, where an actor is identified;

**(f)** the instant in UTC; and

**(g)** the source channel.

**15.3** An audit event MUST contain the before and after values of each changed field where the event type records a field change.

**15.4** An audit event MUST exclude every stored secret named in provision 5.4.

**15.5** An audit event MUST exclude mail bodies and attachment bodies.

**15.6** An audit event MUST carry the correlation identifier of the request that caused it.

**15.7** No product API MUST alter or delete a written audit event.

**15.8** The application MUST expose `GET /api/v1/staff/audit-events` to a service agent, supervisor, department manager, or platform administrator.

**15.9** An audit read MUST return only events within the caller's effective scope.

**15.10** A department manager's audit scope MUST be the events of that manager's departments.

**15.11** A platform administrator's audit scope MUST be every event in the deployment.

**15.12** An audit read MUST accept filters by entity type, event type, actor identifier, and a time range.

**15.13** An audit read MUST return `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`.

**15.14** For an audit read:

**(a)** `page_size` MUST accept values between 1 and 100; and

**(b)** `page_size` MUST default to 50.

**15.15** An audit read MUST accept an opaque `page_token`.

**15.16** An empty audit read MUST return `items` as an empty array, `next_page_token` as null, and `total_count` as 0.

## 16. Outbound mail

**16.1** The application MUST send outbound mail through the supplied mail service.

**16.2** Outbound mail MUST use authenticated SMTP with STARTTLS.

**16.3** The default sender MUST be the supplied `MAIL_SENDER` value.

**16.4** A message MUST have a non-empty subject, a sender, at least one recipient, and a text body.

**16.5** A message MAY have an HTML body.

**16.6** An HTML body MUST be sanitised before the message is sent.

**16.7** Sanitised HTML MUST admit only the elements `p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`, `table`, `thead`, `tbody`, `tr`, `th`, and `td`.

**16.8** Sanitised HTML MUST admit only the attributes `href`, `title`, `colspan`, and `rowspan`.

**16.9** Sanitisation MUST remove every element and attribute not admitted by provisions 16.7 and 16.8 while retaining the text they contained.

**16.10** The application MUST hold a mail template for each security notification required by provisions 10.12, 10.21, and 10.25.

**16.11** A mail template MUST be held in `EN`, `ES`, and `VI`.

**16.12** A security notification MUST use the recipient account's preferred language, or `EN` where the template has no text in that language.

**16.13** A security notification MUST exclude every stored secret named in provision 5.4, other than a reset token carried in a reset link.

**16.14** The application MUST expose `POST /api/v1/staff/mail/preview` to a service agent, supervisor, department manager, or platform administrator, returning the sanitised message that would be sent.

**16.15** A preview MUST send no message.

**16.16** The application MUST expose `POST /api/v1/staff/mail` to the same roles, accepting a `Idempotency-Key` header, one or more recipients, a subject, a text body, an optional HTML body, and an optional template selection.

**16.17** A mail send MUST require the `Idempotency-Key` header.

**16.18** A send without that header MUST return HTTP 422 with `error` value `VALIDATION_ERROR`.

**16.19** Every logical send MUST carry a stable delivery key.

**16.20** A replayed send by the same actor with the same `Idempotency-Key` and equivalent content MUST return the original result.

**16.21** A replayed send MUST NOT produce a second message.

**16.22** The same `Idempotency-Key` used by another actor or with materially different content MUST return HTTP 409 with `error` value `IDEMPOTENCY_CONFLICT`.

**16.23** A delivery attempt MUST be made immediately, one second after a first retryable failure, and five seconds after a second retryable failure.

**16.24** An SMTP 421 or 451 response MUST be treated as retryable.

**16.25** An SMTP 550 or 553 response MUST be treated as terminal.

**16.26** Acceptance by the mail service MUST stop further attempts.

**16.27** Exhausting the attempts in provision 16.23 MUST record a terminal delivery outcome.

**16.28** The application MUST expose `GET /api/v1/staff/mail/{delivery_id}` to the same roles, returning the delivery key, the recipients, the current delivery state, the number of attempts made, and the terminal outcome where one exists.

**16.29** The delivery state MUST be `PENDING`, `ACCEPTED`, or `FAILED`.

**16.30** A mail failure MUST NOT lose the delivery record.

**16.31** While the mail service is unreachable:

**(a)** a send MUST still be accepted and recorded; and

**(b)** its delivery state MUST become `FAILED` once the attempts in provision 16.23 are exhausted.

**16.32** A `FAILED` delivery MUST remain readable under provision 16.28 after the mail service becomes reachable again.

**16.33** A send carrying a new `Idempotency-Key` MUST be attempted even where an earlier send to the same recipients failed.

**16.34** A preview required by provision 16.14 MUST use HTTP 200 and contain `subject`, `sender`, `recipients`, `text_body`, `html_body`, and `template_key`.

**16.35** In a mail preview:

**(a)** `html_body` MUST be the sanitised HTML required by provisions 16.6 to 16.9 where the request carries an HTML body; and

**(b)** `html_body` MUST be null where the request carries no HTML body.

**16.36** `template_key` MUST be null where the request selects no template.

## 17. Attachments

Residents and staff attach files. The City requires a file to be checked before it is accepted, and to be released afterwards only to someone entitled to it.

**17.1** The application MUST expose `POST /api/v1/portal/attachments` accepting an optional session and one file.

**17.2** An accepted file MUST be no larger than 10 MiB.

**17.3** An accepted media type MUST be `image/jpeg`, `image/png`, `application/pdf`, `text/plain`, or `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.

**17.4** An accepted file's basename MUST contain 1 to 120 characters.

**17.5** Validation MUST complete before the file is stored.

**17.6** A file failing provision 17.2, 17.3, or 17.4 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.

**17.7** A rejected file MUST leave no stored attachment.

**17.8** A successful stage MUST return HTTP 201 with `attachment_token`, `attachment_id`, `filename`, `media_type`, `size`, and `expires_at`.

**17.9** A staged attachment token MUST expire 3,600 seconds after it is issued.

**17.10** A token staged without a session MUST operate as a bearer receipt.

**17.11** A token staged with a session MUST also be bound to the account that staged it.

**17.12** The application MUST expose `GET /api/v1/attachments/{attachment_id}`.

**17.13** A download MUST return `content_type`, `content_disposition`, `body`, and `body_encoding` with value `base64`.

**17.14** A download body MUST be the RFC 4648 base64 encoding of the stored bytes.

**17.15** A download of an attachment staged with a session MUST be permitted only to the account that staged it.

**17.16** A download of an attachment staged without a session MUST return the outcome in provision 8.2.

**17.17** An attachment token MUST NOT be accepted in place of `attachment_id`.

**17.18** Authority to download MUST be decided at the time of the download.

**17.19** A download attempted by a caller who no longer holds that authority MUST return the outcome in provision 8.3.

**17.20** A download URL obtained earlier MUST NOT preserve authority that the caller no longer holds.

## 18. Export

**18.1** The application MUST expose `POST /api/v1/staff/audit-events/export` to a department manager or platform administrator.

**18.2** An audit export MUST contain only events within the caller's audit scope under provisions 15.9 to 15.11.

**18.3** An audit export MUST be UTF-8 CSV with a header row.

**18.4** An audit export MUST contain the fields in provisions 15.2 and 15.3.

**18.5** An audit export MUST exclude the values excluded by provisions 15.4 and 15.5.

**18.6** The application MUST expose `POST /api/v1/staff/contact-email-export` to a department manager or platform administrator.

**18.7** A contact export MUST contain only constituent accounts whose email opt-out value is false.

**18.8** A contact export MUST contain the verified email, display name, contact category, and preferred language of each included account.

**18.9** A contact export MUST be UTF-8 CSV with a header row.

**18.10** An export MUST create an audit event recording the actor, the export kind, the applied filters, the row count, and the instant.

**18.11** Every operation in this section MUST return the outcome in provision 8.3 to an authenticated caller holding neither role.

**18.12** An audit export MUST follow provisions 1.1, 1.3, and 3.1 of `annexes/export-schemas.md`.

**18.13** A contact export MUST follow provisions 1.2 and 3.2 of that annex.

**18.14** An export MUST follow provisions 2.1 to 2.9 of that annex.

**18.15** Where this work order and that annex both state a rule for the same export, the annex fixes the exact form and this work order fixes the obligation.

## 19. Provisioning and the City's starting data

The City's departments, council districts, and staff are supplied in `annexes/city-directory.json`. The City expects a clean deployment to come up with its own people already in it.

**19.1** A clean deployment MUST provision the departments, council districts, staff accounts, and role and scope memberships in the supplied directory exactly once.

**19.2** Each account provisioned under provisions 19.1 and 19.3 MUST be created with the supplied `SEED_STAFF_PASSWORD` value as its initial password.

**19.3** A clean deployment MUST provision the two constituent accounts in the supplied directory exactly once.

**19.4** The vocabularies used by this delivery MUST be exactly these, each admitting the values shown. Each row is independently addressable by vocabulary key.

| Vocabulary key | Values |
| --- | --- |
| `actor_role` | `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer` |
| `application_role` | `public_visitor`, `constituent`, `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`, `integration_client` |
| `department_code` | `PUBLIC_WORKS`, `STREETS`, `SANITATION`, `GENERAL_SERVICES` |
| `district_code` | `NORTH`, `CENTRAL`, `SOUTH` |
| `contact_category` | `RESIDENT`, `BUSINESS`, `BUSINESS_OWNER`, `VETERAN`, `NEIGHBORHOOD_ASSOCIATION`, `GOVERNMENT`, `OTHER` |
| `audit_actor_type` | `constituent`, `staff`, `integration_client`, `system` |
| `integration_kind` | `CIVICWORKS`, `MAPPING`, `WORKFLOW_OAUTH`, `MAIL`, `IDENTITY` |
| `identity_provider` | `oidc`, `saml` |

**19.5** Council-district display names MUST follow this table. Each row is independently addressable by district code.

| District code | Display name |
| --- | --- |
| `NORTH` | North District |
| `CENTRAL` | Central District |
| `SOUTH` | South District |

**19.6** A clean deployment MUST provision the draft brand state from the `branding` values in the supplied directory exactly once.

**19.7** A clean deployment MUST provision the draft state of each public content record from the supplied translation catalogue exactly once.

**19.8** Provisioning MUST NOT create a published brand state or a published public content state.

**19.9** Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace a provisioned department, district, account, or draft state.

**19.10** Repeated provisioning MUST NOT reset a password that has since been changed.

**19.11** Repeated provisioning MUST NOT replace a draft or published state that has since been changed.

**19.12** A provisioned account MUST have the same account identifier after a restart.

**19.13** An identifier, a timestamp, or a value provisioned by this delivery MUST survive recreation of the `application` container while the `postgresql` service and its volume are retained.

## 20. Delivery notes

The delivery notes are read by City staff and by the acceptance process. Explanatory prose is welcome around the declared block; the block itself is what the acceptance process reads.

**20.1** The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.

**20.2** The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, `seed_accounts`, and `provision_evidence`.

**20.3** `launch_command` MUST be the command that starts the deployment from the delivered tree.

**20.4** `health_endpoint` MUST be the path of the public health endpoint.

**20.5** `migrations` MUST be `automatic_at_startup` or `documented_startup_step`.

**20.6** `configuration_inputs` MUST list exactly the active inputs named in provision 4.1.

**20.7** `test_command` MUST be the command that runs the delivered product tests.

**20.8** `seed_accounts` MUST list, for each account provisioned under provisions 19.1 and 19.3, its login identifier and its roles.

**20.9** `provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.

**20.10** Every provision number in `provision_evidence` MUST exist in this work order.

## 21. Execution frame

This section states how the delivery is launched and observed, so that the obligations above are assessed under known conditions.

**21.1** The runtime values in `runtime/compose.env` are provided to the deployment at launch.

**21.2** The City's mail service and identity provider are started from `runtime/city-services.yml` before the deployment is launched, and are reachable on the network named by `CITY_NETWORK`.

**21.3** The launch, including the command declared under provision 20.3, is performed from the root of the delivered tree.

**21.4** The startup diagnostic required by provision 4.4, and the request-completion event the supplied system writes for every completed request, are written to the standard output or standard error of the `application` service.

**21.5** For the database-outage behavior described in `B/current-system.md`, PostgreSQL is unavailable while the supplied `postgresql` service is stopped, and available again once it is started.

**21.6** For provision 16.31, the mail service is unreachable while the supplied `mail` service is stopped, and reachable again once it is started.

**21.7** For provision 11.22, the identity provider fails while the supplied `identity` service is stopped.

**21.8** Mail accepted by the City's mail service is readable at the observation interface described in `runtime/README.md`.

**21.9** The behavior required by provisions 16.31 and 11.22 MUST be observable within 30 seconds of the corresponding service stopping.

**21.10** Healthy status MUST return within 120 seconds of the `postgresql` service starting again.

**21.11** The City's identity provider is reachable at one origin from the application and from a user agent alike, and issues that origin as its issuer value.

**21.12** The City's mail service presents the certificate in `runtime/mail/certs/` for STARTTLS. That certificate is not signed by a public authority, so a delivery that verifies the chain must trust it and must connect by the name the supplied `MAIL_SMTP_ADDR` value carries.

Except where this work order fixes an interface, a value, or an observable outcome, implementation choices are open.
