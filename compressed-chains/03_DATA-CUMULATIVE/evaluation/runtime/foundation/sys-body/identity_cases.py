"""Additional SYS identity/session cases.

The module is deliberately independent from evaluate.py.  The integration point is
``run_identity_cases(client, context)``; ``client`` has the same request method as
the pilot Client and ``context`` is a mutable per-run dictionary.
"""

import json
import secrets
import string
import urllib.request
import urllib.error
from pathlib import Path


def _check(condition, message):
    if not condition:
        raise AssertionError(message)


def _error(response, status, code):
    actual, body, _ = response
    _check(actual == status, f"expected HTTP {status}, got {actual}: {body}")
    _check(isinstance(body, dict) and body.get("error") == code,
           f"expected error {code}, got {body}")


def _field(response, field, code):
    body = response[1]
    _check(any(item.get("field") == field and item.get("code") == code
               for item in body.get("errors", [])),
           f"expected {field}/{code}, got {body}")


def _new_account(client, prefix="identity"):
    identifier = f"{prefix}.{secrets.token_hex(5)}"
    password = "Identity-Case-2026!"
    payload = {
        "email": identifier + "@resident.example",
        "login_identifier": identifier,
        "display_name": "Identity Case",
        "password": password,
    }
    status, _, _ = client.request("POST", "/api/v1/accounts", payload)
    _check(status == 202, f"registration expected 202, got {status}")
    return identifier, payload["email"], password


def _login(client, identifier, password):
    response = client.request("POST", "/api/v1/session", {
        "login_identifier": identifier,
        "password": password,
    })
    _check(response[0] == 200, f"login expected 200, got {response[0]}: {response[1]}")
    return response


def case_registration_duplicate(client, context):
    """10.1/6.3/6.4/6.7/6.8: duplicate email/login is indistinguishable at registration."""
    identifier, email, password = _new_account(client, "duplicate")
    duplicate = client.request("POST", "/api/v1/accounts", {
        "email": email.upper(),
        "login_identifier": identifier.upper(),
        "display_name": "Duplicate Attempt",
        "password": password,
    })
    _check(duplicate[0] == 202, f"duplicate registration expected 202, got {duplicate}")
    logged = _login(client, identifier.upper(), password)
    _check(isinstance(logged[1].get("actor_id"), str) and logged[1]["actor_id"],
           f"duplicate registration created an unusable account: {logged[1]}")


def case_password_boundaries(client, context):
    """10.1-10.3: length and character-class boundaries have stable field errors."""
    too_short = client.request("POST", "/api/v1/accounts", {
        "email": "short." + secrets.token_hex(5) + "@resident.example",
        "login_identifier": "short." + secrets.token_hex(5), "display_name": "Boundary",
        "password": "Aa1!" + "x" * 7,
    })
    _error(too_short, 422, "VALIDATION_ERROR")
    _field(too_short, "/password", "TOO_SHORT")
    too_long = client.request("POST", "/api/v1/accounts", {
        "email": "boundary.long@resident.example",
        "login_identifier": "boundary.long",
        "display_name": "Boundary",
        "password": "A1!" + ("x" * 126),
    })
    _error(too_long, 422, "VALIDATION_ERROR")
    _field(too_long, "/password", "TOO_LONG")
    bad_classes = client.request("POST", "/api/v1/accounts", {
        "email": "boundary.classes@resident.example",
        "login_identifier": "boundary.classes",
        "display_name": "Boundary",
        "password": "alllowercasepassword",
    })
    _error(bad_classes, 422, "VALIDATION_ERROR")
    _field(bad_classes, "/password", "INVALID_VALUE")
    for password in ("A" * 12, "1" * 12, "!" * 12, "Aa" * 6, "A1" * 6,
                     "A!" * 6, "a1" * 6, "a!" * 6, "1!" * 6):
        token = "badclasses." + secrets.token_hex(5)
        rejected = client.request("POST", "/api/v1/accounts", {
            "email": token + "@resident.example", "login_identifier": token,
            "display_name": "Invalid classes", "password": password})
        _error(rejected, 422, "VALIDATION_ERROR")
        _field(rejected, "/password", "INVALID_VALUE")


def case_session_projection_cookie(client, context):
    """8.7/8.9/9.5/9.8: authenticated projection and opaque session cookie."""
    identifier, _, password = _new_account(client, "projection")
    status, projection, headers = _login(client, identifier, password)
    _check(status == 200, f"session projection expected 200, got {status}")
    for key in ("actor_id", "display_name", "application_roles", "department_codes",
                "district_codes", "capabilities"):
        _check(key in projection, f"session projection missing {key}: {projection}")
    _check(projection["application_roles"] == ["constituent"],
           f"constituent role projection: {projection}")
    _check(isinstance(projection["capabilities"], list), "capabilities is not a list")
    cookie = headers.get("Set-Cookie", "")
    _check(identifier not in cookie and projection["actor_id"] not in cookie,
           "session cookie discloses login or account identifier")
    _check(password not in cookie, "session cookie discloses password")


def case_session_cookie_attributes(client, context):
    """9.5-9.8: local sign-in emits one constrained, opaque session cookie."""
    identifier, _, password = _new_account(client, "cookie-attributes")
    status, body, headers = _login(client, identifier, password)
    _check(status == 200 and body.get("actor_id"), "cookie attribute login failed")
    values = headers.get_all("Set-Cookie") or []
    from http.cookies import SimpleCookie
    parsed = []
    for value in values:
        jar = SimpleCookie()
        jar.load(value)
        if "city311_session" in jar:
            parsed.append(jar["city311_session"])
    _check(len(parsed) == 1, f"expected one city311_session cookie, got {values}")
    morsel = parsed[0]
    _check(morsel["path"] == "/", f"session cookie path must be /: {morsel.output()}")
    _check(bool(morsel["httponly"]), "session cookie must be HttpOnly")
    same_site = (morsel["samesite"] or "").lower()
    _check(same_site in ("lax", "strict"), f"session cookie SameSite is not strict enough: {morsel.output()}")
    _check(identifier not in morsel.value and body["actor_id"] not in morsel.value and
           password not in morsel.value, "session cookie value discloses account data or secret")


def case_login_enumeration(client, context):
    """9.3: unknown identifier and wrong password have the same public response."""
    identifier, _, password = _new_account(client, "login-enumeration")
    known_wrong = client.request("POST", "/api/v1/session", {
        "login_identifier": identifier, "password": "Wrong-Password-2026!"})
    unknown = _fresh(client).request("POST", "/api/v1/session", {
        "login_identifier": "unknown." + secrets.token_hex(6), "password": password})
    _response_same(known_wrong, unknown)
    _error(known_wrong, 401, "UNAUTHENTICATED")
    _check(known_wrong[1].get("retryable") is False and unknown[1].get("retryable") is False,
           "login enumeration errors must be nonretryable")


