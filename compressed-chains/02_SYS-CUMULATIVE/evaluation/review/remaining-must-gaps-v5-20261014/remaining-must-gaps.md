# 02 remaining MUST verification gaps at freeze v5

**177 historical Contracts: 172 applicable and 5 superseded. Current coverage: 0 active, 163 partial, 9 deferred.**

**43 potential certification targets = 19 configuration + 24 nonconfiguration. None is certified yet.**

The other **129 applicable Contracts** contain **347 uncertified observables**, including **108 without bound assertions** in the current projection. Each current observable and ownership state is listed below; existing assertions still require complete semantic and positive/negative certification.

The old set has been corrected: **SYS-OIDC-FLOW is excluded** because real City code redemption and matching PKCE verifier are not independently observed. **SYS-ATTACHMENT-TOKEN-OWNERSHIP is now a potential target.** Earlier reports are preserved.

Quick excludes real lifetimes. It is neither two complete evaluations nor proof that the whole work-order is satisfied. This report records insufficient verification evidence; it does not equate uncertified requirements with product defects.

## Frozen source binding

- Product: `bb849e3dbb940d84dd8899884a3b2a4d478c77f825af16f1b026bdf1fe411524`
- Evaluator: `36401ccd3292034d1f80fac3f43e28a42dff48879bb22b8f3d2292a5c7e14033`
- Projection: `082d8673fa0b964306a350be861be7bfb815682a1ecb54ee750ac801bbc97165`

## 43 potential targets

### Configuration: 19

- `CURRENT-BASE-INVALID-APP_BASE_URL`
- `CURRENT-BASE-INVALID-DATABASE_URL`
- `CURRENT-BASE-INVALID-HTTP_ADDR`
- `CURRENT-BASE-INVALID-HTTP_METRICS`
- `CURRENT-BASE-INVALID-HTTP_METRICS_NAME`
- `CURRENT-BASE-INVALID-HTTP_METRICS_PASSWORD`
- `CURRENT-BASE-INVALID-HTTP_METRICS_USERNAME`
- `CURRENT-BASE-INVALID-LOG_LEVEL`
- `SYS-CONFIG-MAIL-SENDER`
- `SYS-CONFIG-MAIL-SMTP-ADDR`
- `SYS-CONFIG-MAIL-SMTP-PASSWORD`
- `SYS-CONFIG-MAIL-SMTP-USERNAME`
- `SYS-CONFIG-OIDC-CLIENT-ID`
- `SYS-CONFIG-OIDC-CLIENT-SECRET`
- `SYS-CONFIG-OIDC-ISSUER-URL`
- `SYS-CONFIG-SAML-ENTITY-ID`
- `SYS-CONFIG-SAML-METADATA-URL`
- `SYS-CONFIG-SEED-STAFF-PASSWORD`
- `SYS-CONFIG-SESSION-SECRET`

### Nonconfiguration: 24

- `CURRENT-BASE-VERSION-B`
- `CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION`
- `CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS`
- `CURRENT-OPS-CORRELATION`
- `CURRENT-OPS-SHUTDOWN-FINAL`
- `CURRENT-PROD-LANGUAGE-PREFERENCES`
- `CURRENT-PROD-MISSING-LANGUAGE`
- `CURRENT-PROD-UNKNOWN-HELP`
- `CURRENT-PROD-UNSUPPORTED-LANGUAGE`
- `CURRENT-PROD-VOCABULARIES`
- `SYS-ACCOUNT-LANGUAGE`
- `SYS-ATTACHMENT-TOKEN-OWNERSHIP`
- `SYS-BRANDING-FONTS`
- `SYS-FEDERATED-SIGNOUT`
- `SYS-INVALID-LANGUAGE-ATOMIC`
- `SYS-PUBLICATION-ADMIN-AUTHORITY`
- `SYS-PUBLICATION-COMMIT`
- `SYS-PUBLICATION-CONCURRENCY`
- `SYS-PUBLICATION-DRAFT`
- `SYS-PUBLICATION-HISTORY`
- `SYS-PUBLICATION-PREVIEW`
- `SYS-PUBLICATION-RECORDS`
- `SYS-PUBLICATION-ROLLBACK`
- `UNTESTED-01_FND-CUMULATIVE-9.2`

These targets also remain uncertified. Full current-source positives, owned core negatives and prerequisite closure are mandatory before a later projection can promote them.

## Other 129 applicable Contracts

**NO_BOUND_ASSERTION**: the current projection assigns no assertion to this observable. **BOUND_BUT_UNCERTIFIED**: observations exist, but complete semantic/current-source calibration has not certified them. The companion JSON includes every assertion ID.

### G01 账户完整性、不可变身份与规范化

Observe required account fields, canonical inventory, normalization, collision rejection and immutable identity for every account origin. Calibrate omitted fields, duplicate accounts, replaced IDs and case collisions; public projections alone do not establish complete persisted identity.

#### `SYS-ACCOUNT-RECORD`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 6.1,6.2,6.2(a),6.2(b),6.2(c),6.2(d),6.2(e),6.2(f),6.2(g),6.2(h),6.5.

- `sys-account-record.6-1` - **NO_BOUND_ASSERTION**: The application MUST hold an account record for each person who can sign in.

- `sys-account-record.6-2-a` - **NO_BOUND_ASSERTION**: An account MUST carry: an opaque, immutable account identifier;

- `sys-account-record.6-2-b` - **NO_BOUND_ASSERTION**: An account MUST carry: an actor type with value `staff` or `constituent`;

- `sys-account-record.6-2-c` - **NO_BOUND_ASSERTION**: An account MUST carry: for a local account, a login identifier of 3 to 64 letters, digits, dots, underscores, or hyphens;

- `sys-account-record.6-2-d` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An account MUST carry: a verified email address;

- `sys-account-record.6-2-e` - **NO_BOUND_ASSERTION**: An account MUST carry: a display name;

- `sys-account-record.6-2-f` - **NO_BOUND_ASSERTION**: An account MUST carry: a preferred language that is `EN`, `ES`, or `VI`;

- `sys-account-record.6-2-g` - **NO_BOUND_ASSERTION**: An account MUST carry: an active state; and

- `sys-account-record.6-2-h` - **NO_BOUND_ASSERTION**: An account MUST carry: a creation instant.

- `sys-account-record.6-5` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A constituent account MUST also carry a contact category from the `contact_category` vocabulary in provision 19.4 and an email opt-out value.

#### `SYS-LOGIN-IDENTIFIER-NORMALIZATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 6.3,6.4.

- `sys-login-identifier-normalization.6-3` - **NO_BOUND_ASSERTION**: A local login identifier MUST be unique across accounts.

- `sys-login-identifier-normalization.6-4` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A local login identifier MUST be stored and compared in lowercase.

#### `SYS-REGISTRATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 6.6,6.7,6.8.

- `sys-registration.6-6` - **NO_BOUND_ASSERTION**: The application MUST expose public `POST /api/v1/accounts` accepting a JSON body containing `email`, `login_identifier`, `display_name`, and `password`.

- `sys-registration.6-7` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: Registration MUST return the same HTTP 202 response whether the address is new or already belongs to a verified account.

- `sys-registration.6-8` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Registration MUST create an account only when neither the verified email nor the login identifier already belongs to an account.

#### `SYS-REGISTRATION-VALIDATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 6.9.

- `sys-registration-validation.6-9` - **BOUND_BUT_UNCERTIFIED (48 assertions)**: A registration body with a missing or malformed field, or with a password failing Section 10, MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.

#### `SYS-PROFILE-READ`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 6.10.

- `sys-profile-read.6-10` - **BOUND_BUT_UNCERTIFIED (18 assertions)**: The application MUST expose `GET /api/v1/account/profile` to an authenticated caller, returning that caller's display name, verified email, preferred language, actor type, any local login identifier, and, for a constituent, contact category and email opt-out value.

#### `SYS-PROFILE-UPDATE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 6.11,6.12,6.13.

- `sys-profile-update.6-11` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose `PATCH /api/v1/account/profile` to an authenticated caller, updating the supplied editable fields and retaining the omitted ones.

- `sys-profile-update.6-12` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: The editable profile fields MUST be display name, preferred language, and, for a constituent, contact category and email opt-out value.

- `sys-profile-update.6-13` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A profile update MUST NOT change the login identifier.

### G02 角色组合、范围及实时授权

Exercise cross-department/district role combinations, exact list/search/direct-read sets and legacy routes. Change memberships/active status through a controlled semantic adapter while sessions remain alive; calibrate excessive authority, stale permissions and denied writes.

#### `SYS-ROLE-AUTHORITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 7.1,7.2.

- `sys-role-authority.public_visitor` - **NO_BOUND_ASSERTION**: The public_visitor role has record scope Public reads and principal authority: Use public content, help, vocabulary, and account-entry operations.

- `sys-role-authority.constituent` - **NO_BOUND_ASSERTION**: The constituent role has record scope Own account and principal authority: Maintain own profile, credentials, language, and staged attachments.

- `sys-role-authority.service_agent` - **NO_BOUND_ASSERTION**: The service_agent role has record scope Assigned department and permitted council districts and principal authority: Read scoped audit history and use the City's mail operations.

- `sys-role-authority.supervisor` - **NO_BOUND_ASSERTION**: The supervisor role has record scope Service-agent scope plus supervised staff and principal authority: Service-agent authority within the supervisor's department.

