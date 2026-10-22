"""Explain recorded hits using only static public docs, never private secrets."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json

out = Path(__file__).resolve().parent
repo = out.parents[2]
product = repo / 'compressed-chains/03_DATA-CUMULATIVE/ref-answer-cli/customer-system'
raw = out / 'raw/20261022064646-17195-2252017861-candidate'
doc_path = product / 'cmd/app/data_routes.json'
document = json.loads(doc_path.read_text())
scan = json.loads((raw / 'sentinel-scan.json').read_text())
public_hashes = defaultdict(list)

def add(value, pointer, derivation):
    digest = hashlib.sha256(value.encode()).hexdigest()
    public_hashes[digest].append({'public_document_pointer': pointer, 'derivation': derivation})

def visit(value, pointer='', field=''):
    if isinstance(value, str):
        add(value, pointer, 'literal static public metadata')
        if field == 'authorization':
            # Exact credential_header_values rule applied by the evaluator to
            # JSON descriptions as well as actual HTTP authorization headers.
            add(value.split(' ', 1)[-1], pointer, 'authorization value after first space, per original registry rule')
    elif isinstance(value, dict):
        for key, item in value.items():
            visit(item, pointer+'/'+key.replace('~', '~0').replace('/', '~1'), key)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            visit(item, pointer+'/'+str(index), str(index))

visit(document)
counts = Counter(hit['sentinel_sha256'] for hit in scan['hits'])
rows = [{'sha256': digest, 'recorded_hits': count, 'source_counts': dict(Counter(hit['source'] for hit in scan['hits'] if hit['sentinel_sha256']==digest)), 'public_metadata_matches': public_hashes.get(digest, [])[:3]} for digest,count in counts.items()]
result = {'status': 'PASS' if all(row['public_metadata_matches'] for row in rows) else 'UNRESOLVED', 'public_document_sha256': hashlib.sha256(doc_path.read_bytes()).hexdigest(), 'scanner_receipt_sha256': hashlib.sha256((raw/'sentinel-scan.json').read_bytes()).hexdigest(), 'recorded_hits': len(scan['hits']), 'public_metadata_matched_hits': sum(row['recorded_hits'] for row in rows if row['public_metadata_matches']), 'unexplained_hits': sum(row['recorded_hits'] for row in rows if not row['public_metadata_matches']), 'rows': rows, 'source_basis': ['Public /api/docs embeds and serves data_routes.json: data_gateway.go:175-194', 'Static document generator: tools/generate_docs.py:46-52', 'Registry JSON secret-name/header interpretation: secret_registry.py:33-49,103-105,293-300'], 'no_private_registry_read': True, 'no_public_evidence_unredacted': True, 'no_gate_changed_or_score_recomputed': True, 'limitation': 'Explains these recorded scanner hits only; does not prove absence of other confidentiality defects.'}
(out/'public-metadata-sentinel-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({key: result[key] for key in ('status','recorded_hits','public_metadata_matched_hits','unexplained_hits')},ensure_ascii=False))
