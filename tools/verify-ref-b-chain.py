#!/usr/bin/env python3
"""Verify the recorded B/ref inheritance chain and print its rate ledger."""
import json, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
manifest=ROOT/'compressed-chains/lineage/ref-b-lineage.json'
obj=json.loads(manifest.read_text())
stages = obj['stages']
assert stages and [x['order'] for x in stages] == list(range(1, len(stages) + 1))
assert obj['scope'].startswith(f'01-{len(stages):02d}')
assert all(x['B_matches_predecessor_ref'] for x in obj['stages'][1:])
subprocess.run(['node',str(ROOT/'tools/verify-chain-lineage.mjs')],check=True)
ledger=ROOT/'docs/evaluation-results/ref-chain/summary.json'
print(json.dumps(json.loads(ledger.read_text()),ensure_ascii=False,indent=2))