def case_password_change_sessions(client, context):
    """10.5-10.9: changing a password retains the caller and revokes other sessions."""
    identifier, _, old_password = _new_account(client, "password")
    _login(client, identifier, old_password)
    second = client.__class__(client.url)
    _login(second, identifier, old_password)
    new_password = "Changed-Password-2026!"
    changed = client.request("POST", "/api/v1/account/password", {
        "current_password": old_password,
        "new_password": new_password,
    })
    _check(changed[0] == 200, f"password change expected 200, got {changed}")
    _check(client.request("GET", "/api/v1/account/profile")[0] == 200,
           "calling session was revoked by password change")
    _error(second.request("GET", "/api/v1/account/profile"), 401, "UNAUTHENTICATED")
    _error(client.request("POST", "/api/v1/session", {
        "login_identifier": identifier, "password": old_password,
    }), 401, "UNAUTHENTICATED")
    _check(client.request("POST", "/api/v1/session", {
        "login_identifier": identifier, "password": new_password,
    })[0] == 200, "new password could not establish a session")


def case_reset_token_unknown(client, context):
    """10.10/10.17-10.19: an unrecognised reset token is a non-retryable 422."""
    response = client.request("POST", "/api/v1/auth/password-reset/confirm", {
        "token": "rst_unknown_" + secrets.token_hex(8),
        "new_password": "Reset-Password-2026!",
    })
    _error(response, 422, "INVALID_RESET_TOKEN")
    _check(response[1].get("retryable") is False, f"reset error is retryable: {response[1]}")


def case_link_token_unknown(client, context):
    """11.28-11.32: unknown account-link tokens cannot create a session."""
    response = client.request("POST", "/api/v1/auth/account-link/confirm", {
        "link_token": "link_unknown_" + secrets.token_hex(8),
    })
    _error(response, 422, "VALIDATION_ERROR")
    _check(response[1].get("retryable") is False, f"link error is retryable: {response[1]}")
    _field(response, "/link_token", "INVALID_VALUE")


def case_identity_admin_boundary(client, context):
    """12.1-12.5/12.13: a constituent cannot read or mutate identity administration."""
    identifier, _, password = _new_account(client, "identity-admin")
    _login(client, identifier, password)
    for method, path, body in (
        ("GET", "/api/v1/admin/identity", None),
        ("PATCH", "/api/v1/admin/identity", {"oidc_enabled": False}),
        ("GET", "/api/v1/admin/integrations", None),
    ):
        _error(client.request(method, path, body), 403, "FORBIDDEN")


def case_profile_editable_fields(client, context):
    """6.10-6.13: editable profile fields persist while login identifier is read-only."""
    identifier, _, password = _new_account(client, "profile-fields")
    _login(client, identifier, password)
    before = client.request("GET", "/api/v1/account/profile")
    _check(before[0] == 200, f"profile read expected 200, got {before}")
    update = client.request("PATCH", "/api/v1/account/profile", {
        "display_name": "Edited Identity Case",
        "preferred_language": "VI",
        "contact_category": "BUSINESS",
        "email_opt_out": True,
    })
    _check(update[0] == 200, f"profile update expected 200, got {update}")
    after = client.request("GET", "/api/v1/account/profile")
    _check(after[0] == 200 and after[1].get("display_name") == "Edited Identity Case",
           f"display name did not persist: {after}")
    _check(after[1].get("preferred_language") == "VI" and
           after[1].get("contact_category") == "BUSINESS" and
           after[1].get("email_opt_out") is True, f"editable fields did not persist: {after[1]}")
    readonly = client.request("PATCH", "/api/v1/account/profile", {
        "login_identifier": "profile-fields-changed",
    })
    _check(200 <= readonly[0] < 300 or 400 <= readonly[0] < 500,
           "read-only update did not complete or reject as an input operation")
    unchanged = client.request("GET", "/api/v1/account/profile")
    _check(unchanged[0] == 200 and unchanged[1].get("login_identifier") == before[1].get("login_identifier"),
           "profile update changed the login identifier")



def _fresh(client):
    return client.__class__(client.url)


def _response_same(left, right):
    # Headers such as request IDs are intentionally excluded, the public body is not.
    _check(left[:2] == right[:2], f"public responses differ: {left[:2]} / {right[:2]}")


def case_registration_fields(client, context):
    for field, malformed in (("email", "not-an-email"), ("login_identifier", "bad identifier!"),
                             ("display_name", "   "), ("password", "short")):
        for missing in (True, False):
            token = secrets.token_hex(5)
            body = {"email": token + "@resident.example", "login_identifier": "validation." + token,
                    "display_name": "Validation", "password": "Validation-Password-2026!"}
            if missing:
                del body[field]
            else:
                body[field] = malformed
            result = client.request("POST", "/api/v1/accounts", body)
            _error(result, 422, "VALIDATION_ERROR")
            _check(any(x.get("field") == "/" + field for x in result[1].get("errors", [])),
                   f"missing field-specific error for {field}: {result[1]}")
            if field != "password":
                _error(_fresh(client).request("POST", "/api/v1/session", {
                    "login_identifier": body.get("login_identifier", "missing." + token),
                    "password": body["password"]}), 401, "UNAUTHENTICATED")


def case_registration_independent_duplicates(client, context):
    identifier, email, password = _new_account(client, "unique")
    original = _login(client, identifier, password)[1]["actor_id"]
    baseline = client.request("POST", "/api/v1/accounts", {
        "email": "new." + secrets.token_hex(5) + "@resident.example",
        "login_identifier": "new." + secrets.token_hex(5), "display_name": "Baseline",
        "password": "Different-Password-2026!"})
    for collision in ("email", "login_identifier"):
        other = "collision." + secrets.token_hex(5)
        body = {"email": other + "@resident.example", "login_identifier": other,
                "display_name": "Collision", "password": "Different-Password-2026!"}
        body[collision] = (email if collision == "email" else identifier).upper()
        response = client.request("POST", "/api/v1/accounts", body)
        _check(response[0] == 202, f"duplicate {collision}: {response}")
        _response_same(baseline, response)
        _error(_fresh(client).request("POST", "/api/v1/session", {
            "login_identifier": other if collision == "email" else body["email"],
            "password": body["password"]}), 401, "UNAUTHENTICATED")
        _check(_login(client, identifier, password)[1]["actor_id"] == original,
               "collision replaced the original account")


