"""Prepare real session CSRF for inherited SYS test helpers, without scoring controls."""
import json
import urllib.error
import urllib.request
import urllib.parse

LOCAL_IDENTITY = frozenset({"/api/v1/accounts", "/api/v1/session", "/api/v1/auth/login", "/api/v1/auth/register", "/api/v1/auth/registration", "/api/v1/auth/password-reset/request", "/api/v1/auth/password/reset/request", "/api/v1/auth/password-reset/confirm", "/api/v1/auth/password/reset/confirm", "/api/v1/auth/account-link/confirm", "/api/v1/auth/account-link/decline", "/api/v1/auth/link/confirm", "/api/v1/auth/link/decline"})

class SessionFixtureOpener:
    def __init__(self, client, origin, observations):
        self.client, self.delegate, self.observations = client, client.opener, observations
        parsed = urllib.parse.urlsplit(origin)
        self.origin = parsed.scheme + "://" + parsed.netloc

    def open(self, request, *args, **kwargs):
        if isinstance(request, urllib.request.Request):
            target = urllib.parse.urlsplit(request.full_url)
            candidate = urllib.parse.urlsplit(self.client.url)
            if (target.scheme, target.netloc) == (candidate.scheme, candidate.netloc) and request.get_method() in {"POST", "PUT", "PATCH", "DELETE"}:
                names = {k.lower() for k, _ in request.header_items()}
                if request.get_method() == "POST" and target.path in LOCAL_IDENTITY and "origin" not in names:
                    request.add_header("Origin", self.origin)
                has_session = any(c.name in {"city311_session", "c311_session"} and not c.is_expired() for c in self.client.jar)
                if has_session and "x-csrf-token" not in names and "authorization" not in names:
                    probe = urllib.request.Request(self.client.url + "/api/v1/session", method="GET")
                    try:
                        response = self.delegate.open(probe, timeout=10)
                    except urllib.error.HTTPError as error:
                        response = error
                    with response:
                        payload = json.loads(response.read())
                        status = response.status
                    token = payload.get("csrf_token") if isinstance(payload, dict) and payload.get("actor_id") else None
                    self.observations.append({"kind": "fixture_control", "method": "GET", "path": "/api/v1/session", "status": status, "session_csrf_observed": bool(token), "coverage_credit": False})
                    if status != 200:
                        raise RuntimeError("BLOCKED_BY_FIXTURE: genuine session CSRF projection unavailable")
                    if token:
                        request.add_header("X-CSRF-Token", token)
        return self.delegate.open(request, *args, **kwargs)

    def __getattr__(self, name):
        return getattr(self.delegate, name)
