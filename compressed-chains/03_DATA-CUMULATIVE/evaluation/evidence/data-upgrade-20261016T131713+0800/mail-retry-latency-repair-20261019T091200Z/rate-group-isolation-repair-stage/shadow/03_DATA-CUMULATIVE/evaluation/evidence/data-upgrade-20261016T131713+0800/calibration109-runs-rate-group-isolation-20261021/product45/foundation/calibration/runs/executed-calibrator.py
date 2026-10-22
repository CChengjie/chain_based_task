#!/usr/bin/env python3
"""Calibrate vocabulary, preference and correlation core faults in owned copies."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import calibrate_public_api as runner

E = Path(__file__).resolve().parents[1]
VARIANTS = {
    'positive': ('05_fnd05.go', '', ''),
    'vocabulary-status': ('05_fnd05.go', 'jsonResponse(w, http.StatusOK, map[string]any{"language": language, "vocabularies": vocabularies(language)})', 'jsonResponse(w, http.StatusCreated, map[string]any{"language": language, "vocabularies": vocabularies(language)})'),
    'vocabulary-order': ('05_fnd05.go', '"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"', '"PORTAL_AUTHENTICATED", "PORTAL_ANONYMOUS", "STAFF_IN_PERSON", "API"'),
    'vocabulary-missing-field': ('05_fnd05.go', '"label_language": labelLanguage', '"label_locale": labelLanguage'),
    'preference-wrong-response': ('11_sys_accounts.go', 'map[string]string{"language": body.Language}', 'map[string]string{"language": "WRONG"}'),
    'preference-persistent-cookie': ('11_sys_accounts.go', 'Name: "city311_language", Value: body.Language, Path: "/", HttpOnly: true', 'Name: "city311_language", Value: body.Language, Path: "/", MaxAge: 3600, HttpOnly: true'),
    'correlation-missing': ('main.go', 'rw.Header().Set("X-Request-Id", id)', 'rw.Header().Del("X-Request-Id")'),
    'correlation-valid-replaced': ('main.go', 'if !validRequestID.MatchString(id) {', 'if true {'),
    'correlation-invalid-preserved': ('main.go', 'if !validRequestID.MatchString(id) {', 'if id == "" {'),
    'account-language-not-saved': ('11_sys_accounts.go', 'account.PreferredLanguage = body.Language', 'account.PreferredLanguage = "EN"'),
    'invalid-language-writes-cookie': ('11_sys_accounts.go', 'if body.Language == "" {', 'if body.Language == "" || (body.Language != "EN" && body.Language != "ES" && body.Language != "VI") { http.SetCookie(w, &http.Cookie{Name: "city311_language", Value: "EN", Path: "/"}) }; if body.Language == "" {'),
    'invalid-language-writes-account': ('11_sys_accounts.go', 'if body.Language == "" {', 'if body.Language == "" || (body.Language != "EN" && body.Language != "ES" && body.Language != "VI") { s.mu.Lock(); if actor := actorFrom(r,s); actor != "" { account := s.users[actor]; account.PreferredLanguage = "EN"; s.users[actor] = account; s.saveLocked() }; s.mu.Unlock() }; if body.Language == "" {'),
    'invalid-auth-language-writes-cookie': ('11_sys_accounts.go', 'if body.Language == "" {', 'if body.Language == "" { if _, cookieErr := r.Cookie("city311_session"); cookieErr == nil { http.SetCookie(w, &http.Cookie{Name: "city311_language", Value: "EN", Path: "/"}) } }; if body.Language == "" {'),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--probe', type=Path, required=True)
    parser.add_argument('--variants', nargs='+', choices=VARIANTS, default=list(VARIANTS))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location('staged_semantic_matrix', args.probe)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.RUNTIME = E / 'runtime'
    module.TASK = E.parent
    runner.Matrix = module.Matrix
    runner.VARIANTS = VARIANTS
    runner.PROBE_SOURCE = args.probe
    runner.CALIBRATOR_SOURCE = Path(__file__).resolve()
    shutil.copyfile(args.probe, args.output / 'executed-probe.py')
    shutil.copyfile(Path(__file__), args.output / 'executed-calibrator.py')
    shutil.copyfile(Path(runner.__file__), args.output / 'executed-harness.py')
    results = [runner.run(name, args.output) for name in args.variants]
    # Bind the archived probe independently of the working-tree location.
    import hashlib
    actual = hashlib.sha256(args.probe.read_bytes()).hexdigest()
    (args.output / 'results.json').write_text(json.dumps({'executed_probe_sha256': actual, 'results': results, 'certifies_contracts': False}, indent=2) + '\n')
    return 0 if all(result['status'] in ('PASS', 'DETECTED') for result in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