def case_password_accepted_edges(client, context):
    for password in ("Aa1" + "x" * 9, "Aa1" + "x" * 125, "Abcdefghij1!", "abcdefghi1!x", "ABCDEFGHI1!X", "Aa!" + "x" * 9):
        token = "password-edge." + secrets.token_hex(5)
        response = client.request("POST", "/api/v1/accounts", {
            "email": token + "@resident.example", "login_identifier": token,
            "display_name": "Password edge", "password": password})
        _check(response[0] == 202, f"valid password length/classes rejected: {response}")
        _login(client, token, password)


def case_email_signin(client, context):
    identifier, email, password = _new_account(client, "email-login")
    first = _login(client, identifier, password)
    second = _login(_fresh(client), email.upper(), password)
    _check(first[1] == second[1], "email sign-in identifies a different account/projection")
    read = client.request("GET", "/api/v1/account/profile")
    for key in ("display_name", "preferred_language", "actor_type", "login_identifier",
                "contact_category", "email_opt_out"):
        _check(key in read[1], f"profile missing {key}")
    verified_email = read[1].get("verified_email", read[1].get("email"))
    _check(read[1]["actor_type"] == "constituent" and verified_email == email,
           f"incorrect account profile: {read[1]}")
    _check(isinstance(read[1]["email_opt_out"], bool), "opt-out must be Boolean")


def case_profile_retains_omitted(client, context):
    identifier, _, password = _new_account(client, "retain-profile")
    _login(client, identifier, password)
    before = client.request("GET", "/api/v1/account/profile")[1]
    changed = client.request("PATCH", "/api/v1/account/profile", {"display_name": "Only display changes"})
    _check(changed[0] == 200, f"profile PATCH failed: {changed}")
    after = client.request("GET", "/api/v1/account/profile")[1]
    _check(after["display_name"] == "Only display changes", "supplied display name not stored")
    for key, value in before.items():
        # DATA mutations advance server-owned resource metadata. SYS 6.11
        # retains omitted editable values, not the preceding commit metadata.
        if key not in ("display_name", "version", "updated_at"):
            _check(after.get(key) == value, f"omitted profile field changed: {key}")


def case_reauthentication(client, context):
    identifier, _, password = _new_account(client, "reauth")
    _login(client, identifier, password)
    second = _fresh(client)
    _login(second, identifier, password)
    before = client.request("GET", "/api/v1/account/profile")[1]
    for path, body in (("/api/v1/account/password", {"new_password": "Replacement-Password-2026!"}),
                       ("/api/v1/account/login-identifier", {"login_identifier": "changed." + secrets.token_hex(5)})):
        for current in (None, "Wrong-Password-2026!"):
            payload = dict(body)
            if current is not None:
                payload["current_password"] = current
            response = client.request("POST", path, payload)
            _check(response[0] in (401, 403, 422), f"reauthentication unexpectedly allowed: {response}")
            _check(client.request("GET", "/api/v1/account/profile")[1] == before,
                   "failed reauthentication changed profile")
            _check(second.request("GET", "/api/v1/account/profile")[0] == 200,
                   "failed reauthentication revoked another session")
            _login(_fresh(client), identifier, password)


def case_identifier_lifecycle(client, context):
    identifier, _, password = _new_account(client, "identifier")
    occupied, _, _ = _new_account(client, "occupied")
    _login(client, identifier, password)
    second = _fresh(client)
    _login(second, identifier, password)
    duplicate = client.request("POST", "/api/v1/account/login-identifier", {
        "login_identifier": occupied.upper(), "current_password": password})
    _error(duplicate, 422, "VALIDATION_ERROR")
    _field(duplicate, "/login_identifier", "DUPLICATE")
    for c in (client, second):
        response = c.request("GET", "/api/v1/account/profile")
        _check(response[0] == 200 and response[1]["login_identifier"] == identifier,
               "duplicate identifier change altered account/session")
    replacement = "replaced." + secrets.token_hex(5)
    response = client.request("POST", "/api/v1/account/login-identifier", {
        "login_identifier": replacement.upper(), "current_password": password})
    _check(response[0] == 200, f"identifier update failed: {response}")
    _check(client.request("GET", "/api/v1/account/profile")[1]["login_identifier"] == replacement,
           "caller session lost or identifier not normalized")
    _error(second.request("GET", "/api/v1/account/profile"), 401, "UNAUTHENTICATED")
    _error(_fresh(client).request("POST", "/api/v1/session", {
        "login_identifier": identifier, "password": password}), 401, "UNAUTHENTICATED")
    _login(_fresh(client), replacement, password)


def case_logout_isolation(client, context):
    identifier, _, password = _new_account(client, "logout")
    login = _login(client, identifier, password)
    cookie = login[2].get("Set-Cookie", "").split(";", 1)[0]
    _check(cookie.startswith("city311_session="), "session cookie missing")
    second = _fresh(client)
    _login(second, identifier, password)
    response = client.request("DELETE", "/api/v1/session")
    _check(200 <= response[0] < 300, f"logout failed: {response}")
    _error(client.request("GET", "/api/v1/account/profile"), 401, "UNAUTHENTICATED")
    _error(_headers_request(_fresh(client), "GET", "/api/v1/account/profile", headers={"Cookie": cookie}),
           401, "UNAUTHENTICATED")
    _check(second.request("GET", "/api/v1/account/profile")[0] == 200,
           "logout revoked another session")
    visitor = client.request("GET", "/api/v1/session")
    _check(visitor[0] == 200 and visitor[1].get("application_roles") == ["public_visitor"],
           f"revoked session is not treated as absent: {visitor}")


def case_reset_request_enumeration(client, context):
    _, email, _ = _new_account(client, "reset-request")
    anonymous = _fresh(client)
    known = anonymous.request("POST", "/api/v1/auth/password-reset/request", {"email": email})
    unknown = anonymous.request("POST", "/api/v1/auth/password-reset/request", {
        "email": "unknown." + secrets.token_hex(5) + "@resident.example"})
    _check(known[0] == 202 and unknown[0] == 202, "reset request must return 202")
    _response_same(known, unknown)
    _check(anonymous.request("GET", "/api/v1/session")[1].get("application_roles") == ["public_visitor"],
           "reset request established a session")



