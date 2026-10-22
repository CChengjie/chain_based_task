#!/usr/bin/env python3
"""Create isolated, single-defect foundation calibration variants.

This generator accepts only the known reference source shape; it never mutates
an evaluated candidate. The caller owns building/running/cleaning its copy.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

MUTATIONS = {
    'early-ready': ('cmd/app/main.go', '\ts.db = database\n', '\ts.db = database\n\ts.ready = true // calibration defect: advertise readiness before initialization\n'),
    'reseed-content': ('cmd/app/sys_storage.go', '\tinitSYSContentLocked(s)\n', '\tfor key := range s.values {\n\t\tif strings.HasPrefix(key, "content/") { delete(s.values, key) }\n\t}\n\tinitSYSContentLocked(s)\n'),
    'omit-migrations': ('cmd/app/sys_storage.go', '\t\tif _, e = tx.ExecContext(ctx, string(b)); e != nil {\n', '\t\t_ = b // calibration defect: omit startup migration execution\n\t\tif false {\n'),
}

def hashes(root):
    return {str(path.relative_to(root)):hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(root.rglob('*')) if path.is_file()}

def generate(source, destination, kind):
    if destination.exists():
        raise ValueError('destination must not already exist')
    path, before, after = MUTATIONS[kind]
    original = (source / path).read_text()
    if original.count(before) != 1:
        raise ValueError('reference source does not match the one-defect mutation anchor')
    shutil.copytree(source, destination)
    (destination / path).write_text(original.replace(before, after))
    return {'kind':kind,'changed_file':path,'source_sha256':hashes(source),'variant_sha256':hashes(destination)}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True,type=Path)
    parser.add_argument('--destination',required=True,type=Path)
    parser.add_argument('--kind',required=True,choices=MUTATIONS)
    parser.add_argument('--receipt',required=True,type=Path)
    args=parser.parse_args()
    args.receipt.write_text(json.dumps(generate(args.source,args.destination,args.kind),indent=2)+'\n')
