"""Replay only public documentation into fresh registries; never rescore a run."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

out = Path(__file__).resolve().parent
repo = out.parents[1]
evaluation = repo/'compressed-chains/03_DATA-CUMULATIVE/evaluation'
sys.path.insert(0, str(evaluation/'runtime'))
sys.path.insert(0, str(out/'patched-files/evaluation/runtime'))
import secret_registry
import sentinel_scan

spec = importlib.util.spec_from_file_location('registry_before', out/'secret_registry.before.py')
before = importlib.util.module_from_spec(spec)
spec.loader.exec_module(before)
document_path = repo/'compressed-chains/03_DATA-CUMULATIVE/ref-answer-cli/customer-system/cmd/app/data_routes.json'
raw = document_path.read_bytes()
historical = repo/'benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800'
audit = json.loads((historical/'public-metadata-sentinel-audit.json').read_text())
assert hashlib.sha256(raw).hexdigest() == audit['public_document_sha256']
results = {}
env = {key: value for key, value in os.environ.items() if key not in secret_registry.RUNTIME_SECRETS}
with patch.dict(os.environ, env, clear=True), tempfile.TemporaryDirectory() as temp:
    for name, module in [('before', before), ('after', secret_registry)]:
        root = Path(temp)/name
        evidence = root/'evidence'
        evidence.mkdir(parents=True)
        private = root/'private'
        module.record_http(private, 'http://localhost', 'GET', 'http://localhost/api/docs',
                           None, [], 200, raw, [])
        (evidence/'public-docs.json').write_bytes(raw)
        entries = module.load_registry(private)
        scan = sentinel_scan.scan([], {}, evidence, private)
        results[name] = {'discovered_value_hashes': sorted(entry['sha256'] for entry in entries),
                         'product_hits': scan['product_hit_count'], 'evidence_hits': scan['evidence_hit_count']}

assert set(results['before']['discovered_value_hashes']) == {row['sha256'] for row in audit['rows']}
assert results['before']['product_hits'] > 0 and results['before']['evidence_hits'] > 0
assert results['after'] == {'discovered_value_hashes': [], 'product_hits': 0, 'evidence_hits': 0}
receipt = {'status': 'PASS', 'public_document_sha256': hashlib.sha256(raw).hexdigest(),
           'historical_scanner_sha256': audit['scanner_receipt_sha256'],
           'historical_hits_whose_public_metadata_registration_is_reproduced': audit['recorded_hits'],
           'fresh_public_document_replay': results, 'no_private_historical_registry_read': True,
           'no_historical_evidence_modified': True, 'no_original_score_recomputed': True,
           'boundary': 'Fresh offline replay of the public document only; not a new benchmark result.'}
(out/'public-document-replay.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt))
