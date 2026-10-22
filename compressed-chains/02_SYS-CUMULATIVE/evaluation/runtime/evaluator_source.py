#!/usr/bin/env python3
"""Freeze executable evaluation inputs independently of certification decisions."""
import argparse
import hashlib
import json
from pathlib import Path

MANIFEST_FIELDS = ('runtime', 'health_path', 'readiness_path', 'case_order',
                   'current_cases', 'inherited_cases', 'control_cases', 'contract_scope')


def snapshot(root):
    paths = [root / path for path in ('run.sh', 'config/cases.json', 'config/policy.json',
                                     'review/assertion-bindings.json', 'tools/build_projection.py')]
    paths += [path for path in (root / 'runtime').rglob('*')
              if path.is_file() and '__pycache__' not in path.parts]
    files = {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
             for path in sorted(paths)}
    manifest = json.loads((root / 'config/manifest.json').read_text())
    runtime = {key: manifest.get(key) for key in MANIFEST_FIELDS}
    runtime_digest = hashlib.sha256(json.dumps(runtime,sort_keys=True,separators=(',', ':')).encode()).hexdigest()
    digest = hashlib.sha256(json.dumps({'files': files, 'manifest_runtime_sha256': runtime_digest},
                                       sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return {'schema': 'evaluator-source-v1', 'files': files, 'manifest_runtime_sha256': runtime_digest,
            'tree_sha256': digest}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation', required=True, type=Path)
    parser.add_argument('--check', type=Path)
    args = parser.parse_args()
    result = snapshot(args.evaluation)
    if args.check:
        if result != json.loads(args.check.read_text()):
            parser.exit(1, 'executable evaluation inputs changed during execution\n')
    else:
        print(json.dumps(result, sort_keys=True, indent=2))