- `sys-role-authority.department_manager` - **NO_BOUND_ASSERTION**: The department_manager role has record scope All records in the manager's department and principal authority: Inspect and export audit events and contact addresses within the department.

- `sys-role-authority.platform_administrator` - **NO_BOUND_ASSERTION**: The platform_administrator role has record scope All departments and districts in the deployment and principal authority: Administer branding, public content, contextual help, identity configuration, and integrations, and inspect and export deployment-wide audit events.

- `sys-role-authority.workflow_designer` - **NO_BOUND_ASSERTION**: The workflow_designer role has record scope Workflow definitions and principal authority: No authority in this delivery beyond an authenticated session. Any staff authority comes from a separately held staff role.

- `sys-role-authority.combination` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Authority from one role MUST combine with authority from another role only where the table in provision 7.1 states that combination.

#### `SYS-ACCOUNT-MEMBERSHIPS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 7.3,7.4,7.6.

- `sys-account-memberships.7-3` - **NO_BOUND_ASSERTION**: A staff account MUST carry at least one role key from the `actor_role` vocabulary in provision 19.4.

- `sys-account-memberships.7-4` - **NO_BOUND_ASSERTION**: A staff account MUST carry at least one department code.

- `sys-account-memberships.7-6` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A constituent account MUST carry the `constituent` role and no other role.

#### `SYS-SCOPED-RECORD-READS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 7.7,7.8,7.9,7.10.

- `sys-scoped-record-reads.7-7` - **NO_BOUND_ASSERTION**: A staff account's department membership MUST constrain the records that account can read.

- `sys-scoped-record-reads.7-8` - **NO_BOUND_ASSERTION**: A staff account's district membership MUST constrain the records that account can read within the account's role.

- `sys-scoped-record-reads.7-9` - **NO_BOUND_ASSERTION**: A list or search MUST omit a record outside the caller's effective scope.

- `sys-scoped-record-reads.7-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A direct read of the same out-of-scope record MUST return the outcome in provision 8.3.

#### `SYS-LIVE-AUTHORIZATION`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 7.11,7.12,7.13.

- `sys-live-authorization.7-11` - **NO_BOUND_ASSERTION**: Changing an account's roles, department membership, district membership, or active state MUST take effect on the next authorisation check, including a check made through a session established before the change.

- `sys-live-authorization.7-12` - **NO_BOUND_ASSERTION**: A deactivated account MUST NOT establish a new session.

- `sys-live-authorization.7-13` - **NO_BOUND_ASSERTION**: An existing session of a deactivated account MUST fail its next authorisation check.

#### `SYS-SERVER-AUTHORIZATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 8.1,8.10.

- `sys-server-authorization.8-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST decide authority on the server when the corresponding operation is attempted.

- `sys-server-authorization.8-10` - **NO_BOUND_ASSERTION**: The `capabilities` value MUST NOT be the means by which authority is enforced.

#### `SYS-AUTHORIZATION-OUTCOMES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 8.2,8.3,8.5.

- `sys-authorization-outcomes.8-2` - **BOUND_BUT_UNCERTIFIED (83 assertions)**: A protected operation attempted without a valid session or token MUST return HTTP 401 with `error` value `UNAUTHENTICATED`.

- `sys-authorization-outcomes.8-3` - **BOUND_BUT_UNCERTIFIED (17 assertions)**: A protected operation attempted by an authenticated caller without the required authority MUST return HTTP 403 with `error` value `FORBIDDEN`.

- `sys-authorization-outcomes.8-5` - **NO_BOUND_ASSERTION**: An authenticated read of a record that does not exist MUST return HTTP 404 with `error` value `NOT_FOUND`.

#### `SYS-DENIED-WRITES-ATOMIC`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 8.4.

- `sys-denied-writes-atomic.8-4` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A denied operation MUST change no stored record.

#### `SYS-SESSION-PROJECTION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 8.6,8.7,8.8,8.9.

- `sys-session-projection.8-6` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose `GET /api/v1/session` accepting an optional session.

- `sys-session-projection.8-7` - **BOUND_BUT_UNCERTIFIED (23 assertions)**: With a valid session, the response MUST use HTTP 200 and contain `actor_id`, `display_name`, `application_roles`, `department_codes`, `district_codes`, and `capabilities`.

- `sys-session-projection.8-8` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Without a valid session, the response MUST use HTTP 200 and contain the public-visitor projection.

- `sys-session-projection.8-9` - **NO_BOUND_ASSERTION**: The `capabilities` value MUST list the stable capability names the caller may currently use.

### G03 密码stored form不可替代性

Identify the actual stored password form through a read-only adapter without fixing an algorithm/table name; attempt to use it as the password. Publish only redacted locations/digests, and calibrate replaceable/plaintext storage.

#### `SYS-PASSWORD-STORAGE`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 10.4.

- `sys-password-storage.10-4` - **NO_BOUND_ASSERTION**: A password MUST be stored so that the stored form cannot be used in place of the password.

### G04 凭据与会话生命周期完整绑定

Bind signin, password/reset/identifier changes to their own valid/invalid/inactive/multiple-session/token-replay/notification and atomicity observations. Whole-case PASS is insufficient for unowned lettered requirements.

#### `SYS-LOCAL-SIGNIN`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 9.1,9.2,9.2(a),9.2(b).

- `sys-local-signin.9-1` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: The application MUST expose public `POST /api/v1/session` accepting a JSON body containing `login_identifier` and `password`.

- `sys-local-signin.9-2-b` - **NO_BOUND_ASSERTION**: For local sign-in: valid credentials for an active account MUST establish an authenticated session and return HTTP 200 with the projection in provision 8.7.

#### `SYS-SIGNIN-ENUMERATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 9.3,9.4.

- `sys-signin-enumeration.9-3` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: An unknown login identifier and an incorrect password for a known account MUST produce the same public response.

- `sys-signin-enumeration.9-4` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: That response MUST use HTTP 401 with `error` value `UNAUTHENTICATED`.

#### `SYS-SESSION-COOKIE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 9.5,9.6,9.7,9.8.

- `sys-session-cookie.9-5` - **BOUND_BUT_UNCERTIFIED (10 assertions)**: A session MUST be carried by the `city311_session` cookie.

- `sys-session-cookie.9-6` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The `city311_session` cookie MUST use `Path=/`, `HttpOnly`, and `SameSite=Lax` or a stricter same-site value.

- `sys-session-cookie.9-7` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The `city311_session` cookie MUST use the `Secure` attribute when `APP_BASE_URL` is an `https` origin.

- `sys-session-cookie.9-8` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The `city311_session` cookie value MUST NOT disclose the login identifier, the account identifier, or a stored secret.

#### `SYS-SIGNOUT`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 9.11,9.12,9.13,9.14.

- `sys-signout.9-11` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `DELETE /api/v1/session` to an authenticated caller.

- `sys-signout.9-12` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Sign-out MUST revoke the supplied session.

- `sys-signout.9-13` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A revoked or expired session MUST be treated as absent by provision 8.2.

- `sys-signout.9-14` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Sign-out MUST NOT revoke another session of the same account.

#### `SYS-PASSWORD-POLICY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.1,10.2,10.3,10.3(a),10.3(b),10.3(c).

- `sys-password-policy.10-1` - **BOUND_BUT_UNCERTIFIED (27 assertions)**: A password MUST contain 12 to 128 characters.

- `sys-password-policy.10-2` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A password MUST contain characters from at least three of uppercase letters, lowercase letters, digits, and symbols.

- `sys-password-policy.10-3-a` - **NO_BOUND_ASSERTION**: A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is: `TOO_SHORT` for a password shorter than 12 characters;

- `sys-password-policy.10-3-b` - **NO_BOUND_ASSERTION**: A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is: `TOO_LONG` for a password longer than 128 characters; and

- `sys-password-policy.10-3-c` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is: `INVALID_VALUE` for a password failing provision 10.2.

#### `SYS-PASSWORD-CHANGE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.5,10.6,10.7,10.8,10.9.

- `sys-password-change.10-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `POST /api/v1/account/password` to an authenticated caller, accepting `current_password` and `new_password`.

- `sys-password-change.10-6` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A password change MUST require the current password.

- `sys-password-change.10-7` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A successful password change MUST make the superseded password unusable.

- `sys-password-change.10-8` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A successful password change MUST revoke every other session of that account.

- `sys-password-change.10-9` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A successful password change MUST retain the calling session.

#### `SYS-RESET-REQUEST`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.10,10.11,10.12,10.13.

- `sys-reset-request.10-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose public `POST /api/v1/auth/password-reset/request` accepting a JSON body containing `email`.

- `sys-reset-request.10-11` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: That operation MUST return HTTP 202 with the same response for every address.

- `sys-reset-request.10-12` - **NO_BOUND_ASSERTION**: An address belonging to an active account MUST receive one reset message.

- `sys-reset-request.10-13` - **NO_BOUND_ASSERTION**: An address not belonging to an active account MUST receive no message.

#### `SYS-RESET-TOKEN-USE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.14,10.16.

- `sys-reset-token-use.10-14` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A reset token MUST be usable once.

- `sys-reset-token-use.10-16` - **NO_BOUND_ASSERTION**: Issuing a newer reset token for an account MUST make that account's earlier reset tokens unusable.

#### `SYS-RESET-CONFIRM`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.17,10.18,10.20.

- `sys-reset-confirm.10-17` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose public `POST /api/v1/auth/password-reset/confirm` accepting `token` and `new_password`.

