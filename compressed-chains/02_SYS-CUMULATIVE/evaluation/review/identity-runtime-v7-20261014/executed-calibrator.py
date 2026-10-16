#!/usr/bin/env python3
"""Run real City identity observations against temporary, explicitly faulty products.

This does not promote Contracts. Each variant receives a fresh isolated PostgreSQL
volume and supplied City services. Product source, B, and evaluator expectations
are never rewritten. Results distinguish detected defects from probe blind spots.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

E = Path(__file__).resolve().parents[1]
TASK = E.parent
sys.path.insert(0, str(E / 'runtime/foundation/sys-body'))
import evaluate
import external_cases
import runtime_fixture
sys.path.insert(0, str(E / 'runtime'))
import identity_matrix
import evaluator_source

VARIANTS = {
    'positive-matrix': ('', '', ['identity_matrix']),
    'positive-signout-204': ('jsonResponse(w, http.StatusOK, map[string]string{\"status\": \"revoked\"})', 'w.WriteHeader(http.StatusNoContent)', ['identity_matrix']),
    'positive-start-303': ('http.Redirect(w, r, redirect, http.StatusFound)',
        'http.Redirect(w, r, redirect, http.StatusSeeOther)', ['identity_matrix']),
    'positive-callback-redirect': ('jsonResponse(w, 200, s.sessionProjection(actor))',
        'if strings.HasSuffix(r.URL.Path, "/callback") { http.Redirect(w, r, "/healthz", http.StatusSeeOther) } else { jsonResponse(w, 200, s.sessionProjection(actor)) }', ['identity_matrix']),
    'signout-keeps-server-session': ('\t\t\tdelete(s.sessions, token)\n\t\t\tdelete(s.sessionTimes, token)',
        '\t\t\t_ = token // Deliberately faulty: only expire the browser cookie.', ['identity_matrix']),
    'signout-only-profile-denied': ('actor := s.sessions[token]\n\tlifetime, exists := s.sessionTimes[token]',
        'actor := s.sessions[token]\n\tif actor != "" { s.values["calibration-session-"+token] = actor } else if token != "" && r.URL.Path != "/api/v1/account/profile" { return s.values["calibration-session-"+token] }\n\tlifetime, exists := s.sessionTimes[token]', ['identity_matrix']),
    'oidc-start-unavailable': ('func (s *state) startFederation(w http.ResponseWriter, r *http.Request, provider string) {',
        'func (s *state) startFederation(w http.ResponseWriter, r *http.Request, provider string) {\n\tif provider == "oidc" { identityRejected(w); return }', ['identity_matrix']),
    'identity-start-wrong-origin': ('http.Redirect(w, r, redirect, http.StatusFound)',
        '_ = redirect; http.Redirect(w, r, "http://127.0.0.1:1/not-city", http.StatusFound)', ['identity_matrix']),
    'oidc-callback-unavailable': ('mux.HandleFunc("/api/v1/auth/oidc/callback", s.oidcCallback)',
        'mux.HandleFunc("/api/v1/auth/oidc/callback", func(w http.ResponseWriter, r *http.Request) { identityRejected(w) })', ['identity_matrix']),
    'oidc-omits-pkce': (', oauth2.S256ChallengeOption(flow.Verifier)', '', ['identity_matrix']),
    'oidc-omits-email-scope': ('Scopes: []string{oidc.ScopeOpenID, "profile", "email"}',
        'Scopes: []string{oidc.ScopeOpenID, "profile"}', ['identity_matrix']),
    'positive': ('', '', ['oidc_unverified', 'oidc_link', 'saml_tampered_signature']),
    'accept-unverified-email': (
        'json.Unmarshal(claims["email_verified"], &emailVerified) != nil || !emailVerified',
        'json.Unmarshal(claims["email_verified"], &emailVerified) != nil', ['oidc_unverified']),
    'retain-declined-link-token': ('\tdelete(s.values, key)\n\tif decline {',
        '\t// Deliberately faulty calibration: leave declined receipt usable.\n\tif decline {', ['oidc_link']),
    'trust-unsigned-saml-fallback': (
        '\tassertion, err := sp.ParseResponse(r, []string{flow.RequestID})\n\tif err != nil {\n\t\tidentityRejected(w)\n\t\treturn\n\t}',
        '\tassertion, err := sp.ParseResponse(r, []string{flow.RequestID})\n\tif err != nil {\n\t\traw, decodeErr := base64.StdEncoding.DecodeString(r.PostForm.Get("SAMLResponse"))\n\t\tvar response saml.Response\n\t\tif decodeErr != nil || xml.Unmarshal(raw, &response) != nil || response.Assertion == nil {\n\t\t\tidentityRejected(w)\n\t\t\treturn\n\t\t}\n\t\tassertion = response.Assertion\n\t}', ['saml_tampered_signature']),
}


def tree(root):
    return {str(path.relative_to(root)):hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(root.rglob('*'))
            if path.is_file() and '.git' not in path.parts and '__pycache__' not in path.parts}


def tree_hash(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()


PRODUCERS = ('runtime/identity_matrix.py','runtime/foundation/sys-body/evaluate.py',
             'runtime/foundation/sys-body/external_cases.py','runtime/foundation/sys-body/runtime_fixture.py')


def module_path(name):
    if name == 'signout-only-profile-denied':
        return 'cmd/app/main.go'
    return 'cmd/app/sys_session.go' if name in ('signout-keeps-server-session','positive-signout-204') else 'cmd/app/sys_federation.go'


def edits(name):
    before,after,_=VARIANTS[name]
    changes=[{'before':before,'after':after}]
    if name=='positive-callback-redirect':
        changes += [{'before':'issueFederatedSessionLocked(w, ','after':'issueFederatedSessionLocked(w, r, '},
                    {'before':'issueFederatedSessionLocked(w http.ResponseWriter, actor string)','after':'issueFederatedSessionLocked(w http.ResponseWriter, r *http.Request, actor string)'}]
    if name=='trust-unsigned-saml-fallback':
        changes += [{'before':'"encoding/json"','after':'"encoding/json"\n\t"encoding/xml"'}]
    return changes


def run_variant(name, output, complete_unverified_claims):
    frozen_evaluator=json.loads((output/'evaluator-source.json').read_text())
    if evaluator_source.snapshot(E)!=frozen_evaluator:raise ValueError('executable evaluator changed before identity variant '+name)
    destination = output / name
    destination.mkdir()
    started = time.monotonic()
    project = 'sys-identity-calibration-' + str(os.getpid()) + '-' + name[:18]
    network = project + '-net'
    fixture = None
    compose = None
    env = os.environ.copy()
    for line in (TASK / 'runtime/compose.env').read_text().splitlines():
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            env[key] = value
    port = evaluate.free_port()
    env.update(APP_PORT=str(port), APP_BASE_URL=f'http://127.0.0.1:{port}', CITY_NETWORK=network)
    result = {'evaluator_source_sha256':hashlib.sha256((output/'evaluator-source.json').read_bytes()).hexdigest(),'schema':'sys-identity-calibration-v2','variant': name, 'status': 'INFRA_ERROR', 'cases': [], 'cleanup':False,
              'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'producer_files':{name:hashlib.sha256((E/name).read_bytes()).hexdigest() for name in PRODUCERS},
              'complete_unverified_claims': complete_unverified_claims,
              'matrix_probe_sha256': hashlib.sha256((E / 'runtime/identity_matrix.py').read_bytes()).hexdigest()}
    with tempfile.TemporaryDirectory(prefix='sys-identity-calibration-') as temp:
        temp = Path(temp)
        product = temp / 'customer-system'
        shutil.copytree(TASK / 'ref-answer/customer-system', product)
        baseline=tree(product);result['reference_tree_sha256']=tree_hash(baseline)
        (destination/'reference-tree.json').write_text(json.dumps(baseline,sort_keys=True,indent=2)+'\n')
        source = product / module_path(name)
        original = source.read_text()
        _,_,cases=VARIANTS[name]
        mutation={'edits':edits(name)}
        modified=original
        for change in mutation['edits']:
            old,new=change['before'],change['after']
            if old:
                if old not in modified:
                    raise ValueError('controlled identity mutation no longer matches product: '+name)
                modified=modified.replace(old,new)
        source.write_text(modified)
        result['module_path']=str(source.relative_to(product))
        result['original_module_sha256']=hashlib.sha256(original.encode()).hexdigest()
        result['variant_module_sha256']=hashlib.sha256(modified.encode()).hexdigest()
        (destination/'mutation.json').write_text(json.dumps(mutation,indent=2)+'\n')
        result['mutation_sha256']=hashlib.sha256((destination/'mutation.json').read_bytes()).hexdigest()
        variant_tree=tree(product);result['variant_tree_sha256']=tree_hash(variant_tree)
        (destination/'variant-tree.json').write_text(json.dumps(variant_tree,sort_keys=True,indent=2)+'\n')
        runtime_tree=tree(TASK/'runtime');result['runtime_tree_sha256']=tree_hash(runtime_tree)
        (destination/'runtime-tree.json').write_text(json.dumps(runtime_tree,sort_keys=True,indent=2)+'\n')
        # Improve a test principal independently of product logic; supplied input
        # remains unchanged. This isolates email_verified from missing claims.
        episode = temp / 'episode'
        shutil.copytree(TASK / 'runtime', episode / 'runtime')
        if complete_unverified_claims:
            realm_path = episode / 'runtime/identity/city311-realm.json'
            realm = json.loads(realm_path.read_text())
            for user in realm['users']:
                if user['username'] == 'federated.unverified':
                    user['attributes']['department_codes'] = ['SANITATION']
                    user['attributes']['district_codes'] = ['SOUTH']
            realm_path.write_text(json.dumps(realm))
        compose = ['docker', 'compose', '--project-name', project, '--env-file', str(TASK / 'runtime/compose.env'), '-f', str(product / 'docker-compose.yml')]
        def command(arguments, log, timeout=600):
            with (destination / log).open('w') as handle:
                subprocess.run(arguments, env=env, stdout=handle, stderr=subprocess.STDOUT, check=True, timeout=timeout)
        try:
            command(['docker', 'network', 'create', network], 'network-create.log', 30)
            fixture = runtime_fixture.start_services(episode, network, env, project, evaluate.free_port)
            command(compose + ['up', '--build', '-d'], 'build-launch.log')
            client = evaluate.Client(env['APP_BASE_URL'])
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                try:
                    if client.request('GET', '/healthz')[0] == 200:
                        break
                except (OSError, TimeoutError):
                    pass
                time.sleep(1)
            else:
                raise RuntimeError('candidate readiness timeout')
            context = {'client': client, 'env': env, **fixture}
            for case in cases:
                try:
                    if case == 'identity_matrix':
                        receipt = identity_matrix.Matrix(env['APP_BASE_URL'], context).run()
                        (destination / 'identity-matrix.json').write_text(json.dumps(receipt, indent=2)+'\n')
                        result['receipt_sha256']=hashlib.sha256((destination/'identity-matrix.json').read_bytes()).hexdigest()
                        if receipt['status'] == 'INFRA_ERROR':
                            raise RuntimeError('identity matrix observation incomplete')
                        if receipt['status'] != 'PASS':
                            raise AssertionError('identity matrix named checks failed')
                    else:
                        getattr(external_cases, case)(context)
                    row = {'case': case, 'status': 'PASS'}
                except AssertionError as error:
                    row = {'case': case, 'status': 'FAIL', 'reason': evaluate.redact(str(error), context)}
                result['cases'].append(row)
            statuses = [row['status'] for row in result['cases']]
            result['status'] = ('PASS' if all(s == 'PASS' for s in statuses) else 'FAIL') if name.startswith('positive') else ('DETECTED' if 'FAIL' in statuses else 'NOT_DETECTED')
        except Exception as error:
            result['error'] = type(error).__name__ + ': infrastructure or probe execution incomplete'
        finally:
            try:
                command(compose + ['logs', '--no-color'], 'application.log', 30)
            except Exception:
                pass
            cleanup_errors=[]
            cleanup_steps=[(compose+['down','--volumes','--remove-orphans'],'cleanup.log')]
            if fixture:cleanup_steps.append((fixture['services_compose']+['down','--volumes','--remove-orphans'],'city-cleanup.log'))
            cleanup_steps.append((['docker','network','rm',network],'network-cleanup.log'))
            for arguments,log in cleanup_steps:
                try:command(arguments,log,60)
                except Exception as error:cleanup_errors.append(type(error).__name__+': '+log)
            if fixture:shutil.rmtree(fixture['fixture_root'],ignore_errors=True)
            result['evaluator_source_unchanged']=evaluator_source.snapshot(E)==frozen_evaluator
            if not result['evaluator_source_unchanged']:result.update(status='INFRA_ERROR',error='executable evaluator changed during calibration')
            result['cleanup']=not cleanup_errors
            if cleanup_errors:result.update(status='INFRA_ERROR',cleanup_errors=cleanup_errors)
            result['seconds'] = round(time.monotonic() - started, 3)
            (destination / 'results.json').write_text(json.dumps(result, indent=2)+'\n')
            print(json.dumps(result), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--variants', nargs='+', choices=VARIANTS, default=list(VARIANTS))
    parser.add_argument('--complete-unverified-claims', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'evaluator-source.json').write_text(json.dumps(evaluator_source.snapshot(E),sort_keys=True,indent=2)+'\n')
    shutil.copyfile(E / 'runtime/identity_matrix.py', args.output / 'executed-matrix-probe.py')
    shutil.copyfile(Path(__file__),args.output/'executed-calibrator.py')
    for name in PRODUCERS:
        destination=args.output/'executed-producers'/name
        destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(E/name,destination)
    results = [run_variant(name, args.output, args.complete_unverified_claims) for name in args.variants]
    (args.output / 'results.json').write_text(json.dumps({'cases': results, 'certifies_contracts': False}, indent=2)+'\n')
    return 0 if all(result['status'] in ('PASS', 'DETECTED') for result in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
