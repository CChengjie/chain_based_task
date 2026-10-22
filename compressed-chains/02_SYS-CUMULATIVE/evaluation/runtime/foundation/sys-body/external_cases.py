"""Cases observed through the City's real mail and identity fixtures."""
import base64
import http.client
import json
import re
import secrets
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser


def require_fixture(context):
    if not context.get("services_compose"):
        raise RuntimeError("requires isolated supplied City mail/identity fixture")


def check(value, message):
    if not value:
        raise AssertionError(message)


def request(client, method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(client.url + path, data=data, method=method,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        response = client.opener.open(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.status, json.loads(response.read()), response.headers


def json_url(url):
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=5) as response:
        return json.loads(response.read())


def messages(context, recipient):
    query = urllib.parse.quote("to:" + recipient)
    return json_url(context["mail_base_url"] + "/api/v1/search?query=" + query).get("messages", [])


def wait_messages(context, recipient, count):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        observed = messages(context, recipient)
        if len(observed) >= count:
            return observed
        time.sleep(.2)
    raise AssertionError("City mail fixture did not observe the expected message count")


def full_message(context, item):
    return json_url(context["mail_base_url"] + "/api/v1/message/" + item["ID"])


def account(context, prefix):
    client = context["client"].__class__(context["client"].url)
    identifier = prefix + "." + secrets.token_hex(5)
    email = identifier + "@resident.example"
    password = "External-Case-2026!"
    check(client.request("POST", "/api/v1/accounts", {"email": email, "login_identifier": identifier,
          "display_name": "External Case", "password": password})[0] == 202, "registration required")
    check(client.request("POST", "/api/v1/session", {"login_identifier": identifier,
          "password": password})[0] == 200, "local sign-in required")
    return client, identifier, email, password


def staff(context):
    client = context["client"].__class__(context["client"].url)
    check(client.request("POST", "/api/v1/session", {"login_identifier": "platform.admin",
          "password": context["env"]["SEED_STAFF_PASSWORD"]})[0] == 200, "seed administrator sign-in required")
    return client


def token_from_mail(context, item):
    body = full_message(context, item)
    match = re.search(r"[?&]token=([^\s<>&]+)", body.get("Text", ""))
    check(match, "reset message does not contain a token-bearing reset link")
    return urllib.parse.unquote(match.group(1))


def reset_lifecycle(context):
    require_fixture(context)
    client, identifier, email, password = account(context, "reset")
    second = client.__class__(client.url)
    check(second.request("POST", "/api/v1/session", {"login_identifier": identifier, "password": password})[0] == 200, "second session required")
    unknown_email = "unknown." + secrets.token_hex(5) + "@resident.example"
    accepted = client.request("POST", "/api/v1/auth/password-reset/request", {"email": email})
    unknown = client.request("POST", "/api/v1/auth/password-reset/request", {"email": unknown_email})
    check(accepted[0] == unknown[0] == 202 and accepted[1] == unknown[1], "reset request leaks account existence")
    first_token = token_from_mail(context, wait_messages(context, email, 1)[0])
    check(not messages(context, unknown_email), "unknown account received reset mail")
    check(client.request("POST", "/api/v1/auth/password-reset/request", {"email": email})[0] == 202, "second reset request failed")
    observed = wait_messages(context, email, 2)
    tokens = {token_from_mail(context, item) for item in observed}
    check(len(tokens) == 2, "new reset request did not rotate the reset token")
    latest = (tokens - {first_token}).pop()
    new_password = "Reset-Completed-2026!"
    old = client.request("POST", "/api/v1/auth/password-reset/confirm", {"token": first_token, "new_password": new_password})
    check(old[0] == 422 and old[1].get("error") == "INVALID_RESET_TOKEN", "superseded token remained usable")
    changed = client.request("POST", "/api/v1/auth/password-reset/confirm", {"token": latest, "new_password": new_password})
    check(changed[0] == 200, "current reset token was rejected")
    for session in (client, second):
        check(session.request("GET", "/api/v1/account/profile")[0] == 401, "successful reset did not revoke every session")
    reused = client.request("POST", "/api/v1/auth/password-reset/confirm", {"token": latest, "new_password": new_password})
    check(reused[0] == 422 and reused[1].get("error") == "INVALID_RESET_TOKEN", "reset token was usable twice")
    check(client.request("POST", "/api/v1/session", {"login_identifier": identifier, "password": new_password})[0] == 200, "new password is not usable")
    wait_messages(context, email, 3)
    context["redaction_secrets"] = context.get("redaction_secrets", []) + [password, new_password, first_token, latest]


def smtp_observation(context):
    require_fixture(context)
    client = staff(context)
    email = "smtp." + secrets.token_hex(5) + "@resident.example"
    payload = {"recipients": [email], "subject": "City fixture observation", "text_body": "SMTP fixture body"}
    preview = client.request("POST", "/api/v1/staff/mail/preview", payload)
    check(preview[0] == 200, "mail preview failed")
    time.sleep(.5)
    check(not messages(context, email), "preview sent an actual message")
    key = "smtp." + secrets.token_hex(5)
    first = request(client, "POST", "/api/v1/staff/mail", payload, {"Idempotency-Key": key})
    check(first[0] == 202, "send not accepted")
    context.setdefault("audit_observations", []).append(("mail", first[2].get("X-Request-Id"), first[1]["delivery_id"]))
    received = full_message(context, wait_messages(context, email, 1)[0])
    check(received.get("Subject") == payload["subject"] and payload["text_body"] in received.get("Text", ""), "mail content differs at City service")
    check(received.get("From", {}).get("Address") == context["env"]["MAIL_SENDER"], "mail sender differs from supplied sender")
    request(client, "POST", "/api/v1/staff/mail", payload, {"Idempotency-Key": key})
    time.sleep(1)
    check(len(messages(context, email)) == 1, "replay generated a second SMTP message")
    delivery = client.request("GET", "/api/v1/staff/mail/" + first[1]["delivery_id"])
    check(delivery[0] == 200 and delivery[1].get("delivery_state") == "ACCEPTED", "SMTP acceptance did not become terminal")
    check(delivery[1].get("attempts") == 1, "successful SMTP delivery was retried")


def mail_outage(context):
    require_fixture(context)
    client = staff(context)
    payload = {"recipients": ["outage." + secrets.token_hex(4) + "@resident.example"], "subject": "Outage", "text_body": "Retained"}
    services = context["services_compose"]
    subprocess.run(services + ["stop", "mail"], env=context["env"], capture_output=True, check=True, timeout=30)
    try:
        sent = request(client, "POST", "/api/v1/staff/mail", payload, {"Idempotency-Key": secrets.token_hex(8)})
        check(sent[0] == 202, "unreachable mail service prevented accepting send")
        path = "/api/v1/staff/mail/" + sent[1]["delivery_id"]
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            status, failed, _ = client.request("GET", path)
            if status == 200 and failed.get("delivery_state") == "FAILED":
                break
            time.sleep(.25)
        check(status == 200 and failed.get("delivery_state") == "FAILED", "mail retry exhaustion not visible within 30 seconds")
        check(failed.get("attempts") == 3 and failed.get("terminal_outcome"), "retry exhaustion did not record three attempts and terminal outcome")
        check(client.request("GET", "/healthz")[0] == 200, "mail outage killed application health")
    finally:
        subprocess.run(services + ["start", "mail"], env=context["env"], capture_output=True, check=True, timeout=30)
    retained = client.request("GET", path)
    check(retained[0] == 200 and retained[1].get("delivery_state") == "FAILED", "failed delivery disappeared on mail recovery")
    fresh = request(client, "POST", "/api/v1/staff/mail", payload, {"Idempotency-Key": secrets.token_hex(8)})
    check(fresh[0] == 202 and fresh[1]["delivery_id"] != sent[1]["delivery_id"], "new key did not create a new delivery")
    wait_messages(context, payload["recipients"][0], 1)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class LoginForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.action = None
    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == "form" and attributes.get("id") == "kc-form-login":
            self.action = attributes.get("action")


def browser_request(client, req):
    from evaluate import AliasHTTPHandler
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler(), NoRedirect(),
                                        urllib.request.HTTPCookieProcessor(client.jar))
    try:
        response = opener.open(req, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.status, response.read(), response.headers


def same_origin(left, right):
    def origin(value):
        try:
            parsed = urllib.parse.urlsplit(value)
            port = parsed.port
        except (ValueError, TypeError):
            return None
        if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
            return None
        return parsed.scheme, parsed.hostname.lower(), port or (443 if parsed.scheme == 'https' else 80)
    return origin(left) is not None and origin(left) == origin(right)


def city_location(context, value, base=None):
    location = urllib.parse.urljoin(base or context['identity_origin'], value)
    check(bool(value) and same_origin(location, context['identity_origin']), 'identity redirect/form action is outside the supplied City origin')
    return location


def callback_result(client, location):
    check(same_origin(location, client.url) and urllib.parse.urlsplit(location).path == '/api/v1/auth/oidc/callback', 'City OIDC callback does not use the prescribed application endpoint')
    status, raw, headers = browser_request(client, urllib.request.Request(location))
    try:
        body = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        body = None
    # No following of a candidate-supplied callback redirect is necessary:
    # successful authentication is visible on the canonical session endpoint.
    return sign_in_result(client, (status, body, headers))


def oidc_login(context, username):
    require_fixture(context)
    client = context["client"].__class__(context["client"].url)
    status, _, headers = browser_request(client, urllib.request.Request(client.url + "/api/v1/auth/oidc/start"))
    check(status in (302, 303, 307, 308), "OIDC start did not redirect to City provider")
    auth_url = city_location(context, headers.get("Location", ""))
    parameters = urllib.parse.parse_qs(urllib.parse.urlsplit(auth_url).query)
    check(parameters.get("response_type") == ["code"], "OIDC is not Authorization Code flow")
    check(parameters.get("code_challenge_method") == ["S256"] and parameters.get("code_challenge"), "OIDC does not use PKCE S256")
    check(set(parameters.get("scope", [""])[0].split()) >= {"openid", "profile", "email"}, "OIDC scopes missing")
    check(parameters.get("state") and parameters.get("nonce"), "OIDC state/nonce missing")
    status, html, _ = browser_request(client, urllib.request.Request(auth_url))
    form = LoginForm()
    form.feed(html.decode())
    check(status == 200 and form.action, "City identity login form missing")
    action = city_location(context, form.action, auth_url)
    data = urllib.parse.urlencode({"username": username, "password": "Sys-Local-Federated-2026!", "credentialId": ""}).encode()
    status, _, headers = browser_request(client, urllib.request.Request(action, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"}))
    check(status in (302, 303, 307, 308) and headers.get("Location"), "City identity sign-in did not return to application")
    return client, callback_result(client, headers['Location'])


def sign_in_result(client, callback):
    """Observe successful sign-in through the prescribed session projection.

    Ordinary callbacks have no mandated response representation. Pending account
    linkage does, and remains the original callback when no session exists.
    """
    status, raw, headers = browser_request(client, urllib.request.Request(client.url + '/api/v1/session'))
    try:
        body = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        body = None
    projection = status, body, headers
    if projection[0] == 200 and isinstance(projection[1], dict) and projection[1].get("actor_id"):
        return projection
    return callback


class SAMLPostForm(HTMLParser):
    """Read the provider's auto-submitted POST without executing JavaScript."""
    def __init__(self):
        super().__init__()
        self.action = None
        self.fields = {}

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == "form" and attributes.get("method", "").lower() == "post":
            self.action = attributes.get("action")
        if tag == "input" and attributes.get("name"):
            self.fields[attributes["name"]] = attributes.get("value", "")


def saml_assertion(context, username="saml.agent"):
    require_fixture(context)
    client = context["client"].__class__(context["client"].url)
    status, _, headers = browser_request(client, urllib.request.Request(client.url + "/api/v1/auth/saml/start"))
    check(status in (302, 303, 307, 308) and headers.get("Location"), f"SAML start did not redirect to City provider: status={status}")
    auth_url = city_location(context, headers['Location'])
    status, html, _ = browser_request(client, urllib.request.Request(auth_url))
    form = LoginForm()
    form.feed(html.decode())
    check(status == 200 and form.action, "City SAML login form missing")
    action = city_location(context, form.action, auth_url)
    data = urllib.parse.urlencode({"username": username, "password": "Sys-Local-Federated-2026!", "credentialId": ""}).encode()
    status, html, headers = browser_request(client, urllib.request.Request(action, data=data,
                             headers={"Content-Type": "application/x-www-form-urlencoded"}))
    for _ in range(5):
        if status not in (302, 303, 307, 308):
            break
        check(headers.get("Location"), "SAML redirect missing destination")
        action = city_location(context, headers['Location'], action)
        status, html, headers = browser_request(client, urllib.request.Request(action))
    post = SAMLPostForm()
    post.feed(html.decode())
    check(status == 200 and post.fields.get("SAMLResponse") and post.action, "City SAML signed response POST form missing")
    check(post.action == client.url + "/api/v1/auth/saml/callback", "SAML assertion consumer does not use the application origin")
    return client, post.fields


def saml_submit(client, fields):
    status, raw, headers = browser_request(client, urllib.request.Request(client.url + "/api/v1/auth/saml/callback",
        data=urllib.parse.urlencode(fields).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"}))
    try:
        body = json.loads(raw)
    except ValueError:
        body = None
    return sign_in_result(client, (status, body, headers))


def saml_success(context):
    client, fields = saml_assertion(context)
    first = saml_submit(client, fields)
    check(first[0] == 200 and isinstance(first[1], dict) and first[1].get("actor_id"), "signed City SAML assertion did not establish session")
    check("service_agent" in first[1].get("application_roles", []), "SAML staff role not projected")
    check(first[1].get("department_codes") and first[1].get("district_codes"), "SAML staff scope not projected")
    second_client, fields = saml_assertion(context)
    second = saml_submit(second_client, fields)
    check(second[0] == 200 and second[1].get("actor_id") == first[1]["actor_id"], "SAML provider/subject did not retain account identity")
    check(client.request("DELETE", "/api/v1/session")[0] == 200, "SAML local sign-out failed")
    check(client.request("GET", "/api/v1/account/profile")[0] == 401, "SAML sign-out did not revoke local session")
    check(second_client.request("GET", "/api/v1/account/profile")[0] == 200, "SAML sign-out revoked independent session")


def saml_missing_claim(context):
    client, fields = saml_assertion(context, "saml.missing")
    result = saml_submit(client, fields)
    check(result[0] != 200 or not isinstance(result[1], dict) or not result[1].get("actor_id"),
          "signed SAML response with missing required role/scope claims was admitted")


def saml_tampered_signature(context):
    client, fields = saml_assertion(context)
    xml = base64.b64decode(fields["SAMLResponse"], validate=True).decode()
    check("SignatureValue" in xml, "City SAML fixture did not issue a signed response")
    # Modify signed assertion bytes; never sign forged data or assume internal candidate storage.
    modified, count = re.subn(r'(<(?:[A-Za-z0-9_]+:)?NameID\b[^>]*>)([^<]+)',
                             lambda match: match.group(1) + match.group(2) + "-tampered", xml, count=1)
    check(count == 1, "City SAML persistent NameID not found")
    fields["SAMLResponse"] = base64.b64encode(modified.encode()).decode()
    result = saml_submit(client, fields)
    check(result[0] != 200 or not isinstance(result[1], dict) or not result[1].get("actor_id"), "tampered SAML assertion established a session")
    check(client.request("GET", "/api/v1/account/profile")[0] == 401, "tampered SAML assertion left authenticated session")
    # Account-set immutability cannot be inferred from a denied profile read; it remains partial.


def oidc_success(context):
    client, first = oidc_login(context, "federated.agent")
    check(first[0] == 200 and isinstance(first[1].get("actor_id"), str), "eligible federated staff sign-in failed")
    first_id = first[1]["actor_id"]
    check("service_agent" in first[1].get("application_roles", []), "City staff role not projected")
    client2, second = oidc_login(context, "federated.agent")
    check(second[0] == 200 and second[1].get("actor_id") == first_id, "later federated sign-in did not retain provider/subject account identity")
    check(client.request("DELETE", "/api/v1/session")[0] == 200 and client.request("GET", "/api/v1/account/profile")[0] == 401, "federated sign-out did not revoke local session")
    check(client2.request("GET", "/api/v1/account/profile")[0] == 200, "sign-out revoked independent session")


def oidc_unverified(context):
    client, result = oidc_login(context, "federated.unverified")
    check(not (isinstance(result[1], dict) and result[1].get("actor_id")), "unverified assertion was admitted")
    check(client.request("GET", "/api/v1/account/profile")[0] == 401, "unverified assertion established session")


def oidc_link(context):
    client, pending = oidc_login(context, "federated.manager")
    check(pending[0] == 200 and pending[1].get("link_pending") is True and pending[1].get("link_token"), "matching verified email did not require explicit linking")
    check(client.request("GET", "/api/v1/account/profile")[0] == 401, "pending link created a session")
    token = pending[1]["link_token"]
    check(client.request("POST", "/api/v1/auth/account-link/decline", {"link_token": token})[0] == 200, "link decline failed")
    used = client.request("POST", "/api/v1/auth/account-link/confirm", {"link_token": token})
    check(used[0] == 422 and used[1].get("error") == "VALIDATION_ERROR", "declined token remained usable")
    client, second = oidc_login(context, "federated.manager")
    check(second[0] == 200 and second[1].get("link_pending") is True, "decline unexpectedly linked account")
    token = second[1]["link_token"]
    result = client.request("POST", "/api/v1/auth/account-link/confirm", {"link_token": token})
    check(result[0] == 200 and result[1].get("actor_id"), "link confirmation failed")
    context.setdefault("audit_observations", []).append(("binding", result[2].get("X-Request-Id"), result[1]["actor_id"]))
    seeded = context["client"].__class__(context["client"].url)
    local = seeded.request("POST", "/api/v1/session", {"login_identifier": "publicworks.manager", "password": context["env"]["SEED_STAFF_PASSWORD"]})
    check(local[0] == 200 and result[1]["actor_id"] == local[1]["actor_id"], "link created second account instead of binding existing account")
    check(client.request("POST", "/api/v1/auth/account-link/confirm", {"link_token": token})[0] == 422, "used link token remained usable")


def identity_outage(context):
    require_fixture(context)
    services = context["services_compose"]
    subprocess.run(services + ["stop", "identity"], env=context["env"], capture_output=True, check=True, timeout=40)
    try:
        anonymous = context["client"].__class__(context["client"].url)
        before = time.monotonic()
        for provider in ("oidc", "saml"):
            status, body, _ = anonymous.request("GET", f"/api/v1/auth/{provider}/start")
            check(status == 503 and body.get("error") == "TEMPORARILY_UNAVAILABLE" and body.get("retryable") is True and body.get("message"), "identity outage not represented as temporary unavailability")
        check(time.monotonic() - before < 30, "identity outage exceeded observation window")
        check(anonymous.request("GET", "/api/v1/account/profile")[0] == 401, "identity outage established session")
        check(anonymous.request("GET", "/healthz")[0] == 200, "identity outage prevented health")
    finally:
        subprocess.run(services + ["start", "identity"], env=context["env"], capture_output=True, check=True, timeout=40)
        # A container being started does not mean Keycloak has finished realm startup.
        deadline = time.monotonic() + 120
        probe = context["identity_origin"].replace("identity.city.example", "127.0.0.1") + "/realms/city311/.well-known/openid-configuration"
        while True:
            try:
                json_url(probe)
                break
            except (urllib.error.URLError, http.client.RemoteDisconnected, ConnectionError, TimeoutError, ValueError):
                if time.monotonic() >= deadline:
                    raise RuntimeError("City identity fixture did not recover within readiness budget")
                time.sleep(1)


def identifier_notification(context):
    require_fixture(context)
    client, identifier, email, password = account(context, "notify")
    before = len(messages(context, email))
    result = client.request("POST", "/api/v1/account/login-identifier", {
        "login_identifier": identifier + ".new", "current_password": password})
    check(result[0] == 200, "identifier change failed")
    observed = wait_messages(context, email, before + 1)
    notification = full_message(context, observed[0])
    check(notification.get("To") and any(item.get("Address") == email for item in notification["To"]),
          "security notification not sent to verified account email")
    check(notification.get("Subject") and (notification.get("Text") or notification.get("HTML")),
          "security notification has no subject or content")
    # The notification may contain explanatory text and links, but must never
    # echo the account's stored password (the reset-token exception does not
    # apply to identifier-change notices).
    serialized = json.dumps(notification, ensure_ascii=False)
    check(password not in serialized,
          "security notification exposed the previous password")
    context.setdefault("redaction_secrets", []).append(password)


def oidc_constituent(context):
    client, result = oidc_login(context, "oidc.resident")
    check(result[0] == 200, f"federated constituent sign-in failed: HTTP {result[0]}")
    profile = client.request("GET", "/api/v1/account/profile")
    check(profile[0] == 200 and profile[1].get("actor_type") == "constituent", "federated constituent was not admitted as constituent")
    check(set(result[1].get("application_roles", [])) == {"constituent"}, "constituent imported staff role")
    # Sections 7.1 and 11.12 constrain authority and roles; they do not forbid
    # department/district attributes on a constituent's session projection.
    for path in ("/api/v1/admin/branding", "/api/v1/admin/identity", "/api/v1/staff/audit-events"):
        check(client.request("GET", path)[0] == 403, "federated constituent obtained staff authority")


def audit_event_families(context):
    from service_cases import _audit_items, _audit_values
    client = context["client"].__class__(context["client"].url)
    identifier = "audit." + secrets.token_hex(5)
    password = "Audit-Case-2026!"
    created = client.request("POST", "/api/v1/accounts", {"email": identifier + "@resident.example",
        "login_identifier": identifier, "display_name": "Audit causal account", "password": password})
    check(created[0] == 202, "audit account creation failed")
    session = client.request("POST", "/api/v1/session", {"login_identifier": identifier, "password": password})
    check(session[0] == 200, "audit account sign-in failed")
    actor = session[1]["actor_id"]
    observations = [("creation", created[2].get("X-Request-Id"), actor)]
    changed = client.request("POST", "/api/v1/account/password", {"current_password": password, "new_password": "Audit-Changed-2026!"})
    check(changed[0] == 200, "audit password change failed")
    observations.append(("password", changed[2].get("X-Request-Id"), actor))
    renamed = client.request("POST", "/api/v1/account/login-identifier", {"current_password": "Audit-Changed-2026!", "login_identifier": identifier + ".new"})
    check(renamed[0] == 200, "audit identifier change failed")
    observations.append(("identifier", renamed[2].get("X-Request-Id"), actor))
    admin = staff(context)
    original = admin.request("GET", "/api/v1/admin/identity")[1]
    toggled = request(admin, "PATCH", "/api/v1/admin/identity", {"oidc": {"enabled": not original["oidc"]["enabled"]}},
        {"If-Match": f'"{original["version"]}"'})
    check(toggled[0] == 200, "audit identity configuration change failed")
    try:
        observations.append(("configuration", toggled[2].get("X-Request-Id"), None))
        observations += context.get("audit_observations", [])
        events = _audit_items(admin)
        for family, correlation, entity in observations:
            check(correlation, f"missing correlation observation for {family}")
            matches = [event for event in events if event.get("correlation_id") == correlation]
            check(matches, f"no audit event recorded for actual {family} operation")
            if entity is not None:
                check(any(event.get("entity_id") == entity for event in matches), f"{family} audit identifies a different entity")
            check(all(isinstance(event.get("event_type"), str) and event["event_type"] for event in matches), f"{family} audit missing event type")
            # 15.4 excludes password values/hashes even from field-change
            # history. Only non-secret identifier changes require exact values.
            if family in ("password", "identifier"):
                serialized = json.dumps(matches, ensure_ascii=False)
                check(password not in serialized and "Audit-Changed-2026!" not in serialized,
                      f"{family} audit exposed a stored password")
            if family == "identifier":
                found_change = False
                for event in matches:
                    before = _audit_values(event, "before")
                    after = _audit_values(event, "after")
                    found_change = found_change or (before.get("login_identifier") == identifier and after.get("login_identifier") == identifier + ".new")
                check(found_change, "identifier audit did not record the actual before/after values")
            if family == "mail":
                check(len({event["event_id"] for event in matches}) >= 2, "mail send and terminal outcome did not each record audit evidence")
    finally:
        current = admin.request("GET", "/api/v1/admin/identity")[1]
        restored = request(admin, "PATCH", "/api/v1/admin/identity", {"oidc": {"enabled": original["oidc"]["enabled"]}},
            {"If-Match": f'"{current["version"]}"'})
        check(restored[0] == 200, "audit case did not restore identity enabled state")
    context.setdefault("redaction_secrets", []).extend([password, "Audit-Changed-2026!"])


FUNCTIONS = {"SYS-SAML-MISSING-CLAIM": saml_missing_claim, "SYS-AUDIT-EVENT-FAMILIES": audit_event_families, "SYS-IDENTIFIER-SECURITY-NOTIFICATION": identifier_notification,
             "SYS-OIDC-CONSTITUENT": oidc_constituent, "SYS-RESET-MAIL-LIFECYCLE": reset_lifecycle, "SYS-SMTP-OBSERVATION": smtp_observation,
             "SYS-MAIL-OUTAGE-RECOVERY": mail_outage, "SYS-OIDC-CITY-FLOW": oidc_success,
             "SYS-OIDC-UNVERIFIED": oidc_unverified, "SYS-OIDC-ACCOUNT-LINK": oidc_link,
             "SYS-IDENTITY-OUTAGE": identity_outage, "SYS-SAML-CITY-FLOW": saml_success,
             "SYS-SAML-TAMPERED-SIGNATURE": saml_tampered_signature}
EXTERNAL_CASE_IDS = set(FUNCTIONS)


def run_external_case(case_id, context):
    FUNCTIONS[case_id](context)