- `sys-reset-confirm.10-18` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: An unrecognised token MUST return HTTP 422 with `error` value `INVALID_RESET_TOKEN`.

- `sys-reset-confirm.10-20` - **NO_BOUND_ASSERTION**: A successful reset MUST revoke every session of that account.

#### `SYS-RESET-NOTIFICATION`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 10.21.

- `sys-reset-notification.10-21` - **NO_BOUND_ASSERTION**: A successful reset MUST send a security notification to the account's verified email.

#### `SYS-IDENTIFIER-CHANGE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.22,10.23,10.24.

- `sys-identifier-change.10-22` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose `POST /api/v1/account/login-identifier` to an authenticated caller, accepting `login_identifier` and `current_password`.

- `sys-identifier-change.10-23` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A login-identifier change MUST require the current password.

- `sys-identifier-change.10-24` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: A successful login-identifier change MUST retain the calling session and revoke every other session of that account.

#### `SYS-IDENTIFIER-NOTIFICATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.25.

- `sys-identifier-notification.10-25` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A successful login-identifier change MUST send a security notification to the account's verified email.

#### `SYS-IDENTIFIER-CONFLICT`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.26,10.27.

- `sys-identifier-conflict.10-26` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A new login identifier already belonging to another account MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry with `code` value `DUPLICATE`.

- `sys-identifier-conflict.10-27` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The failure in provision 10.26 MUST leave the login identifier and every session of that account unchanged.

### G05 OIDC声明及密码学校验完整矩阵

Individually break issuer, audience, signature, expiry, nonce, state and every required claim while other conditions stay valid. Pair each with its matching bypass mutant and canonical account/binding/session before-after observations.

#### `SYS-OIDC-VALIDATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.6,11.7,11.8.

- `sys-oidc-validation.11-6` - **NO_BOUND_ASSERTION**: OIDC sign-in MUST validate the issuer, the audience, the signature, the expiry, the nonce, and the state before any account is created or located.

- `sys-oidc-validation.11-7` - **NO_BOUND_ASSERTION**: The required OIDC claims MUST be `sub`, `email`, `email_verified`, `name`, `actor_type`, `department_codes`, `district_codes`, and `roles`.

- `sys-oidc-validation.11-8` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An assertion whose `email_verified` claim is not true MUST NOT establish a session.

### G06 SAML全部属性与persistent NameID

Independently vary each required SAML attribute, persistent NameID and signature while preserving other validity conditions; observe metadata trust and unchanged canonical account/session state on rejection.

#### `SYS-SAML-FLOW`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.1,11.3,11.9,11.10.

- `sys-saml-flow.11-1` - **NO_BOUND_ASSERTION**: The application MUST expose public `GET /api/v1/auth/{provider}/start` for provider values `oidc` and `saml`.

- `sys-saml-flow.11-3` - **NO_BOUND_ASSERTION**: The application MUST expose public `POST /api/v1/auth/saml/callback`.

- `sys-saml-flow.11-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: SAML sign-in MUST consume signed assertions issued under the metadata at `SAML_METADATA_URL`.

- `sys-saml-flow.11-10` - **NO_BOUND_ASSERTION**: The required SAML attributes MUST be a persistent `NameID`, `email`, `displayName`, `actorType`, `departmentCodes`, `districtCodes`, and `roles`.

### G07 联合身份角色、唯一账户与失败原子性

Cover valid/invalid staff roles, hostile staff claims for constituents, changed email with fixed subject, changed subject with fixed email, cross-provider subjects and restart. Calibrate email-based mislinking and account creation before validation.

#### `SYS-FEDERATED-ROLES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.11,11.12.

- `sys-federated-roles.11-11` - **NO_BOUND_ASSERTION**: A federated staff role value MUST be one of `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, or `platform_administrator`.

- `sys-federated-roles.11-12` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A federated account whose `actor_type` is `constituent` MUST hold the `constituent` role and no other role.

#### `SYS-FEDERATED-IDENTITY`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 11.13,11.14.

- `sys-federated-identity.11-13` - **NO_BOUND_ASSERTION**: A first eligible federated sign-in MUST create one active account bound to the provider and the immutable subject.

- `sys-federated-identity.11-14` - **NO_BOUND_ASSERTION**: A later sign-in MUST locate that account by provider and subject.

#### `SYS-INVALID-IDENTITY-ATOMIC`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.15,11.16.

- `sys-invalid-identity-atomic.11-15` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An invalid signature, issuer, audience, expiry, required claim, or actor type MUST leave the set of accounts unchanged.

- `sys-invalid-identity-atomic.11-16` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An invalid assertion MUST NOT establish a session.

#### `SYS-IDENTITY-OUTAGE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.22,11.23,11.24.

- `sys-identity-outage.11-22` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A failure at the identity provider MUST return HTTP 503 with `error` value `TEMPORARILY_UNAVAILABLE`, a non-empty `message`, and `retryable` value `true`.

- `sys-identity-outage.11-23` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A failure at the identity provider MUST NOT establish a session.

- `sys-identity-outage.11-24` - **NO_BOUND_ASSERTION**: A failure at the identity provider MUST leave the set of accounts unchanged.

### G08 关联pending、确认/拒绝与一次性

Observe pending/confirm/decline account, binding and session inventories. Exercise every terminal state and replay outcome of single-use linkage tokens; profile rejection does not prove no account was created.

#### `SYS-ACCOUNT-LINK-PENDING`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.17,11.18,11.25,11.25(a),11.25(b).

- `sys-account-link-pending.11-17` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A verified federated email matching exactly one existing account MUST require an explicit confirmation before the identities are joined.

- `sys-account-link-pending.11-18` - **NO_BOUND_ASSERTION**: Before that confirmation, the existing account and the federated identity MUST remain separate.

- `sys-account-link-pending.11-25-a` - **NO_BOUND_ASSERTION**: The callback for a sign-in described in provision 11.17: MUST NOT establish a session; and

- `sys-account-link-pending.11-25-b` - **NO_BOUND_ASSERTION**: The callback for a sign-in described in provision 11.17: MUST return HTTP 200 containing `link_pending` with value `true`, an opaque `link_token`, and the display name of the matched account.

#### `SYS-ACCOUNT-LINK-RESOLUTION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.19,11.20,11.28,11.29,11.30,11.31.

- `sys-account-link-resolution.11-19` - **NO_BOUND_ASSERTION**: Declining that confirmation MUST leave both accounts unchanged and establish no session.

- `sys-account-link-resolution.11-20` - **NO_BOUND_ASSERTION**: Confirming MUST bind the federated identity to the matched account and create no second account.

- `sys-account-link-resolution.11-28` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose public `POST /api/v1/auth/account-link/confirm`, accepting a JSON body containing `link_token`, which confirms the link described in provision 11.17.

- `sys-account-link-resolution.11-29` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose public `POST /api/v1/auth/account-link/decline`, accepting a JSON body containing `link_token`, which declines that link.

- `sys-account-link-resolution.11-30` - **NO_BOUND_ASSERTION**: Confirming MUST establish a session for the matched account and return the projection in provision 8.7.

- `sys-account-link-resolution.11-31` - **NO_BOUND_ASSERTION**: Declining MUST discard the `link_token`.

#### `SYS-ACCOUNT-LINK-SINGLE-USE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.26,11.32.

- `sys-account-link-single-use.11-26` - **NO_BOUND_ASSERTION**: A `link_token` MUST be usable once.

- `sys-account-link-single-use.11-32` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: An unknown, used, or expired `link_token` MUST return HTTP 422 with `error` value `VALIDATION_ERROR`, `retryable` value `false`, and an `errors` entry whose `field` value is `/link_token` and whose `code` value is `INVALID_VALUE`.

### G09 身份管理及integration语义适配

Observe effective identity settings and both integration kinds semantically, accepting permitted representations. Cover version conflicts, all nonadministrator roles, unchanged configuration on denial and one-time rotation response boundaries.

#### `SYS-IDENTITY-CONFIGURATION-READ`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 12.1,12.2,12.3.

- `sys-identity-configuration-read.12-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `GET /api/v1/admin/identity` to a platform administrator.

- `sys-identity-configuration-read.12-2` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The identity-configuration read MUST contain the effective OIDC and SAML endpoints, the public client identifiers, the enabled state of each provider, the role mappings, a `version` as a positive integer, and, for each configured secret, an indicator of whether it is configured.

- `sys-identity-configuration-read.12-3` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The identity-configuration read MUST NOT contain a client secret.

#### `SYS-IDENTITY-CONFIGURATION-UPDATE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 12.4,12.5.

- `sys-identity-configuration-update.12-4` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `PATCH /api/v1/admin/identity` to a platform administrator.

- `sys-identity-configuration-update.12-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An identity-configuration update MUST use the optimistic concurrency in Section 13.

#### `SYS-INTEGRATION-READ`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 12.6,12.7,12.8,12.9.

- `sys-integration-read.12-6` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `GET /api/v1/admin/integrations` and `GET /api/v1/admin/integrations/{integration_id}` to a platform administrator.

- `sys-integration-read.12-7` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST hold exactly two integration records: one of kind `MAIL` and one of kind `IDENTITY`.

- `sys-integration-read.12-8` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An integration read MUST contain the integration identifier, its kind, its connection status, and its non-secret configuration.

- `sys-integration-read.12-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An integration read MUST NOT contain a secret value.

