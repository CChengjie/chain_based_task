#!/usr/bin/env python3
"""Bind only real isolated product observations; never synthesize product receipts."""
import argparse
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

from late_cmp_bindings import provision_cmp, CMPBindingBlocked

class FixtureBlocked(Exception): pass

def runtime_credentials(context):
    """Read evaluator-owned resolved launch inputs, never invent seed credentials."""
    work = Path(context.get("work_dir", "")).resolve()
    source = work / "coverage90-compose.json"
    service_name = context.get("app_service")
    if not context.get("work_dir") or not service_name or not source.is_file():
        raise FixtureBlocked("BLOCKED_BY_FIXTURE: evaluator resolved launch credential source unavailable")
    compose = json.loads(source.read_text())
    service = compose.get("services", {}).get(service_name)
    if not isinstance(service, dict):
        raise FixtureBlocked("BLOCKED_BY_FIXTURE: launch app service unavailable")
    configured = service.get("environment", {})
    if isinstance(configured, list):
        configured = dict(item.split("=", 1) for item in configured if isinstance(item, str) and "=" in item)
    if not isinstance(configured, dict):
        raise FixtureBlocked("BLOCKED_BY_FIXTURE: launch environment unavailable")
    keys = {"SEED_STAFF_PASSWORD", "APP_BASE_URL", "SESSION_SECRET", "DATABASE_PASSWORD", "POSTGRES_PASSWORD", "OIDC_CLIENT_SECRET", "WORKFLOW_CLIENT_SECRET", "GATEWAY_SINK_SECRET"}
    values = {key: value for key, value in configured.items() if key in keys and isinstance(value, str)}
    if not values.get("SEED_STAFF_PASSWORD"):
        raise FixtureBlocked("BLOCKED_BY_FIXTURE: resolved SEED_STAFF_PASSWORD unavailable")
    # No raw values are included in provenance.
    return values