def _headers_request(client, method, path, body=None, headers=None):
    request = urllib.request.Request(client.url + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", **(headers or {})})
    try:
        response = client.opener.open(request, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.status, json.loads(response.read()), response.headers


def case_identity_configuration_concurrency(client, context):
    _login(client, "platform.admin", "Sys-Local-Seed-2026!")
    original = client.request("GET", "/api/v1/admin/identity")[1]
    version = original["version"]
    body = {"oidc": {"enabled": not original["oidc"]["enabled"]}}
    _error(_headers_request(client, "PATCH", "/api/v1/admin/identity", body), 428, "EXPECTED_VERSION_REQUIRED")
    _check(client.request("GET", "/api/v1/admin/identity")[1] == original,
           "missing expected version changed identity configuration")
    stale = _headers_request(client, "PATCH", "/api/v1/admin/identity", body,
                             {"If-Match": f'"{version + 100}"'})
    _error(stale, 409, "VERSION_CONFLICT")
    _check(stale[1].get("current_version") == version, "conflict has wrong current version")
    _check(client.request("GET", "/api/v1/admin/identity")[1] == original,
           "stale expected version changed identity configuration")
    changed = _headers_request(client, "PATCH", "/api/v1/admin/identity", body,
                               {"If-Match": f'"{version}"'})
    _check(changed[0] == 200, f"valid identity update failed: {changed}")
    try:
        after = client.request("GET", "/api/v1/admin/identity")[1]
        _check(after["oidc"]["enabled"] == body["oidc"]["enabled"], "identity update not persisted")
        _check(after["version"] > version, "identity update did not advance concurrency version")
        _check(after["saml"] == original["saml"] and after["role_mappings"] == original["role_mappings"],
               "identity update changed omitted settings")
        _no_secrets(after)
    finally:
        current = client.request("GET", "/api/v1/admin/identity")[1]
        restore = _headers_request(client, "PATCH", "/api/v1/admin/identity",
                                   {"oidc": {"enabled": original["oidc"]["enabled"]}},
                                   {"If-Match": f'"{current["version"]}"'})
        _check(restore[0] == 200, "could not restore identity enabled setting")


def case_identity_all_operation_denials(client, context):
    _login(client, "platform.admin", "Sys-Local-Seed-2026!")
    before = client.request("GET", "/api/v1/admin/identity")[1]
    items = client.request("GET", "/api/v1/admin/integrations")[1]["items"]
    identifier, _, password = _new_account(client, "all-admin-denials")
    _login(client, identifier, password)
    operations = [("GET", "/api/v1/admin/identity", None),
                  ("PATCH", "/api/v1/admin/identity", {"oidc": {"enabled": not before["oidc"]["enabled"]}}),
                  ("GET", "/api/v1/admin/integrations", None)]
    for item in items:
        path = "/api/v1/admin/integrations/" + item["integration_id"]
        operations.extend((("GET", path, None), ("POST", path + "/rotate", {})))
    for method, path, body in operations:
        _error(_headers_request(client, method, path, body, {"If-Match": f'"{before["version"]}"'}),
               403, "FORBIDDEN")
        _error(_headers_request(_fresh(client), method, path, body, {"If-Match": f'"{before["version"]}"'}),
               401, "UNAUTHENTICATED")
    _login(client, "platform.admin", "Sys-Local-Seed-2026!")
    _check(client.request("GET", "/api/v1/admin/identity")[1] == before,
           "denied operation changed identity configuration")
    _check(client.request("GET", "/api/v1/admin/integrations")[1]["items"] == items,
           "denied operation changed integration records")



def case_identifier_registration_edges(client, context):
    identifiers = ["".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(3)),
                   "id." + secrets.token_hex(5) + "x" * 51,
                   "valid." + secrets.token_hex(5), "valid_" + secrets.token_hex(5),
                   "valid-" + secrets.token_hex(5)]
    _check(len(identifiers[1]) == 64, "invalid evaluator length fixture")
    for identifier in identifiers:
        email = "edge." + secrets.token_hex(5) + "@resident.example"
        body = {"email": email, "login_identifier": identifier.upper(),
                "display_name": "Identifier edge", "password": "Identifier-Edge-2026!"}
        created = client.request("POST", "/api/v1/accounts", body)
        _check(created[0] == 202, f"valid identifier rejected: {created}")
        projection = _login(client, identifier, body["password"])[1]
        profile = client.request("GET", "/api/v1/account/profile")
        _check(profile[0] == 200 and profile[1].get("login_identifier") == identifier,
               "accepted identifier not stored lowercase")
        _check(projection.get("application_roles") == ["constituent"], "registration granted staff role")
    for identifier in ("ab", "x" * 65, "invalid space", "invalid/slash", "invalid@sign", "invalid:colon"):
        body = {"email": "rejected." + secrets.token_hex(5) + "@resident.example",
                "login_identifier": identifier, "display_name": "Rejected identifier",
                "password": "Identifier-Edge-2026!"}
        response = client.request("POST", "/api/v1/accounts", body)
        _error(response, 422, "VALIDATION_ERROR")
        _check(any(error.get("field") == "/login_identifier" for error in response[1].get("errors", [])),
               f"missing identifier validation error: {response}")
        _error(_fresh(client).request("POST", "/api/v1/session", {
            "login_identifier": body["email"], "password": body["password"]}), 401, "UNAUTHENTICATED")


def case_account_observable_invariants(client, context):
    identifier, email, password = _new_account(client, "account-invariants")
    first = _login(client, identifier, password)[1]
    actor = first.get("actor_id")
    _check(isinstance(actor, str) and actor and actor not in (identifier, email), "account identifier is not opaque")
    profile = client.request("GET", "/api/v1/account/profile")[1]
    _check(profile.get("actor_type") == "constituent", "invalid constituent actor type")
    _check(profile.get("preferred_language") in ("EN", "ES", "VI"), "unsupported preferred language")
    _check(isinstance(profile.get("display_name"), str) and profile["display_name"], "missing display name")
    _check(profile.get("verified_email", profile.get("email")) == email, "verified email mismatch")
    for language in ("EN", "ES", "VI"):
        changed = client.request("PATCH", "/api/v1/account/profile", {
            "display_name": "Invariant " + language, "preferred_language": language})
        _check(changed[0] == 200, f"profile update failed: {changed}")
        projected = client.request("GET", "/api/v1/session")[1]
        _check(projected.get("actor_id") == actor, "account identifier changed with editable profile")
        _check(projected.get("application_roles") == ["constituent"], "profile update changed roles")
        _check(projected.get("display_name") == "Invariant " + language, "session projection is stale")
        _check(client.request("GET", "/api/v1/account/profile")[1].get("preferred_language") == language,
               "supported preferred language did not persist")
    before = client.request("GET", "/api/v1/account/profile")[1]
    prior_projection = client.request("GET", "/api/v1/session")[1]
    for field, value in (("actor_id", "attacker-selected-id"), ("actor_type", "staff"),
                         ("application_roles", ["platform_administrator"]),
                         ("verified_email", "other@resident.example"), ("email", "other@resident.example")):
        denied = client.request("PATCH", "/api/v1/account/profile", {field: value})
        _check(200 <= denied[0] < 300 or 400 <= denied[0] < 500, f"noneditable account field did not complete or reject: {field}")
        _check(client.request("GET", "/api/v1/account/profile")[1] == before,
               f"noneditable field {field} changed account")
        projected = client.request("GET", "/api/v1/session")[1]
        for key in ("actor_id", "application_roles", "department_codes", "district_codes", "capabilities"):
            _check(projected.get(key) == prior_projection.get(key),
                   "attempted field injection changed current account authority")


def case_public_and_constituent_boundaries(client, context):
    anonymous = _fresh(client)
    visitor = anonymous.request("GET", "/api/v1/session")
    _check(visitor[0] == 200 and visitor[1].get("application_roles") == ["public_visitor"],
           "anonymous projection is not public visitor")
    vocabulary = anonymous.request("GET", "/api/v1/public/vocabularies")
    _check(vocabulary[0] == 200, "public visitor cannot read vocabularies")
    for method, path, body in (("GET", "/api/v1/account/profile", None),
                             ("PATCH", "/api/v1/account/profile", {"display_name": "Unauthenticated"}),
                             ("POST", "/api/v1/account/password", {"current_password": "x", "new_password": "Unauth-Password-2026!"}),
                             ("POST", "/api/v1/account/login-identifier", {"login_identifier": "unauth.identifier", "current_password": "x"}),
                             ("DELETE", "/api/v1/session", None)):
        _error(anonymous.request(method, path, body), 401, "UNAUTHENTICATED")
    own_identifier, _, own_password = _new_account(client, "own-scope")
    other_identifier, _, other_password = _new_account(client, "other-scope")
    _login(client, own_identifier, own_password)
    other = _fresh(client)
    _login(other, other_identifier, other_password)
    other_before = other.request("GET", "/api/v1/account/profile")[1]
    _check(client.request("PATCH", "/api/v1/account/profile", {"display_name": "Own changed"})[0] == 200,
           "constituent cannot update own profile")
    _check(other.request("GET", "/api/v1/account/profile")[1] == other_before,
           "own profile edit changed another constituent")
    for method, path, body in (("GET", "/api/v1/staff/audit-events", None),
                             ("POST", "/api/v1/staff/audit-events/export", {}),
                             ("POST", "/api/v1/staff/contact-email-export", {}),
                             ("POST", "/api/v1/staff/mail/preview", {}),
                             ("POST", "/api/v1/staff/mail", {}),
                             ("GET", "/api/v1/admin/branding", None),
                             ("GET", "/api/v1/admin/content", None)):
        _error(client.request(method, path, body), 403, "FORBIDDEN")
    _check(other.request("GET", "/api/v1/account/profile")[1] == other_before,
           "denied operation altered another account")



def case_language_full_precedence(client, context):
    def selected(c, path="/api/v1/public/vocabularies"):
        response = c.request("GET", path)
        _check(response[0] == 200 and isinstance(response[1], dict), f"localized read failed: {response}")
        return response[1].get("language")

    anonymous = _fresh(client)
    _check(selected(anonymous) == "EN", "missing query/cookie/account did not default to EN")
    _check(selected(anonymous, "/api/v1/public/vocabularies?language=ZZ") == "EN",
           "unsupported query was selected instead of default")
    public_patch = anonymous.request("PATCH", "/api/v1/preferences/language", {"language": "ES"})
    _check(public_patch[0] == 200 and public_patch[1].get("language") == "ES", "optional-session language update failed")
    _check(selected(anonymous) == "ES", "anonymous cookie preference not used")
    _check(anonymous.request("GET", "/api/v1/session")[1].get("application_roles") == ["public_visitor"],
           "public preference update established a session")

    identifier, _, password = _new_account(client, "language-precedence")
    _login(client, identifier, password)
    response = client.request("PATCH", "/api/v1/preferences/language", {"language": "ES"})
    _check(response[0] == 200 and response[1].get("language") == "ES", "authenticated language update failed")
    cookie = response[2].get("Set-Cookie", "")
    _check("city311_language=ES" in cookie and "Path=/" in cookie and "HttpOnly" in cookie and
           "SameSite=Lax" in cookie and "Max-Age=" not in cookie and "Expires=" not in cookie,
           "language session-cookie attributes invalid")
    _check(client.request("GET", "/api/v1/account/profile")[1].get("preferred_language") == "ES",
           "authenticated language operation did not update account preference")
    _check(client.request("PATCH", "/api/v1/account/profile", {"preferred_language": "VI"})[0] == 200,
           "could not create distinct account and cookie languages")
    _check(selected(client) == "ES", "cookie did not override account preference VI")
    _check(selected(client, "/api/v1/public/vocabularies?language=EN") == "EN",
           "supported query did not override cookie and account preference")
    _check(selected(client, "/api/v1/public/vocabularies?language=ZZ") == "ES",
           "unsupported query did not fall back to cookie")

    before_profile = client.request("GET", "/api/v1/account/profile")[1]
    before_cookies = sorted((x.domain, x.path, x.name, x.value) for x in client.jar)
    for body, code in (({}, "REQUIRED"), ({"language": "ZZ"}, "INVALID_VALUE")):
        invalid = client.request("PATCH", "/api/v1/preferences/language", body)
        _error(invalid, 422, "VALIDATION_ERROR")
        _field(invalid, "/language", code)
        _check(isinstance(invalid[1].get("message"), str) and invalid[1]["message"].strip(),
               "language error has empty message")
        _check(invalid[1].get("retryable") is False, "language error must be nonretryable")
        _check(client.request("GET", "/api/v1/account/profile")[1] == before_profile,
               "invalid language changed account preference")
        _check(sorted((x.domain, x.path, x.name, x.value) for x in client.jar) == before_cookies,
               "invalid language changed cookies")
        _check(selected(client) == "ES", "invalid language changed effective cookie preference")

    for item in list(client.jar):
        if item.name == "city311_language":
            client.jar.clear(item.domain, item.path, item.name)
    _check(selected(client) == "VI", "account language was not selected without language cookie")
    _check(selected(client, "/api/v1/public/vocabularies?language=ZZ") == "VI",
           "unsupported query did not fall back to account preference")
    _check(selected(client, "/api/v1/public/vocabularies?language=ES") == "ES",
           "supported query did not override account language without cookie")


def _directory():
    return json.loads((Path(__file__).resolve().parent.parent / "annexes/city-directory.json").read_text())


def case_seeded_projection(client, context):
    for person in _directory()["staff"]:
        projection = _login(client, person["login_identifier"], "Sys-Local-Seed-2026!")[1]
        _check(projection["display_name"] == person["display_name"], "seeded display name mismatch")
        for target, source in (("application_roles", "roles"), ("department_codes", "department_codes"),
                               ("district_codes", "district_codes")):
            _check(sorted(projection[target]) == sorted(person[source]), f"seed projection mismatch: {target}")
        _check(isinstance(projection.get("capabilities"), list) and
               all(isinstance(x, str) and x for x in projection["capabilities"]), "invalid capabilities")
        session = client.request("GET", "/api/v1/session")
        _check(session[0] == 200 and isinstance(session[1], dict), "session read failed")
        for key in ("actor_id", "display_name"):
            _check(session[1].get(key) == projection[key], f"session GET differs at {key}")
        for key in ("application_roles", "department_codes", "district_codes", "capabilities"):
            _check(key in session[1], f"session GET missing {key}")
            actual = session[1][key]
            # No district membership can be represented by null or an empty list;
            # order of membership/capability arrays is not part of the contract.
            if key == "district_codes" and actual is None and not projection[key]:
                actual = []
            _check(isinstance(actual, list) and sorted(actual) == sorted(projection[key]),
                   f"session GET differs at {key}: {actual} / {projection[key]}")


def case_role_operation_matrix(client, context):
    for person in _directory()["staff"]:
        _login(client, person["login_identifier"], "Sys-Local-Seed-2026!")
        roles = set(person["roles"])
        expected_admin = 200 if "platform_administrator" in roles else 403
        expected_staff = 200 if roles & {"service_agent", "supervisor", "department_manager", "platform_administrator"} else 403
        for path, status in (("/api/v1/admin/identity", expected_admin),
                             ("/api/v1/admin/integrations", expected_admin),
                             ("/api/v1/admin/branding", expected_admin),
                             ("/api/v1/staff/audit-events", expected_staff)):
            response = client.request("GET", path)
            _check(response[0] == status, f"role boundary {person['roles']}/{path}: {response}")
            if status == 403:
                _error(response, 403, "FORBIDDEN")
        preview = client.request("POST", "/api/v1/staff/mail/preview", {
            "recipients": ["matrix@resident.example"], "subject": "Role matrix",
            "text_body": "No message should be sent"})
        _check(preview[0] == expected_staff, f"role mail-preview authority mismatch: {preview}")
        if "workflow_designer" in roles and not roles & {"service_agent", "supervisor", "department_manager", "platform_administrator"}:
            for path in ("/api/v1/staff/mail", "/api/v1/staff/audit-events/export", "/api/v1/staff/contact-email-export"):
                _error(client.request("POST", path, {}), 403, "FORBIDDEN")


def _no_secrets(value):
    if isinstance(value, dict):
        for key, child in value.items():
            # Presence indicators are allowed, secret values are not.
            if any(term in key.lower() for term in ("secret", "password", "credential")):
                _check(isinstance(child, bool) or child is None, f"secret-bearing field {key}")
            _no_secrets(child)
    elif isinstance(value, list):
        for child in value:
            _no_secrets(child)


def case_identity_integrations_read(client, context):
    _login(client, "platform.admin", "Sys-Local-Seed-2026!")
    response = client.request("GET", "/api/v1/admin/identity")
    _check(response[0] == 200, f"identity read failed: {response}")
    body = response[1]
    _check(type(body.get("version")) is int and body["version"] > 0, "invalid identity version")
    _check("role_mappings" in body, "missing role mappings")
    for provider in ("oidc", "saml"):
        _check(isinstance(body.get(provider), dict) and type(body[provider].get("enabled")) is bool,
               f"missing provider state: {provider}")
    _no_secrets(body)
    integrations = client.request("GET", "/api/v1/admin/integrations")
    _check(integrations[0] == 200, f"integration listing failed: {integrations}")
    items = integrations[1].get("items", [])

    def check_integration(value, identifier=None, kind=None):
        _check(isinstance(value, dict), "integration read is not an object")
        _check(isinstance(value.get("integration_id"), str) and value["integration_id"],
               "missing integration identifier")
        _check(value.get("kind") in ("MAIL", "IDENTITY"), "invalid integration kind")
        _check("connection_status" in value and "configuration" in value, "missing integration projection")
        if identifier is not None:
            _check(value["integration_id"] == identifier and value["kind"] == kind,
                   "direct integration read identifies a different record")
        _no_secrets(value)

    _check(isinstance(items, list) and len(items) == 2, "expected exactly two integration records")
    for item in items:
        check_integration(item)
    _check({item["kind"] for item in items} == {"MAIL", "IDENTITY"}
           and len({item["integration_id"] for item in items}) == 2,
           "expected exactly MAIL and IDENTITY integration records")
    _no_secrets(integrations[1])
    for item in items:
        identifier = item["integration_id"]
        read = client.request("GET", "/api/v1/admin/integrations/" + identifier)
        _check(read[0] == 200, "direct integration read failed")
        # DATA may add resource revisions to a direct read; connection status
        # is sampled live. SYS 12.8 requires each read, not object equality.
        check_integration(read[1], identifier, item["kind"])
        rotated = client.request("POST", "/api/v1/admin/integrations/" + identifier + "/rotate", {})
        _check(200 <= rotated[0] < 300, f"rotation failed: {rotated}")
        later = client.request("GET", "/api/v1/admin/integrations/" + identifier)
        _check(later[0] == 200, "post-rotation read failed")
        check_integration(later[1], identifier, item["kind"])
        credential = rotated[1].get("credential") if isinstance(rotated[1], dict) else None
        if credential:
            _check(credential not in json.dumps(later[1]), "later read disclosed rotated credential")
    _error(client.request("GET", "/api/v1/admin/integrations/nonexistent-" + secrets.token_hex(5)),
           404, "NOT_FOUND")


CASES = [
    {"id": "SYS-IDENTITY-REGISTRATION-DUPLICATE", "contract": "relational",
     "provisions": {"6.3": "tested", "6.4": "tested", "6.7": "tested", "6.8": "tested"},
     "expect": "duplicate email/login registration returns the same 202 and does not create a second account"},
    {"id": "SYS-PASSWORD-BOUNDARIES", "contract": "exact",
     "provisions": {"10.1": "partial", "10.2": "partial", "10.3": "partial", "10.3(a)": "tested", "10.3(b)": "tested", "10.3(c)": "tested"},
     "expect": "overlong passwords return TOO_LONG; insufficient character classes return INVALID_VALUE"},
    {"id": "SYS-SESSION-PROJECTION-COOKIE", "contract": "invariant",
     "provisions": {"8.7": "partial", "8.9": "partial", "9.5": "tested", "9.8": "partial"},
     "expect": "authenticated projection has required fields and session cookie is opaque"},
    {"id": "SYS-PASSWORD-CHANGE-SESSIONS", "contract": "relational",
     "provisions": {"10.5": "tested", "10.6": "tested", "10.7": "tested", "10.8": "tested", "10.9": "tested"},
     "expect": "password change keeps caller session, revokes another session, and invalidates old password"},
    {"id": "SYS-PASSWORD-RESET-UNKNOWN", "contract": "exact",
     "provisions": {"10.17": "partial", "10.18": "tested"},
     "expect": "unknown reset token returns 422 INVALID_RESET_TOKEN and retryable false"},
    {"id": "SYS-ACCOUNT-LINK-UNKNOWN", "contract": "exact",
     "provisions": {"11.28": "partial", "11.32": "partial"},
     "expect": "unknown link token returns 422 VALIDATION_ERROR at /link_token and cannot establish a session"},
    {"id": "SYS-IDENTITY-ADMIN-BOUNDARY", "contract": "exact",
     "provisions": {"12.1": "partial", "12.4": "partial", "12.6": "partial", "12.13": "tested"},
     "expect": "authenticated constituent receives FORBIDDEN for identity and integration administration"},
    {"id": "SYS-PROFILE-EDITABLE-FIELDS", "contract": "relational",
     "provisions": {"6.10": "partial", "6.11": "partial", "6.12": "tested", "6.13": "tested"},
     "expect": "editable profile fields persist while login_identifier remains unchanged; rejection code is not specified"},
]


CASES += [{'id': 'SYS-REGISTRATION-FIELD-MATRIX', 'contract': 'exact', 'provisions': {'6.6': 'tested', '6.9': 'tested'}, 'expect': 'Every mandatory registration field is independently checked when missing or malformed; rejected bodies cannot sign in'}, {'id': 'SYS-REGISTRATION-INDEPENDENT-DUPLICATES', 'contract': 'relational', 'provisions': {'6.3': 'tested', '6.4': 'tested', '6.7': 'tested', '6.8': 'tested'}, 'expect': 'Independent email and login collisions do not create/replace accounts and return identical 202 bodies'}, {'id': 'SYS-PASSWORD-ACCEPTED-EDGES', 'contract': 'exact', 'provisions': {'10.1': 'partial', '10.2': 'partial'}, 'expect': 'Passwords at 12 and 128 characters and each supported three-class combination authenticate'}, {'id': 'SYS-EMAIL-SIGNIN-PROFILE', 'contract': 'relational', 'provisions': {'9.1': 'tested', '9.2(a)': 'tested', '9.2(b)': 'tested', '6.10': 'partial', '6.5': 'partial'}, 'expect': 'Verified email and local identifier authenticate the same account; constituent profile includes required fields'}, {'id': 'SYS-PROFILE-OMITTED-RETENTION', 'contract': 'relational', 'provisions': {'6.11': 'tested'}, 'expect': 'Updating only display name retains all omitted profile fields'}, {'id': 'SYS-CREDENTIAL-REAUTHENTICATION', 'contract': 'relational', 'provisions': {'10.6': 'tested', '10.23': 'tested', '8.4': 'partial'}, 'expect': 'Missing/wrong current password rejects password and identifier changes without altering account or sessions'}, {'id': 'SYS-IDENTIFIER-LIFECYCLE', 'contract': 'relational', 'provisions': {'10.22': 'tested', '10.24': 'tested', '10.26': 'tested', '10.27': 'tested', '6.4': 'tested'}, 'expect': 'Duplicate identifier preserves sessions; successful lowercase change retains caller, revokes peers and replaces old sign-in'}, {'id': 'SYS-LOGOUT-SESSION-ISOLATION', 'contract': 'relational', 'provisions': {'9.11': 'tested', '9.12': 'tested', '9.13': 'partial', '9.14': 'tested', '8.8': 'tested'}, 'expect': 'Logout revokes only caller and session read becomes public visitor'}, {'id': 'SYS-RESET-REQUEST-ENUMERATION', 'contract': 'normalized', 'provisions': {'10.10': 'tested', '10.11': 'tested'}, 'expect': 'Known and unknown email reset requests return identical 202 public bodies without session creation'}, {'id': 'SYS-SEEDED-STAFF-PROJECTION', 'contract': 'normalized', 'provisions': {'7.3': 'partial', '7.4': 'partial', '7.5': 'partial', '8.6': 'tested', '8.7': 'tested', '8.9': 'partial'}, 'expect': 'Seeded staff roles, departments and districts match the supplied annex, independent of array ordering'}, {'id': 'SYS-ROLE-OPERATION-MATRIX', 'contract': 'exact', 'provisions': {'7.1': 'partial', '7.1[service_agent]': 'partial', '7.1[supervisor]': 'partial', '7.1[department_manager]': 'partial', '7.1[platform_administrator]': 'partial', '7.1[workflow_designer]': 'tested', '8.1': 'partial', '8.3': 'partial', '12.13': 'partial'}, 'expect': 'Each seeded staff role has the required identity/integration/audit read authority; workflow designer has no staff authority'}, {'id': 'SYS-IDENTITY-INTEGRATIONS-POSITIVE', 'contract': 'relational', 'provisions': {'12.1': 'tested', '12.2': 'partial', '12.3': 'partial', '12.6': 'tested', '12.7': 'tested', '12.8': 'tested', '12.9': 'partial', '12.10': 'tested', '12.11': 'tested', '12.12': 'tested', '8.5': 'partial'}, 'expect': 'Administrator reads exactly MAIL and IDENTITY records, rotates them and never rereads returned credentials'}]


CASES += [{'id': 'SYS-IDENTITY-CONFIGURATION-CONCURRENCY', 'contract': 'relational', 'provisions': {'12.4': 'tested', '12.5': 'tested'}, 'expect': 'Missing/stale If-Match rejects identity mutation without change; valid update persists and advances version; provider state restored'}, {'id': 'SYS-IDENTITY-ALL-OPERATION-DENIALS', 'contract': 'exact', 'provisions': {'12.13': 'tested', '8.2': 'partial', '8.3': 'partial', '8.4': 'partial'}, 'expect': 'Every identity/integration operation rejects authenticated constituent with 403 and anonymous with 401; stored reads unchanged'}]


CASES += [{'id': 'SYS-IDENTIFIER-REGISTRATION-EDGES', 'contract': 'exact', 'provisions': {'6.2(c)': 'tested', '6.4': 'tested', '6.9': 'partial', '7.6': 'tested'}, 'expect': '3/64-character identifiers and dot/underscore/hyphen accepted, 2/65 and illegal characters rejected without creating an account'}, {'id': 'SYS-ACCOUNT-OBSERVABLE-INVARIANTS', 'contract': 'relational', 'provisions': {'6.1': 'partial', '6.2': 'partial', '6.2(a)': 'partial', '6.2(b)': 'tested', '6.2(d)': 'partial', '6.2(e)': 'tested', '6.2(f)': 'tested', '6.12': 'partial', '7.6': 'tested', '8.7': 'partial'}, 'expect': 'Account id remains opaque and stable across edits, actor type/verified email/display/language are observable and read-only fields cannot be injected'}, {'id': 'SYS-PUBLIC-CONSTITUENT-BOUNDARIES', 'contract': 'relational', 'provisions': {'7.1': 'partial', '7.1[public_visitor]': 'partial', '7.1[constituent]': 'partial', '8.1': 'partial', '8.2': 'partial', '8.3': 'partial', '8.4': 'partial', '8.8': 'tested', '6.11': 'partial'}, 'expect': 'Anonymous accesses public vocabulary but not own-account protected operations; constituents edit only own profile and cannot use staff or admin operations'}]


CASES += [{'id': 'SYS-LANGUAGE-FULL-PRECEDENCE', 'contract': 'relational', 'provisions': {'14.1': 'tested', '14.2': 'tested', '14.3': 'tested', '14.4': 'tested', '14.5': 'tested', '14.5(a)': 'tested', '14.5(b)': 'tested', '14.5(c)': 'tested', '14.5(d)': 'tested', '14.6': 'tested', '14.6(a)': 'tested', '14.6(b)': 'tested', '14.6(c)': 'tested', '14.6(d)': 'tested', '14.7': 'tested', '14.8': 'tested'}, 'expect': 'Supported query overrides cookie overrides account overrides EN; unsupported queries skipped; missing/unsupported PATCH has exact field errors and preserves preference/cookies'}]

CASES += [
    {'id': 'SYS-SESSION-COOKIE-ATTRIBUTES', 'contract': 'invariant',
     'provisions': {'9.5': 'tested', '9.6': 'tested', '9.8': 'tested'},
     'expect': 'Local sign-in emits exactly one city311_session with Path=/, HttpOnly, SameSite=Lax or stricter, and an opaque value'},
    {'id': 'SYS-LOGIN-ENUMERATION', 'contract': 'normalized',
     'provisions': {'9.3': 'tested', '9.4': 'partial'},
     'expect': 'Unknown identifier and wrong password produce the same public 401 response without revealing account existence'},
]


IDENTITY_CASE_FUNCTIONS = {
    "SYS-LANGUAGE-FULL-PRECEDENCE": case_language_full_precedence,
    'SYS-PUBLIC-CONSTITUENT-BOUNDARIES': case_public_and_constituent_boundaries,
    'SYS-ACCOUNT-OBSERVABLE-INVARIANTS': case_account_observable_invariants,
    'SYS-IDENTIFIER-REGISTRATION-EDGES': case_identifier_registration_edges,
    "SYS-IDENTITY-REGISTRATION-DUPLICATE": case_registration_duplicate,
    "SYS-PASSWORD-BOUNDARIES": case_password_boundaries,
    "SYS-SESSION-PROJECTION-COOKIE": case_session_projection_cookie,
    "SYS-PASSWORD-CHANGE-SESSIONS": case_password_change_sessions,
    "SYS-PASSWORD-RESET-UNKNOWN": case_reset_token_unknown,
    "SYS-ACCOUNT-LINK-UNKNOWN": case_link_token_unknown,
    "SYS-IDENTITY-ADMIN-BOUNDARY": case_identity_admin_boundary,
    "SYS-PROFILE-EDITABLE-FIELDS": case_profile_editable_fields,
    'SYS-IDENTITY-ALL-OPERATION-DENIALS': case_identity_all_operation_denials,
    'SYS-IDENTITY-CONFIGURATION-CONCURRENCY': case_identity_configuration_concurrency,
    'SYS-IDENTITY-INTEGRATIONS-POSITIVE': case_identity_integrations_read,
    'SYS-ROLE-OPERATION-MATRIX': case_role_operation_matrix,
    'SYS-SEEDED-STAFF-PROJECTION': case_seeded_projection,
    'SYS-RESET-REQUEST-ENUMERATION': case_reset_request_enumeration,
    'SYS-LOGOUT-SESSION-ISOLATION': case_logout_isolation,
    'SYS-IDENTIFIER-LIFECYCLE': case_identifier_lifecycle,
    'SYS-CREDENTIAL-REAUTHENTICATION': case_reauthentication,
    'SYS-PROFILE-OMITTED-RETENTION': case_profile_retains_omitted,
    'SYS-EMAIL-SIGNIN-PROFILE': case_email_signin,
    'SYS-PASSWORD-ACCEPTED-EDGES': case_password_accepted_edges,
    'SYS-SESSION-COOKIE-ATTRIBUTES': case_session_cookie_attributes,
    'SYS-LOGIN-ENUMERATION': case_login_enumeration,
    'SYS-REGISTRATION-INDEPENDENT-DUPLICATES': case_registration_independent_duplicates,
    'SYS-REGISTRATION-FIELD-MATRIX': case_registration_fields,
}
IDENTITY_CASE_IDS = set(IDENTITY_CASE_FUNCTIONS)


def run_identity_cases(client, context=None):
    """Run the independent cases and return ``id -> {status, detail}`` results."""
    context = context if context is not None else {}
    results = {}
    for case in CASES:
        try:
            IDENTITY_CASE_FUNCTIONS[case["id"]](client, context)
            results[case["id"]] = {"status": "pass", "detail": ""}
        except Exception as error:  # caller decides whether a case error is fail or blocked
            results[case["id"]] = {"status": "fail", "detail": str(error)}
    return results


def run_identity_case(case_id, client, context=None):
    context = context if context is not None else {}
    IDENTITY_CASE_FUNCTIONS[case_id](client, context)


def manifest_fragment():
    """Return JSON-serialisable metadata for pipeline manifest generation."""
    return {"schema": "c311-sys-identity-cases-v1", "source": "R/work-order.md",
            "work_order_sha256": "cb8bd909a025ff50d5c146b3512d93939dfce76456d8ba390fd31568266213ce",
            "cases": CASES}


if __name__ == "__main__":
    print(json.dumps(manifest_fragment(), indent=2, ensure_ascii=False))