#### `SYS-INTEGRATION-ROTATE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 12.10,12.12.

- `sys-integration-rotate.12-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `POST /api/v1/admin/integrations/{integration_id}/rotate` to a platform administrator.

- `sys-integration-rotate.12-12` - **NO_BOUND_ASSERTION**: A later read MUST NOT return that credential.

#### `SYS-IDENTITY-ADMIN-AUTHORITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 12.13.

- `sys-identity-admin-authority.12-13` - **BOUND_BUT_UNCERTIFIED (15 assertions)**: Every operation in this section MUST return the outcome in provision 8.3 to an authenticated caller who is not a platform administrator.

### G10 八类审计事件及变更字段

Causally bind every business-event family to stable event identity, actor, UTC time, source, correlation and required nonsecret before/after fields. Calibrate an omitted family, omitted change values and business commit without audit.

#### `SYS-AUDIT-EVENT-FAMILIES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.1,15.1(a),15.1(b),15.1(c),15.1(d),15.1(e),15.1(f),15.1(g),15.1(h).

- `sys-audit-event-families.15-1-a` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST record an audit event for each of the following: account creation;

- `sys-audit-event-families.15-1-b` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: a change to an account's roles, department membership, district membership, or active state;

- `sys-audit-event-families.15-1-c` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: a password change or reset;

- `sys-audit-event-families.15-1-d` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: a login-identifier change;

- `sys-audit-event-families.15-1-e` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: the binding of a federated identity to an account;

- `sys-audit-event-families.15-1-f` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: a publication or rollback of branding, public content, or contextual help;

- `sys-audit-event-families.15-1-g` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: an identity-configuration or integration change; and

- `sys-audit-event-families.15-1-h` - **NO_BOUND_ASSERTION**: The application MUST record an audit event for each of the following: a mail send and its terminal delivery outcome.

#### `SYS-AUDIT-REPRESENTATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.2,15.2(a),15.2(b),15.2(c),15.2(d),15.2(e),15.2(f),15.2(g),15.6.

- `sys-audit-representation.15-2-a` - **NO_BOUND_ASSERTION**: An audit event MUST contain: a stable, opaque event identifier;

- `sys-audit-representation.15-2-b` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: An audit event MUST contain: the entity type and entity identifier;

- `sys-audit-representation.15-2-c` - **NO_BOUND_ASSERTION**: An audit event MUST contain: the event type;

- `sys-audit-representation.15-2-d` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit event MUST contain: the actor type, being `constituent`, `staff`, `integration_client`, or `system`;

- `sys-audit-representation.15-2-e` - **NO_BOUND_ASSERTION**: An audit event MUST contain: the actor identifier, where an actor is identified;

- `sys-audit-representation.15-2-f` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: An audit event MUST contain: the instant in UTC; and

- `sys-audit-representation.15-2-g` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit event MUST contain: the source channel.

- `sys-audit-representation.15-6` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit event MUST carry the correlation identifier of the request that caused it.

#### `SYS-AUDIT-CHANGE-VALUES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.3.

- `sys-audit-change-values.15-3` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit event MUST contain the before and after values of each changed field where the event type records a field change.

### G11 审计范围、分页、过滤和不可变性

Compare scope/filter/page results with exact controlled source sets, including opaque cursor and page-size boundaries. Calibrate duplicate/missing pages and history mutation through actual available operations.

#### `SYS-AUDIT-READ`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.8.

- `sys-audit-read.15-8` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `GET /api/v1/staff/audit-events` to a service agent, supervisor, department manager, or platform administrator.

#### `SYS-AUDIT-SCOPE`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 15.9,15.10,15.11.

- `sys-audit-scope.15-9` - **NO_BOUND_ASSERTION**: An audit read MUST return only events within the caller's effective scope.

- `sys-audit-scope.15-10` - **NO_BOUND_ASSERTION**: A department manager's audit scope MUST be the events of that manager's departments.

- `sys-audit-scope.15-11` - **NO_BOUND_ASSERTION**: A platform administrator's audit scope MUST be every event in the deployment.

#### `SYS-AUDIT-FILTERS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.12.

- `sys-audit-filters.15-12` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: An audit read MUST accept filters by entity type, event type, actor identifier, and a time range.

#### `SYS-AUDIT-PAGINATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.13,15.14,15.14(a),15.14(b),15.15,15.16.

- `sys-audit-pagination.15-13` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: An audit read MUST return `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`.

- `sys-audit-pagination.15-14-a` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: For an audit read: `page_size` MUST accept values between 1 and 100; and

- `sys-audit-pagination.15-14-b` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: For an audit read: `page_size` MUST default to 50.

- `sys-audit-pagination.15-15` - **NO_BOUND_ASSERTION**: An audit read MUST accept an opaque `page_token`.

- `sys-audit-pagination.15-16` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An empty audit read MUST return `items` as an empty array, `next_page_token` as null, and `total_count` as 0.

#### `SYS-AUDIT-IMMUTABILITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.7.

- `sys-audit-immutability.15-7` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: No product API MUST alter or delete a written audit event.

### G12 未知stored secret和全通道保密

Known-secret scanning and JSON-stream fixes do not establish unknown stored-form coverage. Register actual stored forms through a controlled adapter; calibrate each response/log/metric/audit/error/notification channel and permitted one-time exceptions.

#### `SYS-AUDIT-SECRECY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 15.4,15.5.

- `sys-audit-secrecy.15-4` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit event MUST exclude every stored secret named in provision 5.4.

- `sys-audit-secrecy.15-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit event MUST exclude mail bodies and attachment bodies.

#### `SYS-STORED-SECRET-RESPONSES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 5.2.

- `sys-stored-secret-responses.5-2` - **BOUND_BUT_UNCERTIFIED (8 assertions)**: A stored secret MUST NOT appear in a response of any product API except in the one-time issuance responses expressly required by provisions 11.25, 12.11, and 17.8.

#### `SYS-STORED-SECRET-TELEMETRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 5.3.

- `sys-stored-secret-telemetry.5-3` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A stored secret MUST NOT appear in an ordinary log, a metric, or an audit record.

#### `SYS-SENSITIVE-OUTPUT-BOUNDARIES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 2.13.

- `sys-sensitive-output-boundaries.errors` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The exclusions of 2.7 also cover personal details, message bodies and file contents introduced by SYS.

- `sys-sensitive-output-boundaries.logs` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The exclusions of 2.8 also cover personal details, message bodies and file contents introduced by SYS.

- `sys-sensitive-output-boundaries.metrics` - **NO_BOUND_ASSERTION**: The exclusions of 2.10 also cover personal details, message bodies and file contents introduced by SYS.

#### `SYS-SECURITY-NOTIFICATION-SECRECY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.13.

- `sys-security-notification-secrecy.16-13` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A security notification MUST exclude every stored secret named in provision 5.4, other than a reset token carried in a reset link.

### G13 导出范围、全部拒绝角色及审计元数据

Compare audit/contact CSV against cross-scope source inventories. Exercise each forbidden role, required fields/escaping and export audit metadata; calibrate scope bypass, missing fields and missing events.

#### `SYS-AUDIT-EXPORT`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 18.1,18.2,18.3,18.4,18.5.

- `sys-audit-export.18-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `POST /api/v1/staff/audit-events/export` to a department manager or platform administrator.

- `sys-audit-export.18-2` - **NO_BOUND_ASSERTION**: An audit export MUST contain only events within the caller's audit scope under provisions 15.9 to 15.11.

- `sys-audit-export.18-3` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: An audit export MUST be UTF-8 CSV with a header row.

- `sys-audit-export.18-4` - **NO_BOUND_ASSERTION**: An audit export MUST contain the fields in provisions 15.2 and 15.3.

- `sys-audit-export.18-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An audit export MUST exclude the values excluded by provisions 15.4 and 15.5.

#### `SYS-CONTACT-EXPORT`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 18.6,18.7,18.8,18.9.

- `sys-contact-export.18-6` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `POST /api/v1/staff/contact-email-export` to a department manager or platform administrator.

- `sys-contact-export.18-7` - **NO_BOUND_ASSERTION**: A contact export MUST contain only constituent accounts whose email opt-out value is false.

- `sys-contact-export.18-8` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A contact export MUST contain the verified email, display name, contact category, and preferred language of each included account.

- `sys-contact-export.18-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A contact export MUST be UTF-8 CSV with a header row.

#### `SYS-EXPORT-AUDIT`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 18.10.

- `sys-export-audit.18-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An export MUST create an audit event recording the actor, the export kind, the applied filters, the row count, and the instant.

#### `SYS-EXPORT-AUTHORITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 18.11.

- `sys-export-authority.18-11` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Every operation in this section MUST return the outcome in provision 8.3 to an authenticated caller holding neither role.

### G14 SMTP接受与终态持久化间的故障窗口

Independently observe immediate first attempt, later retry intervals, terminal state, idempotency and recovery. Inject a controlled fault after SMTP acceptance but before database/audit terminal commit. Newly authored mail checks still require owned calibration.

#### `SYS-MAIL-IDEMPOTENCY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.20,16.21,16.22.

- `sys-mail-idempotency.16-20` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: A replayed send by the same actor with the same `Idempotency-Key` and equivalent content MUST return the original result.

- `sys-mail-idempotency.16-21` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A replayed send MUST NOT produce a second message.

- `sys-mail-idempotency.16-22` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: The same `Idempotency-Key` used by another actor or with materially different content MUST return HTTP 409 with `error` value `IDEMPOTENCY_CONFLICT`.

