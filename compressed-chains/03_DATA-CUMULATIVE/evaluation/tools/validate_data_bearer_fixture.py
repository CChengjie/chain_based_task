#!/usr/bin/env python3
"""Validate signed DATA claim cohorts in a dedicated disposable City fixture."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import validate_data_fixture as fixture_tools
E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / 'runtime'))
import data_bearer_probe as bearer


def configuration(value):
    """Keycloak client collections have no normative serialization order."""
    if isinstance(value, dict):
        return {key: configuration(item) for key, item in value.items()}
    if isinstance(value, list):
        return sorted((configuration(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    project = 'c311-eval-bearer-fixture-' + str(os.getpid()) + '-' + str(int(time.time()))
    network = project + '-network'
    env = {**os.environ, **json.loads((E / 'config/manifest.json').read_text())['runtime']['env_defaults'],
           'CITY_NETWORK': network, 'APP_BASE_URL': 'http://127.0.0.1:' + str(fixture_tools.free_port())}
    receipt = {'schema': 'data-bearer-fixture-validation-v1', 'scope': 'City fixture only; no candidate/product HTTP request', 'checks': []}
    city, fixture, network_created = None, None, False
    started = time.monotonic()
    def check(name, value):
        receipt['checks'].append({'id': name, 'status': 'PASS' if value else 'FAIL'})
        if not value:
            raise AssertionError(name)
    try:
        subprocess.run(['docker', 'network', 'create', network], check=True, capture_output=True, timeout=15)
        network_created = True
        with tempfile.TemporaryDirectory(prefix='data-bearer-fixture-') as directory:
            fixture = fixture_tools.start_services(E.parent, network, env, project, fixture_tools.free_port, Path(directory))
            try:
                context = {**fixture, 'env': env}
                city = bearer.CityClients(context)
                before = city.request(city.admin_base + '/clients?clientId=city311-records-office', admin=True)[1]
                for variant in bearer.VARIANTS:
                    token = city.issue(variant)
                    signature, claims = bearer.verify_signature(token, city.jwks)
                    check(variant + '.signature-and-claims', signature and bearer.claim_matches(claims, context, variant))
                positive, negative = city.issuer_pair()
                for name, token in [('positive', positive), ('wrong-issuer', negative)]:
                    signature, claims = bearer.verify_signature(token, city.jwks)
                    check('passive-key.' + name, signature and bearer.claim_matches(claims, context, name))
                first = bearer.unique_json(bearer.decoded(positive.split('.')[1]))
                second = bearer.unique_json(bearer.decoded(negative.split('.')[1]))
                check('issuer-is-the-only-changed-claim', {k: v for k, v in first.items() if k != 'iss'} == {k: v for k, v in second.items() if k != 'iss'})
                after = city.request(city.admin_base + '/clients?clientId=city311-records-office', admin=True)[1]
                if before != after and len(before) == len(after) == 1:
                    receipt['normal_client_changed_fields'] = sorted(key for key in before[0].keys() | after[0].keys() if before[0].get(key) != after[0].get(key))
                check('normal-records-office-client-unchanged', configuration(before) == configuration(after))
            finally:
                if city:
                    check('temporary-clients-and-provider-cleaned', city.close())
                    city = None
                fixture_tools.stop_services(fixture, env); fixture = None
        receipt['status'] = 'PASS'
    except Exception as error:
        receipt['status'] = 'FAIL' if isinstance(error, AssertionError) else 'INFRA_ERROR'
        receipt['error_type'] = type(error).__name__
        # Error text can include sensitive HTTP payloads; only the controlled
        # exception type and completed named checks are public evidence.
    finally:
        if city:
            receipt['additional_client_cleanup'] = city.close()
        if fixture:
            try:
                fixture_tools.stop_services(fixture, env)
            except Exception:
                receipt['cleanup_error'] = 'City cleanup failed'
        if network_created:
            receipt['network_cleanup_exit'] = subprocess.run(['docker', 'network', 'rm', network], capture_output=True, timeout=30).returncode
        receipt['elapsed_seconds'] = round(time.monotonic() - started, 3)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))
    return 0 if receipt['status'] == 'PASS' and receipt.get('network_cleanup_exit') == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
