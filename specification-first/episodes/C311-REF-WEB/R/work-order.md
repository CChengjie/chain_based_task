# Work order WEB: responsive browser applications

Work order version: 2026.1-draft

The City is extending the supplied product with browser shell, navigation, identity journeys, platform views, responsive behaviour, localisation, and accessibility.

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


## 3. Browser delivery

**3.1** The delivered product MUST serve its browser applications from the composed production deployment.

**3.2** The public and staff experiences MUST use responsive browser applications.

**3.3** The supported viewport classes follow this table. Each row is independently addressable by class.

| Class | CSS-pixel width | Required behaviour |
| --- | --- | --- |
| Mobile | 360-767 | Single-column layouts where needed; navigation, forms, data cards or tables, and primary actions remain usable. |
| Tablet | 768-1023 | Adaptive navigation and multi-column layouts keep every required action visible. |
| Desktop | 1024-1920 | Full supported workflows remain usable while the document viewport stays within device width. |

**3.4** A native mobile application MUST NOT be required for any journey in this work order.

**3.5** The browser application MUST obtain server locations from the supplied deployment configuration.

**3.6** The minimum supported clients follow this table. Each row is independently addressable by client family.

| Client family | Minimum version | Applicable viewport |
| --- | --- | --- |
| Microsoft Edge on Windows 10 or later | 128 | Desktop |
| Google Chrome on Windows 10 or later | 128 | Desktop |
| Firefox on Windows 10 or macOS 13 or later | 128 | Desktop |
| Safari on macOS 13 or later | 17 | Desktop |
| Safari on iOS or iPadOS | 17 | Mobile or tablet |
| Chrome on Android | 128 | Mobile or tablet |

**3.7** Every supported client MUST complete each supported workflow with an equivalent server-visible outcome.


## 4. Navigation and state

**4.1** The public navigation MUST provide Home, Service Catalogue, Submit a request, Check request status, Help, language selection, Sign in, Register, Forgot password, Reset password, Account, and My requests entries.

**4.2** The staff navigation MUST provide Requests, Constituents, Workflows, Reports, and role-appropriate Administration entries.

**4.3** Refreshing an authorised page MUST preserve the authenticated session.

**4.4** Refreshing an authorised page MUST preserve the current route.

**4.5** Refreshing an authorised page MUST preserve server-saved state.

**4.6** Navigation away from unsaved edits MUST warn the user.

**4.7** Cancelling an unsaved-edit warning MUST retain the edits.

**4.8** Confirming an unsaved-edit warning MUST discard the edits and reload server-saved state.

**4.9** An unauthorised route MUST show a user-readable access-denied state.

**4.10** A deleted resource route MUST show a user-readable not-found state.


## 5. Identity and localisation

**5.1** The staff sign-in view MUST offer the supplied OIDC and SAML providers.

**5.2** The constituent sign-in view MUST offer the supplied OIDC provider and accepted local account flows.

**5.3** An identity-provider failure MUST return to the login view with a recoverable explanation.

**5.4** The portal MUST support English, Spanish, and Vietnamese.

**5.5** English MUST be the default and fallback language.

**5.6** The language selector MUST be available before sign-in.

**5.7** The language selector MUST be available after sign-in.

**5.8** A language selection MUST persist for the browser session.

**5.9** An authenticated constituent's language selection MUST persist to the account.

**5.10** Changing language MUST preserve the current route, server-saved state, and valid entered values.

**5.11** A missing translation MUST render the corresponding English fallback text.


## 6. Platform views

**6.1** The staff application MUST provide views for workflow definitions and execution history.

**6.2** The staff application MUST provide the accepted report catalogue and builder views.

**6.3** The administration application MUST provide branding, content, help, category, custom-field, identity, and integration views according to the caller's role.

**6.4** Contextual help MUST open without discarding the user's current work.

**6.5** Closing contextual help MUST return focus to its invoking control.

**6.6** A view whose server operation is unavailable in the supplied product MUST show a stable unavailable state without fabricating persisted data.


## 7. Branding and public content

**7.1** A platform administrator MUST be able to configure organisation name, logo, favicon, portal wallpaper, login header, public header text, public footer text, primary colour, accent colour, and font family.

**7.2** The public font catalogue MUST contain System Sans, Inter, and Source Sans 3.

**7.3** A branding change:

**(a)** MUST support preview;

**(b)** MUST require explicit publication before affecting the public product;

**(c)** MUST preserve version history; and

**(d)** MUST support rollback to the immediately previous published version.

**7.4** A platform administrator MUST be able to preview branding at mobile, tablet, and desktop widths before publication.

**7.5** A published brand MUST expose administrator-supplied alternative text for its logo.

**7.6** Published primary and accent colours MUST satisfy the contrast requirements applicable to the supported accessible journeys.

**7.7** An administrator MUST be able to manage Home, Service Catalogue, Help, Footer, and Terms content objects.

**7.8** A public content object:

**(a)** MUST have a draft state;

**(b)** MUST support preview;

**(c)** MUST require explicit publication before becoming public;

**(d)** MUST preserve version history;

**(e)** MUST support rollback; and

**(f)** MUST expose only its selected published version on the public portal.


## 8. Accessibility and interaction

**8.1** The login journey MUST conform to WCAG 2.2 Level AA.

**8.2** Every interactive control in a supported journey MUST be keyboard operable in a logical focus order.

**8.3** Every interactive control in a supported journey MUST show a visible focus indicator.

**8.4** Every input in a supported journey MUST have a programmatically associated label.

**8.5** A validation error MUST be programmatically associated with its affected input.

**8.6** A form MUST provide a validation-error summary.

**8.7** A status change or asynchronous error MUST be announced to assistive technology without discarding the current page context.

**8.8** A modal dialog MUST receive focus when opened.

**8.9** A modal dialog MUST contain focus while open.

**8.10** A modal dialog MUST return focus to its invoking control when closed.

**8.11** A route change MUST move focus to the main heading or equivalent landmark.

**8.12** Menus, dialogs, tabs, autocomplete, date selection, file selection, map-marker coordinates, tables, card alternatives, and bulk controls MUST be keyboard operable when present.

**8.13** Primary actions MUST remain reachable by keyboard, pointer, and touch.


## 9. Delivery notes

**9.1** The delivered tree MUST contain `DELIVERY-NOTES.md`.

**9.2** The delivery notes MUST identify the build, test, launch, health, and migration commands that apply to this delivery.

**9.3** The delivery notes MUST identify the work-order provisions addressed by each delivery-specific verification command.

**9.4** The delivery notes MUST describe every remaining operational limitation that affects a required public outcome.


## 10. Execution frame

**10.1** The product MUST launch from `B/customer-system/` through the composed command documented by the supplied runtime.

**10.2** The product MUST become reachable at the supplied `APP_BASE_URL`.

**10.3** The public health operation MUST distinguish a ready database from a required unavailable database.

**10.4** Customer-operated services in `runtime/` MUST be started before the product when the runtime README says so.

**10.5** Implementation choices remain open except for the interfaces, values, and externally significant outcomes fixed by this work order and its annexes.
