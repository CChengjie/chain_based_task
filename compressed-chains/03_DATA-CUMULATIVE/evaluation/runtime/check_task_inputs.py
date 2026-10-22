#!/usr/bin/env python3
"""Verify the supplied work order, annexes and City runtime against provenance."""
import argparse
import hashlib
import json
from pathlib import Path


def verify(task, manifest):
    task = task.resolve()
    source_file = task / 'input-sources.json'
    if hashlib.sha256(source_file.read_bytes()).hexdigest() != manifest.get('input_sources_sha256'):
        raise ValueError('task input provenance binding changed')
    sources = json.loads(source_file.read_text())
    records = [sources['normative_work_order'], *sources['inputs']]
    seen = set()
    for item in records:
        relative = Path(item['path'])
        if relative.is_absolute() or '..' in relative.parts or str(relative) in seen:
            raise ValueError('invalid or duplicate task input path')
        path = task / relative
        if not path.resolve().is_relative_to(task):
            raise ValueError('task input escapes the supplied task')
        seen.add(str(relative))
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            raise ValueError('supplied task input changed: ' + str(relative))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--task', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    try:
        verify(args.task, json.loads(args.manifest.read_text()))
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, 'task input validation failed: ' + str(error) + '\n')
