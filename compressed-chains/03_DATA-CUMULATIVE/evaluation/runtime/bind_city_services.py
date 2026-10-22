#!/usr/bin/env python3
"""Bind only evaluator-owned City SMTP/IdP fixtures; commands are fixed here."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'foundation/sys-body'))
from runtime_fixture import start_services, stop_services, control_service, verify_dependency_bindings


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('start', 'stop', 'control', 'verify'))
    parser.add_argument('--state', required=True, type=Path)
    parser.add_argument('--episode', type=Path)
    parser.add_argument('--network')
    parser.add_argument('--project')
    parser.add_argument('--service', choices=('mail', 'identity'))
    parser.add_argument('--operation', choices=('start', 'stop'))
    args = parser.parse_args()
    try:
        if args.action == 'start':
            if not args.episode or not args.network or not args.project:
                raise ValueError('fixture start requires episode, network and project')
            required = ['runtime/city-services.yml', 'runtime/compose.env', 'runtime/identity/city311-realm.json',
                        'runtime/mail/certs/mail.crt', 'runtime/mail/certs/mail.key']
            if any(not (args.episode / name).is_file() for name in required):
                raise ValueError('City runtime input bundle is incomplete')
            import yaml
            env = dict(os.environ)
            fixture = start_services(args.episode.resolve(), args.network, env, args.project, free_port, args.state.parent)
            fixture['fixture_root'] = str(fixture['fixture_root'])
            fixture['network'] = args.network
            fixture['environment'] = {key:env[key] for key in ('MAIL_SMTP_ADDR', 'OIDC_ISSUER_URL', 'SAML_METADATA_URL')}
            args.state.write_text(json.dumps(fixture, indent=2)+'\n')
        elif args.action == 'stop':
            if args.state.exists():
                stop_services(json.loads(args.state.read_text()), dict(os.environ))
        elif args.action == 'verify':
            fixture = json.loads(args.state.read_text())
            print(json.dumps({'status': 'PASS', 'dependency_bindings': verify_dependency_bindings(fixture, dict(os.environ))}))
        else:
            if not args.service or not args.operation:
                raise ValueError('fixture control requires an allowlisted service and operation')
            fixture = json.loads(args.state.read_text())
            print(json.dumps(control_service(fixture, dict(os.environ), args.service, args.operation)))
    except (ValueError, KeyError, ImportError, FileNotFoundError) as error:
        print(json.dumps({'status':'CONFIG_ERROR', 'detail':str(error)}), file=sys.stderr)
        return 30
    except (subprocess.SubprocessError, RuntimeError, OSError) as error:
        # Subprocess arguments can include configuration paths, but never emit
        # captured service logs or interpolated environment values here.
        print(json.dumps({'status':'INFRA_ERROR', 'detail':type(error).__name__ + ': City fixture operation failed'}), file=sys.stderr)
        return 20
    return 0

if __name__ == '__main__': sys.exit(main())