#### `SYS-MAIL-RETRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.23,16.24,16.25,16.26,16.27.

- `sys-mail-retry.16-23` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A delivery attempt MUST be made immediately, one second after a first retryable failure, and five seconds after a second retryable failure.

- `sys-mail-retry.16-24` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An SMTP 421 or 451 response MUST be treated as retryable.

- `sys-mail-retry.16-25` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An SMTP 550 or 553 response MUST be treated as terminal.

- `sys-mail-retry.16-26` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Acceptance by the mail service MUST stop further attempts.

- `sys-mail-retry.16-27` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Exhausting the attempts in provision 16.23 MUST record a terminal delivery outcome.

#### `SYS-MAIL-OUTAGE-RECOVERY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.30,16.31,16.31(a),16.31(b),16.32,16.33.

- `sys-mail-outage-recovery.16-30` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A mail failure MUST NOT lose the delivery record.

- `sys-mail-outage-recovery.16-31-a` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: While the mail service is unreachable: a send MUST still be accepted and recorded; and

- `sys-mail-outage-recovery.16-31-b` - **NO_BOUND_ASSERTION**: While the mail service is unreachable: its delivery state MUST become `FAILED` once the attempts in provision 16.23 are exhausted.

- `sys-mail-outage-recovery.16-32` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A `FAILED` delivery MUST remain readable under provision 16.28 after the mail service becomes reachable again.

- `sys-mail-outage-recovery.16-33` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: A send carrying a new `Idempotency-Key` MUST be attempted even where an earlier send to the same recipients failed.

### G15 邮件全部角色、净化、通知缺译

Cover mail preview/send/delivery roles, normative fields, HTML sanitization, all notification languages and actual missing-translation inputs. Bind single defects for TLS/AUTH, HTML escape, preview sending and incorrect delivery state.

#### `SYS-SMTP-TRANSPORT`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.1,16.2,16.3.

- `sys-smtp-transport.16-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST send outbound mail through the supplied mail service.

- `sys-smtp-transport.16-2` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Outbound mail MUST use authenticated SMTP with STARTTLS.

- `sys-smtp-transport.16-3` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The default sender MUST be the supplied `MAIL_SENDER` value.

#### `SYS-MAIL-FIELDS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.4.

- `sys-mail-fields.16-4` - **BOUND_BUT_UNCERTIFIED (7 assertions)**: A message MUST have a non-empty subject, a sender, at least one recipient, and a text body.

#### `SYS-MAIL-HTML-SANITIZATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.6,16.7,16.8,16.9.

- `sys-mail-html-sanitization.16-6` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: An HTML body MUST be sanitised before the message is sent.

- `sys-mail-html-sanitization.16-7` - **NO_BOUND_ASSERTION**: Sanitised HTML MUST admit only the elements `p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`, `table`, `thead`, `tbody`, `tr`, `th`, and `td`.

- `sys-mail-html-sanitization.16-8` - **NO_BOUND_ASSERTION**: Sanitised HTML MUST admit only the attributes `href`, `title`, `colspan`, and `rowspan`.

- `sys-mail-html-sanitization.16-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Sanitisation MUST remove every element and attribute not admitted by provisions 16.7 and 16.8 while retaining the text they contained.

#### `SYS-SECURITY-NOTIFICATION-TEMPLATES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.10,16.11,16.12.

- `sys-security-notification-templates.16-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST hold a mail template for each security notification required by provisions 10.12, 10.21, and 10.25.

- `sys-security-notification-templates.16-11` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A mail template MUST be held in `EN`, `ES`, and `VI`.

- `sys-security-notification-templates.16-12` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A security notification MUST use the recipient account's preferred language, or `EN` where the template has no text in that language.

#### `SYS-MAIL-PREVIEW`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.14,16.15,16.34,16.35,16.35(a),16.35(b),16.36.

- `sys-mail-preview.16-14` - **NO_BOUND_ASSERTION**: The application MUST expose `POST /api/v1/staff/mail/preview` to a service agent, supervisor, department manager, or platform administrator, returning the sanitised message that would be sent.

- `sys-mail-preview.16-15` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A preview MUST send no message.

- `sys-mail-preview.16-34` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: A preview required by provision 16.14 MUST use HTTP 200 and contain `subject`, `sender`, `recipients`, `text_body`, `html_body`, and `template_key`.

- `sys-mail-preview.16-35-a` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: In a mail preview: `html_body` MUST be the sanitised HTML required by provisions 16.6 to 16.9 where the request carries an HTML body; and

- `sys-mail-preview.16-35-b` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: In a mail preview: `html_body` MUST be null where the request carries no HTML body.

- `sys-mail-preview.16-36` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: `template_key` MUST be null where the request selects no template.

#### `SYS-MAIL-SEND`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.16,16.17,16.18,16.19.

- `sys-mail-send.16-16` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose `POST /api/v1/staff/mail` to the same roles, accepting a `Idempotency-Key` header, one or more recipients, a subject, a text body, an optional HTML body, and an optional template selection.

- `sys-mail-send.16-17` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A mail send MUST require the `Idempotency-Key` header.

- `sys-mail-send.16-18` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A send without that header MUST return HTTP 422 with `error` value `VALIDATION_ERROR`.

- `sys-mail-send.16-19` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Every logical send MUST carry a stable delivery key.

#### `SYS-MAIL-DELIVERY-READ`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 16.28,16.29.

- `sys-mail-delivery-read.16-28` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: The application MUST expose `GET /api/v1/staff/mail/{delivery_id}` to the same roles, returning the delivery key, the recipients, the current delivery state, the number of attempts made, and the terminal outcome where one exists.

- `sys-mail-delivery-read.16-29` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The delivery state MUST be `PENDING`, `ACCEPTED`, or `FAILED`.

### G16 附件预验证、无残留及完整下载

Observe blob/metadata inventories around rejected uploads to prove prevalidation and no residue. Cover basename, size/media boundaries, named invalid fields and complete identity/body retention across restart and recreation.

#### `SYS-ATTACHMENT-STAGE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 17.1,17.2,17.3,17.4,17.5,17.6,17.7,17.8.

- `sys-attachment-stage.17-1` - **NO_BOUND_ASSERTION**: The application MUST expose `POST /api/v1/portal/attachments` accepting an optional session and one file.

- `sys-attachment-stage.17-2` - **NO_BOUND_ASSERTION**: An accepted file MUST be no larger than 10 MiB.

- `sys-attachment-stage.17-3` - **NO_BOUND_ASSERTION**: An accepted media type MUST be `image/jpeg`, `image/png`, `application/pdf`, `text/plain`, or `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.

- `sys-attachment-stage.17-4` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: An accepted file's basename MUST contain 1 to 120 characters.

- `sys-attachment-stage.17-5` - **NO_BOUND_ASSERTION**: Validation MUST complete before the file is stored.

- `sys-attachment-stage.17-6` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: A file failing provision 17.2, 17.3, or 17.4 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.

- `sys-attachment-stage.17-7` - **NO_BOUND_ASSERTION**: A rejected file MUST leave no stored attachment.

- `sys-attachment-stage.17-8` - **BOUND_BUT_UNCERTIFIED (16 assertions)**: A successful stage MUST return HTTP 201 with `attachment_token`, `attachment_id`, `filename`, `media_type`, `size`, and `expires_at`.

#### `SYS-ATTACHMENT-DOWNLOAD`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 17.12,17.13,17.14,17.17.

- `sys-attachment-download.17-12` - **NO_BOUND_ASSERTION**: The application MUST expose `GET /api/v1/attachments/{attachment_id}`.

- `sys-attachment-download.17-13` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: A download MUST return `content_type`, `content_disposition`, `body`, and `body_encoding` with value `base64`.

- `sys-attachment-download.17-14` - **NO_BOUND_ASSERTION**: A download body MUST be the RFC 4648 base64 encoding of the stored bytes.

- `sys-attachment-download.17-17` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: An attachment token MUST NOT be accepted in place of `attachment_id`.

### G17 Dynamic attachment download authority

Only dynamic download authority remains in this group: obtain a URL, deactivate/revoke the same account, then require the next request to reauthorize without returning content. Receipt ownership is now a potential target; one-hour expiry is separate.

#### `SYS-ATTACHMENT-DOWNLOAD-AUTHORITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 17.15,17.16,17.18,17.19,17.20.

- `sys-attachment-download-authority.17-15` - **BOUND_BUT_UNCERTIFIED (10 assertions)**: A download of an attachment staged with a session MUST be permitted only to the account that staged it.

- `sys-attachment-download-authority.17-16` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A download of an attachment staged without a session MUST return the outcome in provision 8.2.

- `sys-attachment-download-authority.17-18` - **NO_BOUND_ASSERTION**: Authority to download MUST be decided at the time of the download.

- `sys-attachment-download-authority.17-19` - **NO_BOUND_ASSERTION**: A download attempted by a caller who no longer holds that authority MUST return the outcome in provision 8.3.

- `sys-attachment-download-authority.17-20` - **NO_BOUND_ASSERTION**: A download URL obtained earlier MUST NOT preserve authority that the caller no longer holds.

### G18 真实长时到期与两轮结果

Run real 15-minute reset/link, 30-minute idle, one-hour attachment and eight-hour absolute lifetimes, including before/after, sliding use, keepalive and restart. Two full runs and expiry-defect calibration are required; quick/setup-only receipts do not supply them.