def provision(base, env, output, context=None):
    target = urllib.parse.urlsplit(base)
    if target.scheme not in {"http", "https"} or target.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise FixtureBlocked("isolated loopback product origin required")
    password = env.get("SEED_STAFF_PASSWORD")
    if not password:
        raise FixtureBlocked("runtime seed staff credential required")
    app = urllib.parse.urlsplit(env.get("APP_BASE_URL", base))
    origin = app.scheme + "://" + app.netloc
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(jar))
    observations = []
    def call(method, path, body=None):
        raw = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(base.rstrip("/") + path, data=raw, method=method, headers={"Content-Type": "application/json", "Origin": origin})
        try:
            response = opener.open(req, timeout=10)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            data = response.read(4 * 1024 * 1024)
            status = response.status
        observations.append({"kind": "fixture_control", "method": method, "path": path, "status": status, "body_sha256": hashlib.sha256(data).hexdigest(), "coverage_credit": False})
        try: payload = json.loads(data)
        except (ValueError, UnicodeDecodeError): payload = None
        return status, payload
    status, login = call("POST", "/api/v1/session", {"login_identifier": "platform.admin", "password": password})
    if status != 200 or not isinstance(login, dict) or not login.get("actor_id"):
        raise FixtureBlocked("BLOCKED_BY_PRODUCT_PRECONDITION: product seed admin login failed HTTP " + str(status))
    session = next((cookie.value for cookie in jar if cookie.name in {"city311_session", "c311_session"} and not cookie.is_expired()), None)
    if not session:
        raise FixtureBlocked("BLOCKED_BY_PRODUCT_PRECONDITION: product login did not issue an opaque session cookie")
    status, audit = call("GET", "/api/v1/staff/audit-events")
    if status != 200 or not isinstance(audit, dict) or not isinstance(audit.get("items"), list) or not audit["items"]:
        raise FixtureBlocked("BLOCKED_BY_PRODUCT_PRECONDITION: nonempty product audit unavailable HTTP " + str(status))
    secrets = [env.get(key) for key in ("SEED_STAFF_PASSWORD", "SESSION_SECRET", "DATABASE_PASSWORD", "POSTGRES_PASSWORD", "OIDC_CLIENT_SECRET", "WORKFLOW_CLIENT_SECRET", "GATEWAY_SINK_SECRET")]
    canaries = list(dict.fromkeys([session] + [value for value in secrets if isinstance(value, str) and len(value) >= 8]))
    bindings = {"schema": "late-public-operation-fixtures-v1", "roles": {"admin": {"X-Session": session}}, "operations": {"audit": {"method": "GET", "path": "/api/v1/staff/audit-events"}}, "fixtures": {"audit_secrecy": {"canaries": canaries}}}
    if context and context.get('scenario','').startswith('late-rpt-'):
        scenario=context['scenario']
        if scenario.startswith('late-rpt-audit-'):
            from late_rpt_audit_bindings import provision_rpt_audit, RPTAuditBindingBlocked
            try:extra=provision_rpt_audit(base,origin,password,session,login.get('csrf_token',''),observations,bindings,scenario=scenario)
            except RPTAuditBindingBlocked as error:raise FixtureBlocked(str(error))
        elif scenario.startswith('late-rpt-integration-'):
            from late_rpt_integration_bindings import provision_integration, RPTIntegrationBlocked
            try:extra=provision_integration(base,origin,password,session,login.get('csrf_token',''),observations,scenario,context)
            except (RPTIntegrationBlocked,RuntimeError,AssertionError,OSError,KeyError) as error:raise FixtureBlocked(str(error))
        elif scenario in ('late-rpt-account-delete','late-rpt-server-authority','late-rpt-report-states'):
            from late_rpt_extra_bindings import provision_extra, RPTExtraBlocked
            try:extra=provision_extra(base,origin,password,session,login.get('csrf_token',''),observations,scenario,context)
            except RPTExtraBlocked as error:raise FixtureBlocked(str(error))
        else:
            from late_rpt_bindings import provision_rpt, RPTBindingBlocked
            try:extra=provision_rpt(base,origin,password,session,login.get('csrf_token',''),observations,scenario)
            except RPTBindingBlocked as error:raise FixtureBlocked(str(error))
        for name in ('roles','operations','fixtures'):bindings[name].update(extra.get(name,{}))
        bindings['fixtures']['audit_secrecy']['canaries'].extend(extra.get('session_canaries',[]))
        output.parent.mkdir(parents=True,exist_ok=True)
        descriptor=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600);os.fchmod(descriptor,0o600)
        with os.fdopen(descriptor,'w') as handle:json.dump(bindings,handle)
        provenance={'schema':'late-rpt-fixture-provenance-v1','scenario':scenario,'bound_fixtures':sorted(bindings['fixtures']),'observations':observations,'coverage_credit':False}
        output.with_suffix('.provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
        return provenance
    bound = ["audit_secrecy"]
    cmp_failure = None
    try:
        cmp = provision_cmp(base, origin, password, session, login.get("csrf_token", ""), observations)
        bindings["roles"].update(cmp["roles"])
        bindings["operations"].update(cmp["operations"])
        bindings["fixtures"].update(cmp["fixtures"])
        bound.append("browser_refresh")
        bindings["fixtures"]["audit_secrecy"]["canaries"].extend(cmp["session_canaries"])
        bound.extend(["scope", "attachment", "scope_export"])
    except (CMPBindingBlocked, urllib.error.URLError, TimeoutError, ValueError) as error:
        cmp_failure = str(error)
    identity_failure = None
    identity_phase = "owned_context"
    try:
        if not context: raise FixtureBlocked('owned runtime context unavailable')
        import importlib.util,sys
        location=Path(__file__).parent/'late/fed_rpt/identity_driver.py'
        specification=importlib.util.spec_from_file_location('late_real_identity',location)
        identity=importlib.util.module_from_spec(specification);specification.loader.exec_module(identity)
        city_path=Path(context['work_dir'])/'city-services-context.json'
        city=identity.owned_context(city_path)
        identity_phase = 'provider_claim_expectations'
        expected=identity.expected_claims(city,'federated.agent')
        specification=importlib.util.spec_from_file_location('late_city_binding',Path(__file__).parent/'bind_city_services.py')
        city_binding=importlib.util.module_from_spec(specification);specification.loader.exec_module(city_binding)
        identity_phase = 'integration_export_token'
        token_file=city_binding.refresh_tokens(city_path,'valid')
        identity_phase = 'public_operation_bindings'
        bindings['operations']['fed_login']={'driver':'owned-keycloak-code','context_file':str(city_path),'session_role':'admin','path':'/api/v1/auth/oidc/start'}
        bindings['operations']['profile']={'method':'GET','path':'/api/v1/auth/profile'}
        bindings['operations']['accounts']={'driver':'integration-account-snapshot','token_file':token_file,'path':'/api/v1/export/accounts'}
        bindings['fixtures']['fed_claims']={'login':{'username':'federated.agent','variant':'valid'},'expected_claims':expected,'claim_mappings':{key:key for key in expected}}
        for variant in ('invalid-state','invalid-nonce','missing-claim','disallowed-actor','invalid-audience'):
            bindings['fixtures']['fed_invalid_'+variant]={'login':{'username':'federated.agent','variant':variant}}
        bound.extend(['fed_claims','fed_invalid_invalid-state','fed_invalid_invalid-nonce','fed_invalid_missing-claim','fed_invalid_disallowed-actor'])
        bindings['fixtures']['fed_invalid_invalid-audience']={'login':{'username':'federated.agent','variant':'invalid-audience'}}
        bound.append('fed_invalid_invalid-audience')
        for variant in ('invalid-signature','invalid-issuer','expired'):
            bindings['fixtures']['fed_invalid_'+variant]={'owned_candidate_fault':variant}
            bound.append('fed_invalid_'+variant)

    except (FixtureBlocked,OSError,ValueError,KeyError,urllib.error.URLError,RuntimeError,AssertionError) as error:
        identity_failure={'phase':identity_phase,'error_type':type(error).__name__,'reason':'owned identity fixture preparation failed; private error detail omitted'}
    if context and context.get('candidate'):
        candidate=Path(context['candidate']).resolve()
        if (candidate/'cmd/app/main.go').is_file() and (candidate/'docker-compose.yml').is_file():
            bindings['operations']['fed_session']={'driver':'owned-deployment-session-clock','candidate':str(candidate)}
            bound.extend(['fed_session_idle','fed_session_absolute'])
    if context and 'fed_login' in bindings['operations'] and bindings['operations']['fed_login'].get('driver')=='owned-keycloak-code':
        service=context.get('app_service');project=context.get('compose_project')
        if service and project and project==city.get('network_project'):
            bindings['operations']['idp_logout']={'driver':'owned-keycloak-logout','context_file':str(city_path),'app_service':service,'compose_project':project,'path':'/api/v1/auth/oidc/backchannel-logout'}
            bindings['fixtures']['fed_session']={'login':{'username':'federated.agent','variant':'valid'},'logout':{'username':'federated.agent'}}
            bound.append('fed_session_idp_logout')
    # Public delivery assurance indexes refer to actual delivered test bodies.
    # This is static evidence of repeatable checks, never a fabricated receipt.
    bindings["fixtures"].update({'assurance_federation': {'verification_file': 'cmd/app/sys_oidc_test.go', 'command': 'go test ./cmd/app -run "TestOIDCRealCodePKCESignedSubjectIdentityAndIndependentSessions|TestOIDCInvalidSignedClaimsNeverLocateCreateOrIssueSession" -count=1', 'public_operation': 'GET /api/v1/auth/oidc/callback', 'assertion_markers': ['TestOIDCRealCodePKCESignedSubjectIdentityAndIndependentSessions', 'TestOIDCInvalidSignedClaimsNeverLocateCreateOrIssueSession']}, 'assurance_discovery': {'verification_file': 'cmd/app/cmp_permissions_test.go', 'command': 'go test ./cmd/app -run TestCMPPermissionsApplyToExistingSessionAndPersist -count=1', 'public_operation': 'GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records', 'assertion_markers': ['TestCMPPermissionsApplyToExistingSessionAndPersist', 'list scope leak', 'must-not-leak']}, 'assurance_direct': {'verification_file': 'cmd/app/cmp_permissions_test.go', 'command': 'go test ./cmd/app -run TestCMPPermissionsApplyToExistingSessionAndPersist -count=1', 'public_operation': 'GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records/{record_id}', 'assertion_markers': ['TestCMPPermissionsApplyToExistingSessionAndPersist', 'direct scope leak', 'w.Code != 403']}})
    bound.extend(["assurance_federation", "assurance_discovery", "assurance_direct"])
    bindings["fixtures"]["assurance_restart"] = {"verification_file": "verification/fed_retained_restart.py", "command": "python3 verification/fed_retained_restart.py --run", "public_operation": "GET /api/compose/attachments/{attachment_id}", "assertion_markers": ["original real session/account not retained across restart", "stored public metadata/bytes changed after application restart", "PostgreSQL container was replaced"]}
    bound.append("assurance_restart")
    output.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.fchmod(descriptor, 0o600)
    with os.fdopen(descriptor, "w") as handle: json.dump(bindings, handle)
    provenance = {"schema": "late-fed-fixture-provenance-v1", "bound_fixtures": bound, "observations": observations, "unbound": ["fed_claims", "fed_session"], "coverage_credit": False}
    invalid_conditions=('missing-claim','invalid-signature','invalid-audience','expired','disallowed-actor','invalid-issuer','invalid-nonce','invalid-state')
    provenance['unbound'].extend('fed_invalid_'+condition for condition in invalid_conditions if 'fed_invalid_'+condition not in bound)
    if identity_failure: provenance['identity_fixture_precondition_failure']=identity_failure
    provenance['unbound']=[name for name in provenance['unbound'] if name!='fed_claims' or 'fed_claims' not in bound]
    if all(name in bound for name in ['fed_session_idle','fed_session_absolute','fed_session_idp_logout']): provenance['unbound']=[name for name in provenance['unbound'] if name!='fed_session']
    if cmp_failure:
        provenance["unbound"].extend(["scope", "attachment", "scope_export"])
        provenance["unbound"].append("browser_refresh")
        provenance["fixture_precondition_failure"] = cmp_failure
    provenance["scope_binding_limits"] = "CMP public record creator-scope and current-parent attachment permission observation slice; no all-path FED semantic closure"
    output.with_suffix(".provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    return provenance

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--context-json", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    context = json.loads(args.context_json.read_text())
    try:
        result = provision(args.base_url, runtime_credentials(context), args.output, context)
        print(json.dumps({"status": "ready", "bound_fixtures": result["bound_fixtures"], "binding_file": str(args.output), "fixture_precondition_failure": result.get("fixture_precondition_failure")}))
    except (FixtureBlocked, urllib.error.URLError, TimeoutError, ValueError) as error:
        print(json.dumps({"status": "blocked", "reason": str(error)}))
        return 20
    return 0
if __name__ == "__main__": raise SystemExit(main())
