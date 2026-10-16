#!/usr/bin/env python3
"""Bind an execution to the exact candidate files, including delivery notes."""
import argparse
import hashlib
import json
from pathlib import Path


def snapshot(root):
    files = {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
             for path in sorted(root.rglob('*'))
             if path.is_file() and '.git' not in path.parts and '__pycache__' not in path.parts}
    digest = hashlib.sha256(json.dumps(files, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return {'schema': 'candidate-source-v1', 'files': files, 'tree_sha256': digest}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--check', type=Path)
    args = parser.parse_args()
    result = snapshot(args.candidate)
    if args.check:
        if result != json.loads(args.check.read_text()):
            parser.exit(1, 'candidate source changed during evaluation\n')
    else:
        print(json.dumps(result, sort_keys=True, indent=2))