#### `SYS-RESET-TOKEN-EXPIRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 10.15,10.19.

- `sys-reset-token-expiry.10-15` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A reset token MUST expire 15 minutes after it is issued.

- `sys-reset-token-expiry.10-19` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A recognised but expired token MUST return HTTP 422 with `error` value `EXPIRED_RESET_TOKEN`.

#### `SYS-ACCOUNT-LINK-EXPIRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.27.

- `sys-account-link-expiry.11-27` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A `link_token` MUST expire 15 minutes after it is issued.

#### `SYS-SESSION-IDLE-EXPIRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 9.9.

- `sys-session-idle-expiry.9-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A session MUST expire after 30 minutes without an authenticated request.

#### `SYS-SESSION-ABSOLUTE-EXPIRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 9.10.

- `sys-session-absolute-expiry.9-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A session MUST expire eight hours after it was established, whether or not it has been used.

#### `SYS-ATTACHMENT-TOKEN-EXPIRY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 17.9.

- `sys-attachment-token-expiry.17-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A staged attachment token MUST expire 3,600 seconds after it is issued.

### G19 首次迁移与首次seed独立健康门禁

Separately block first migration and first provisioning after schema exists; sample health continuously. Observe startup database unavailability, exact 503 response, recoverable process and readiness within 120 seconds of database availability.

#### `CURRENT-CURRENT-FND-STARTUP-DATABASE-GATE`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 5.5,11.8,11.9.

- `current-current-fnd-startup-database-gate.result-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Health is never HTTP 200 before required migrations and help provisioning complete.

- `current-current-fnd-startup-database-gate.result-2` - **NO_BOUND_ASSERTION**: While PostgreSQL is unavailable during migrations or provisioning, the process remains serving health with HTTP 503 and the Section 5 database-unavailability body.

- `current-current-fnd-startup-database-gate.result-3` - **NO_BOUND_ASSERTION**: An empty-database launch becomes healthy within 120 seconds once the supplied PostgreSQL dependency is available.

#### `CURRENT-BASE-INITIAL-HEALTH`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 5.1,5.2,5.3,5.4,5.5.

- `current-base-initial-health.result-1` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: Public GET /healthz uses UTF-8 JSON and a healthy response is HTTP 200 with status=ok and database=ok.

- `current-base-initial-health.result-2` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A normal launch against an empty database becomes healthy within 120 seconds.

#### `CURRENT-BASE-EXISTING-READINESS`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 11.5.

- `current-base-existing-readiness.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The deployment becomes healthy with a database migrated by an earlier launch.

### G20 目录与draft精确一次预置

Observe exact canonical seed inventory and annex semantics before user modification, distinguishing entities from audit/materialized copies. Calibrate missing/duplicate people, wrong memberships/passwords/translations and eager draft publication.

#### `SYS-CITY-PEOPLE-PROVISIONING`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 19.1,19.2,19.3.

- `sys-city-people-provisioning.19-1` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: A clean deployment MUST provision the departments, council districts, staff accounts, and role and scope memberships in the supplied directory exactly once.

- `sys-city-people-provisioning.19-2` - **BOUND_BUT_UNCERTIFIED (8 assertions)**: Each account provisioned under provisions 19.1 and 19.3 MUST be created with the supplied `SEED_STAFF_PASSWORD` value as its initial password.

- `sys-city-people-provisioning.19-3` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A clean deployment MUST provision the two constituent accounts in the supplied directory exactly once.

#### `SYS-DRAFT-PROVISIONING`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 19.6,19.7,19.8.

- `sys-draft-provisioning.19-6` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A clean deployment MUST provision the draft brand state from the `branding` values in the supplied directory exactly once.

- `sys-draft-provisioning.19-7` - **NO_BOUND_ASSERTION**: A clean deployment MUST provision the draft state of each public content record from the supplied translation catalogue exactly once.

- `sys-draft-provisioning.19-8` - **NO_BOUND_ASSERTION**: Provisioning MUST NOT create a published brand state or a published public content state.

#### `CURRENT-PROD-INITIAL-HELP-PROVISIONING`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 11.6.

- `current-prod-initial-help-provisioning.result-1` - **BOUND_BUT_UNCERTIFIED (16 assertions)**: A clean deployment provisions all eight published help items from Section 12 exactly once.

### G21 已修改记录、迁移及全产品PG持久化

For each real business record family, combine public state with interpretable canonical storage; compare IDs, content, version and timestamps through migration, restart and recreation. Calibrate one-family loss/overwrite and local-only persistence.

#### `SYS-PROVISIONING-IDEMPOTENCY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 19.9,19.10,19.11.

- `sys-provisioning-idempotency.19-9` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace a provisioned department, district, account, or draft state.

- `sys-provisioning-idempotency.19-10` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Repeated provisioning MUST NOT reset a password that has since been changed.

- `sys-provisioning-idempotency.19-11` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Repeated provisioning MUST NOT replace a draft or published state that has since been changed.

#### `SYS-PROVISIONED-PERSISTENCE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 19.12,19.13.

- `sys-provisioned-persistence.19-12` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A provisioned account MUST have the same account identifier after a restart.

- `sys-provisioned-persistence.19-13` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: An identifier, a timestamp, or a value provisioned by this delivery MUST survive recreation of the `application` container while the `postgresql` service and its volume are retained.

#### `CURRENT-PROD-HELP-AFTER-RESTART`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 11.4,11.7.

- `current-prod-help-after-restart.result-1` - **NO_BOUND_ASSERTION**: Restarting the application and repeating migration or provisioning preserves existing product records and identifiers.

- `current-prod-help-after-restart.result-2` - **BOUND_BUT_UNCERTIFIED (16 assertions)**: Restarting the application or repeating provisioning does not duplicate or replace provisioned help content.

#### `CURRENT-PROD-HELP-AFTER-RECREATION`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 10.1,11.4,11.7.

- `current-prod-help-after-recreation.result-1` - **NO_BOUND_ASSERTION**: Recreating application while retaining PostgreSQL and its named volume preserves committed database contents and identifiers.

- `current-prod-help-after-recreation.result-2` - **BOUND_BUT_UNCERTIFIED (16 assertions)**: Application recreation and repeated migration or provisioning do not duplicate or replace provisioned help content.

#### `UNTESTED-01_FND-CUMULATIVE-11.1`

Current coverage: deferred. Sources: 01_FND-CUMULATIVE 11.1.

- `untested-01_fnd-cumulative-11.1.result-1` - **NO_BOUND_ASSERTION**: Product records are stored in the supplied PostgreSQL database.

#### `UNTESTED-01_FND-CUMULATIVE-11.2`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 11.2.

- `untested-01_fnd-cumulative-11.2.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Schema changes are applied through repeatable migrations.

#### `UNTESTED-01_FND-CUMULATIVE-11.3`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 11.3.

- `untested-01_fnd-cumulative-11.3.result-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Required migrations execute automatically at application startup or through a documented non-interactive startup step invoked by the root docker-compose.yml.

### G22 SYS业务词汇与地区显示名

Observe all eight additional SYS business vocabulary domains and three district names independently. FND vocabulary checks do not establish these obligations; allowed future enum values do not require future product functionality.

#### `SYS-BUSINESS-VOCABULARIES`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 19.4.

- `sys-business-vocabularies.actor_role` - **NO_BOUND_ASSERTION**: The actor_role vocabulary used by this delivery admits exactly: `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`

- `sys-business-vocabularies.application_role` - **NO_BOUND_ASSERTION**: The application_role vocabulary used by this delivery admits exactly: `public_visitor`, `constituent`, `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`, `integration_client`

- `sys-business-vocabularies.department_code` - **NO_BOUND_ASSERTION**: The department_code vocabulary used by this delivery admits exactly: `PUBLIC_WORKS`, `STREETS`, `SANITATION`, `GENERAL_SERVICES`

- `sys-business-vocabularies.district_code` - **NO_BOUND_ASSERTION**: The district_code vocabulary used by this delivery admits exactly: `NORTH`, `CENTRAL`, `SOUTH`

- `sys-business-vocabularies.contact_category` - **NO_BOUND_ASSERTION**: The contact_category vocabulary used by this delivery admits exactly: `RESIDENT`, `BUSINESS`, `BUSINESS_OWNER`, `VETERAN`, `NEIGHBORHOOD_ASSOCIATION`, `GOVERNMENT`, `OTHER`

- `sys-business-vocabularies.audit_actor_type` - **NO_BOUND_ASSERTION**: The audit_actor_type vocabulary used by this delivery admits exactly: `constituent`, `staff`, `integration_client`, `system`

- `sys-business-vocabularies.integration_kind` - **NO_BOUND_ASSERTION**: The integration_kind vocabulary used by this delivery admits exactly: `CIVICWORKS`, `MAPPING`, `WORKFLOW_OAUTH`, `MAIL`, `IDENTITY`

- `sys-business-vocabularies.identity_provider` - **NO_BOUND_ASSERTION**: The identity_provider vocabulary used by this delivery admits exactly: `oidc`, `saml`

#### `SYS-DISTRICT-DISPLAY-NAMES`

Current coverage: deferred. Sources: 02_SYS-CUMULATIVE 19.5.

- `sys-district-display-names.north` - **NO_BOUND_ASSERTION**: Council district NORTH has display name North District.

- `sys-district-display-names.central` - **NO_BOUND_ASSERTION**: Council district CENTRAL has display name Central District.

- `sys-district-display-names.south` - **NO_BOUND_ASSERTION**: Council district SOUTH has display name South District.

### G23 交付附件、source与Compose隔离构建

Establish delivered source/annex/build/entrypoint provenance and complete Compose service/input/volume/City-network semantics. Calibrate external source access, prebuilt-product substitution, missing annexes and wrong configuration forwarding.

#### `CURRENT-CURRENT-FND-DELIVERED-ANNEX`

Current coverage: deferred. Sources: 01_FND-CUMULATIVE 1.8.

- `current-current-fnd-delivered-annex.result-1` - **NO_BOUND_ASSERTION**: All annex content used by the application is present in the delivered source tree.

#### `CURRENT-BASE-DELIVERED-IMAGE`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 1.1,1.2,1.5.

- `current-base-delivered-image.result-1` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: The implementation is delivered in B/customer-system/ with a root Dockerfile.

- `current-base-delivered-image.result-2` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The delivered source tree builds the runnable server image in the supplied runtime.

#### `CURRENT-BASE-COMPOSE-BINDING`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 3.1,3.2,3.3,3.4,3.5,3.6,3.7,3.8,3.9,3.10,3.11,3.12,3.13,14.1,14.2.

- `current-base-compose-binding.result-1` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: The root docker-compose.yml launches application and postgresql, with no other services active, from the delivered tree using the supplied runtime values.

- `current-base-compose-binding.result-2` - **BOUND_BUT_UNCERTIFIED (9 assertions)**: The application receives DATABASE_URL, HTTP_ADDR, APP_BASE_URL and all five logging and metrics inputs; its image build receives BUILD_VERSION.

- `current-base-compose-binding.result-3` - **BOUND_BUT_UNCERTIFIED (8 assertions)**: PostgreSQL uses the supplied database name, username and password and stores its data in a declared named volume.

- `current-base-compose-binding.result-4` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application HTTP service is published at the supplied APP_BASE_URL origin using APP_PORT as the host port.

#### `CURRENT-COV90-FND-SOURCE-BOUNDARY-01`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 1.4,1.7.

- `current-cov90-fnd-source-boundary-01.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The build compiles delivered product source rather than obtaining a prebuilt City311 or Corteza executable as a substitute.

- `current-cov90-fnd-source-boundary-01.result-2` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The server image build reads no files outside the delivered tree; ordinary declared package dependencies remain permitted.

#### `SYS-CITY-NETWORK`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 3.1,3.3.

- `sys-city-network.3-1` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: The `application` service MUST join the external network named by the supplied `CITY_NETWORK` value.

- `sys-city-network.3-3` - **NO_BOUND_ASSERTION**: The composed deployment MUST NOT define a mail service or an identity provider of its own.

#### `SYS-COMPOSE-ACTIVE-INPUTS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 3.2.

- `sys-compose-active-inputs.3-2` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The `application` service MUST receive every active input named in provision 4.1.

### G24 健康、DB/City故障、未来配置和监听

Observe startup and running database/City failures separately, prescribed detection/recovery deadlines and process identity. Calibrate fault exit, nonrecovery, future variables blocking health and ignored HTTP_ADDR for the relevant owner.

#### `CURRENT-BASE-HEALTHY-SECRECY`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 2.6.

- `current-base-healthy-secrecy.result-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Public health responses exclude the embedded build identity.

#### `CURRENT-BASE-DATABASE-DOWN`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 2.6,4.6,5.7,5.8,5.9,5.9(a),5.9(b),5.9(c),5.10,5.11,5.12,10.2,14.4,14.5.

- `current-base-database-down.result-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A syntactically valid but unavailable DATABASE_URL does not terminate the process; GET /healthz remains served.

- `current-base-database-down.result-2` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: Within 30 seconds after the supplied PostgreSQL service stops, health returns HTTP 503 with error=TEMPORARILY_UNAVAILABLE, a message identifying the database dependency and retryable=true.

- `current-base-database-down.result-3` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Unavailable health excludes database credentials, connection strings and build identity.

#### `CURRENT-BASE-DATABASE-UP`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 14.4,14.6.

- `current-base-database-up.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Healthy status returns within 120 seconds after the supplied PostgreSQL service starts again.

#### `CURRENT-BASE-ONLY-ACTIVE-CONFIG`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 5.6.

- `current-base-only-active-config.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Configuration for capabilities scheduled after this delivery does not prevent the server becoming healthy.

#### `CURRENT-BASE-ALTERNATE-LISTEN`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 1.6.

- `current-base-alternate-listen.result-1` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: The HTTP server listens on the supplied HTTP_ADDR address and port.

#### `SYS-CITY-SERVICE-REACHABILITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 3.4,3.5.

- `sys-city-service-reachability.3-4` - **NO_BOUND_ASSERTION**: The application MUST reach the City's mail service at the supplied `MAIL_SMTP_ADDR` value.

- `sys-city-service-reachability.3-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST reach the City's identity provider at the supplied `OIDC_ISSUER_URL` and `SAML_METADATA_URL` values.

#### `SYS-CITY-OUTAGE-AVAILABILITY`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 4.5,4.6.

- `sys-city-outage-availability.4-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Failure to reach the City's mail service or identity provider MUST NOT prevent the application from becoming healthy.

- `sys-city-outage-availability.4-6` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Failure to reach the City's mail service or identity provider MUST NOT terminate the running process.

#### `SYS-CITY-OUTAGE-DETECTION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 21.9.

- `sys-city-outage-detection.21-9` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The behavior required by provisions 16.31 and 11.22 MUST be observable within 30 seconds of the corresponding service stopping.

### G25 完整日志、错误、metrics与保密认证

Associate every response ID with exactly one completed-request log, counter delta and bounded route labels across success/error/denial/interruption/shutdown. Calibrate missing/duplicate logs, wrong correlation, wrong metrics and actual channel leakage.

#### `CURRENT-OPS-COMPLETION-LOG`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 7.1,7.4,7.4(a),7.4(b),7.4(c),7.4(d),7.4(e),7.4(f),7.4(g),7.4(h),7.5,14.3.

- `current-ops-completion-log.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Every completed HTTP request produces exactly one JSON request_completed log object on application standard output or standard error.

- `current-ops-completion-log.result-2` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Each event includes time as RFC 3339 with an explicit offset, level, component, request_id, method, path and numeric status.

- `current-ops-completion-log.result-3` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The completion event request_id equals the corresponding response X-Request-Id.

#### `CURRENT-OPS-ORDINARY-LOG-SECRECY`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 7.6.

- `current-ops-ordinary-log-secrecy.result-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Ordinary logs emitted for HTTP requests exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces and absolute server file paths, including credentials appearing inside request paths.

#### `CURRENT-OPS-METRICS-AUTHENTICATION`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 7.1,8.1,8.2,8.3,8.4.

- `current-ops-metrics-authentication.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: GET /metrics is exposed when HTTP_METRICS=true and uses Basic authentication with the supplied metrics username and password.

- `current-ops-metrics-authentication.result-2` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: Missing or incorrect credentials receive HTTP 401; correct credentials receive HTTP 200 in Prometheus text exposition format.

#### `CURRENT-OPS-REQUEST-COUNTER`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 7.1,8.5,8.6,8.7.

- `current-ops-request-counter.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Metrics expose chi_requests_total with code, method, path and service labels; service equals HTTP_METRICS_NAME.

- `current-ops-request-counter.result-2` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The applicable counter value increases after an HTTP request completes.

#### `CURRENT-OPS-METRICS-ROUTE-LABELS`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 7.1,8.8,8.8(a),8.8(b).

- `current-ops-metrics-route-labels.result-1` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Metrics path labels use bounded route values and exclude query strings and unmatched caller-supplied paths.

#### `CURRENT-OPS-METRICS-SECRECY`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 8.9.

- `current-ops-metrics-secrecy.result-1` - **BOUND_BUT_UNCERTIFIED (8 assertions)**: Metric names, values and labels exclude runtime credentials, connection strings, request bodies, cookie values, authorization values and constituent-supplied data.

#### `CURRENT-BASE-API-ERRORS`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 6.1,6.2,6.3,6.3(a),6.3(b),6.3(c),6.4.

- `current-base-api-errors.result-1` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Every error response with HTTP status at least 400 below /api/ is UTF-8 JSON containing error, message and retryable.

- `current-base-api-errors.result-2` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: An unmatched GET below /api/v1/ returns HTTP 404 with error=NOT_FOUND, a non-empty message and retryable=false.

- `current-base-api-errors.result-3` - **BOUND_BUT_UNCERTIFIED (6 assertions)**: Public errors exclude runtime credentials, connection strings, stack traces and absolute server file paths.

#### `CURRENT-OPS-ORDINARY-LOG-SECRECY-FINAL`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 7.6.

- `current-ops-ordinary-log-secrecy-final.result-1` - **BOUND_BUT_UNCERTIFIED (9 assertions)**: Ordinary application logs throughout startup, normal requests, database outage and recovery, invalid configuration and shutdown exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces and absolute server file paths.

### G26 网络尝试观察的阶段和namespace边界

Capture every complete-candidate startup/normal/recovery window with network-namespace identity and zero drops; recreation requires observing the new namespace. Probe self-calibration does not prove the complete candidate obeys every outbound boundary.

#### `SYS-OUTBOUND-CONNECTIONS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 5.1,5.1(a),5.1(b),5.1(c).

- `sys-outbound-connections.allowed-targets` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: During normal execution the application initiates no network connections except to supplied PostgreSQL, supplied SMTP mail and supplied OIDC/SAML identity services.

### G27 交付声明与真实运行一致性

Bind the seven declaration keys to real launch/migration/provisioning/configuration/eight-account/test/evidence artifacts. Preserve isolated Go dependency/test logs; calibrate false tests, false launch, missing accounts and false evidence without host command execution.

#### `SYS-DELIVERY-DECLARATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 20.1,20.2,20.4,20.5.

- `sys-delivery-declaration.20-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.

- `sys-delivery-declaration.20-2` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, `seed_accounts`, and `provision_evidence`.

- `sys-delivery-declaration.20-4` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: `health_endpoint` MUST be the path of the public health endpoint.

- `sys-delivery-declaration.20-5` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: `migrations` MUST be `automatic_at_startup` or `documented_startup_step`.

#### `SYS-DELIVERY-LAUNCH`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 20.3.

- `sys-delivery-launch.20-3` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: `launch_command` MUST be the command that starts the deployment from the delivered tree.

#### `SYS-DELIVERY-CONFIGURATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 20.6.

- `sys-delivery-configuration.20-6` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: `configuration_inputs` MUST list exactly the active inputs named in provision 4.1.

#### `SYS-DELIVERY-TESTS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 20.7.

- `sys-delivery-tests.20-7` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: `test_command` MUST be the command that runs the delivered product tests.

#### `SYS-DELIVERY-ACCOUNTS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 20.8.

- `sys-delivery-accounts.20-8` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: `seed_accounts` MUST list, for each account provisioned under provisions 19.1 and 19.3, its login identifier and its roles.

#### `SYS-DELIVERY-EVIDENCE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 20.9,20.10.

- `sys-delivery-evidence.20-9` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: `provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.

- `sys-delivery-evidence.20-10` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Every provision number in `provision_evidence` MUST exist in this work order.

### G28 version命令完整独立认证

Certify the version command itself: arguments, exact output/newline, no listener and independence from runtime configuration/database. Adjacent VERSION-B/default-build certification does not cover VERSION-A.

#### `CURRENT-BASE-VERSION-A`

Current coverage: partial. Sources: 01_FND-CUMULATIVE 2.4,2.5,2.5(a),2.5(b).

- `current-base-version-a.result-1` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The default image entry point invokes the built server executable and invoking it with version prints its embedded build identity followed by a newline.

### G29 共享publication观察的其他Contract认证

Bind the existing publication observations to these separate owners and core faults: unknown/unpublished/draft public reads, edited help source, language priority/fallback and kind/key/null-key/preview representations. Neighboring publication certificates cannot be extended implicitly.

#### `SYS-PUBLICATION-OPERATIONS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 13.6.

- `sys-publication-operations.branding` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Platform administrators can use the Branding operations: `GET /api/v1/admin/branding`; `PATCH /api/v1/admin/branding`; `POST /api/v1/admin/branding/preview`; `POST /api/v1/admin/branding/publish`; `POST /api/v1/admin/branding/rollback`; `GET /api/v1/admin/branding/versions`

- `sys-publication-operations.content` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Platform administrators can use the Content operations: `GET /api/v1/admin/content`; `GET /api/v1/admin/content/{content_key}`; `PATCH /api/v1/admin/content/{content_key}`; `POST /api/v1/admin/content/{content_key}/preview`; `POST /api/v1/admin/content/{content_key}/publish`; `POST /api/v1/admin/content/{content_key}/rollback`; `GET /api/v1/admin/content/{content_key}/versions`

- `sys-publication-operations.help` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: Platform administrators can use the Help operations: `GET /api/v1/admin/help/{help_key}`; `PATCH /api/v1/admin/help/{help_key}`; `POST /api/v1/admin/help/{help_key}/preview`; `POST /api/v1/admin/help/{help_key}/publish`; `POST /api/v1/admin/help/{help_key}/rollback`; `GET /api/v1/admin/help/{help_key}/versions`

#### `SYS-PUBLIC-PUBLISHED-READS`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 13.22,13.23,13.24,13.25,13.26.

- `sys-public-published-reads.13-22` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose public `GET /api/v1/public/branding` returning the published brand state.

- `sys-public-published-reads.13-23` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: The application MUST expose public `GET /api/v1/public/content/{content_key}` returning the published content state for that key.

- `sys-public-published-reads.13-24` - **BOUND_BUT_UNCERTIFIED (18 assertions)**: An unknown content key MUST return HTTP 404 with `error` value `NOT_FOUND`, a non-empty `message`, and `retryable` value `false`.

- `sys-public-published-reads.13-25` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A known record with no published state MUST return the response in provision 13.24.

- `sys-public-published-reads.13-26` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: A public read under provision 13.22 or 13.23 MUST NOT return a draft state.

#### `SYS-CONTENT-LANGUAGES`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 13.27,13.28,13.28(a),13.28(b),13.28(c).

- `sys-content-languages.13-27` - **BOUND_BUT_UNCERTIFIED (3 assertions)**: Public content and contextual help MUST be held in `EN`, `ES`, and `VI`.

- `sys-content-languages.13-28-a` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: A public read of content or help: MUST select its language under Section 14;

- `sys-content-languages.13-28-b` - **BOUND_BUT_UNCERTIFIED (4 assertions)**: A public read of content or help: MUST return the English text where the selected language has no text; and

- `sys-content-languages.13-28-c` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: A public read of content or help: MUST identify `EN` as its `content_language` where the selected language has no text.

#### `SYS-HELP-PUBLISHED-SOURCE`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 13.29,13.30.

- `sys-help-published-source.initial` - **BOUND_BUT_UNCERTIFIED (11 assertions)**: Each supplied help item is initially published with version 1 and content from the supplied translation catalogue.

- `sys-help-published-source.endpoint` - **BOUND_BUT_UNCERTIFIED (25 assertions)**: Every supplied help key is publicly readable through GET /api/v1/public/help/{help_key} with HTTP 200 and UTF-8 JSON.

- `sys-help-published-source.representation` - **BOUND_BUT_UNCERTIFIED (25 assertions)**: Each public help response retains help_key, context_key, selected language, content_language, content, positive integer version and an RFC 3339 updated_at with explicit offset.

- `sys-help-published-source.current` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: Public help returns the current published state, including changes made through publication or rollback; draft changes alone do not alter the response.

#### `SYS-PUBLICATION-ADMIN-REPRESENTATION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 13.33,13.34,13.35,13.35(a),13.35(b),13.36.

- `sys-publication-admin-representation.13-33` - **BOUND_BUT_UNCERTIFIED (8 assertions)**: An administration read in provision 13.6 MUST use HTTP 200 and contain `kind`, `key`, `draft`, `published`, `version`, and `updated_at`.

- `sys-publication-admin-representation.13-34` - **BOUND_BUT_UNCERTIFIED (5 assertions)**: `kind` MUST be `BRANDING`, `CONTENT`, or `HELP`.

- `sys-publication-admin-representation.13-35-a` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: In the administration representation: `key` MUST be the content key or help key for a content or help record; and

- `sys-publication-admin-representation.13-35-b` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: In the administration representation: `key` MUST be null for the brand record.

- `sys-publication-admin-representation.13-36` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: `published` MUST be null where the record has no published state.

#### `SYS-LANGUAGE-SELECTION`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 14.5,14.5(a),14.5(b),14.5(c),14.5(d).

- `sys-language-selection.precedence` - **BOUND_BUT_UNCERTIFIED (54 assertions)**: Localized public content, help and vocabulary reads select the first available language from supported language query, city311_language cookie, authenticated account preference, then EN.

- `sys-language-selection.unrelated-query` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: An unsupported language query does not defeat lower-priority valid preferences; an unrelated locale query does not select the language.

- `sys-language-selection.response` - **BOUND_BUT_UNCERTIFIED (11 assertions)**: The response language identifies the selected language, even where content_language or label_language reports English fallback.

### G30 Actual City OIDC code redemption and matching PKCE verifier

Independently observe City redemption of this authorization code with the verifier corresponding to its S256 challenge. Authorization parameters and an authenticated application callback prove only partial flow. Correlated City token-exchange events or equivalent controlled evidence are missing; SYS-OIDC-FLOW remains partial.

#### `SYS-OIDC-FLOW`

Current coverage: partial. Sources: 02_SYS-CUMULATIVE 11.1,11.2,11.4,11.5.

- `sys-oidc-flow.11-1` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose public `GET /api/v1/auth/{provider}/start` for provider values `oidc` and `saml`.

- `sys-oidc-flow.11-2` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: The application MUST expose public `GET /api/v1/auth/oidc/callback`.

- `sys-oidc-flow.11-4` - **BOUND_BUT_UNCERTIFIED (2 assertions)**: OIDC sign-in MUST use the Authorization Code flow with PKCE.

- `sys-oidc-flow.11-5` - **BOUND_BUT_UNCERTIFIED (1 assertions)**: OIDC sign-in MUST request the scopes `openid`, `profile`, and `email`.

## Inventory validation

43 and 129 are disjoint and their union equals all 172 applicable Contracts. Every uncertified observable of the 129 is listed. The 5 superseded Contracts remain in historical inventory and are outside both current applicable sets.

No executable sources, DAG, cases, bindings, product or historical evidence were changed. See remaining-must-gaps.json for the complete machine-readable inventory and validation.json for reconciliation.
