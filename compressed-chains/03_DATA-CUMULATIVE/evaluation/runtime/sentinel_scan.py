#!/usr/bin/env python3
"""Scan explicit product outputs and public evidence; never scan fixture inputs.

The private index and secret registry stay in the runner's temporary directory.
Receipts contain hashes and source locations, never matched plaintext or context.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from secret_registry import (leaves, load_registry, parsed_json, redact_entries, secret_key,
                             match_mode, credential_header_values, sensitive_json_values, json_strings,
                             json_documents, document_keys, document_fields, pointer_key, representation_fields)


def _progress(phase, completed, started, last, force=False):
    now = time.monotonic()
    if force or now - last >= 30:
        print('[secrecy] phase=' + phase + ' completed_files=' + str(completed) + ' elapsed=' + str(int(now - started)) + 's', file=sys.stderr, flush=True)
        return now
    return last


def scan(outputs, secrets, evidence, registry_root=None):
    started = time.monotonic()
    last_progress = _progress('scan_start', 0, started, started, True)
    completed = 0
    hashes = {key: hashlib.sha256(value.encode()).hexdigest() for key, value in secrets.items() if value}
    entries = [{'kind':key, 'value':value, 'sha256':hashes[key], 'match':match_mode(value)} for key,value in secrets.items() if value]
    dynamic = []
    sources = list(outputs)
    if registry_root and (registry_root/'outputs.jsonl').exists():
        dynamic = load_registry(registry_root)
        entries += dynamic
        hashes.update({'dynamic.'+item['sha256']:item['sha256'] for item in dynamic})
        observations = [json.loads(line) for line in (registry_root/'outputs.jsonl').read_text().splitlines() if line]
        recorded = {item[key] for item in observations for key in ('source_file','source_headers_file') if item.get(key)}
        sources = [item for item in sources if str(Path(item['path']).resolve()) not in recorded] + observations
    if evidence.exists():
        sources += [{'path':str(path), 'source':'published_evidence'} for path in sorted(evidence.rglob('*'))
                    if path.is_file() and path.name != 'sentinel-scan.json']
    hits, visited = [], set()
    for item in sources:
        path = Path(item['path'])
        if not path.is_file() or path.resolve() in visited:
            continue
        visited.add(path.resolve())
        content = path.read_bytes()
        parsed, duplicate_keys = parsed_json(content)
        documents = list(json_documents(content))
        fields = [(pointer, pointer_key(pointer), field) for pointer, field in leaves(parsed)]
        if documents:
            fields = [field for _, _, body in documents for field in document_fields(body)]
        field_representations = {pointer:list(representation_fields(field)) for pointer, _, field in fields if isinstance(field, str)}
        credential_values = sensitive_json_values(content)
        decoded_strings = list(json_strings(content))
        raw_representations = list(representation_fields(content.decode('utf-8', errors='replace')))
        if parsed is None or duplicate_keys:
            raw_representations += [(location, key, field) for _, _, text in decoded_strings
                                    for location, key, field in representation_fields(text)]
        member_names = [key for _, _, body in documents for key in document_keys(body)]
        for entry in entries:
            last_progress = _progress('scan', completed, started, last_progress)
            key, value = entry['kind'], entry['value']
            needle = value.encode()
            exempt = {rule['pointer'] for rule in item.get('exceptions', []) if rule['sha256']==entry['sha256']} if not duplicate_keys else set()
            locations = []
            if parsed is not None and not duplicate_keys:
                for pointer, field_key, field in fields:
                    if not isinstance(field, str):
                        continue
                    found = value in credential_header_values(field_key, field) if entry['match']=='sensitive_json' else value in field
                    found = found or any((value in credential_header_values(name, decoded) if entry['match']=='sensitive_json' else value in name or value in decoded)
                                         for _, name, decoded in field_representations.get(pointer, []))
                    if found and not (pointer in exempt and field == value):
                        locations.append(pointer)
                if entry['match']=='literal' and any(value in name for name in member_names):
                    locations.append('<json-member-name>')
            elif entry['match']=='literal' and (needle in content or any(value in field for _, _, field in decoded_strings)):
                locations.append('<duplicate-json-key>' if duplicate_keys else '<raw-body>')
            elif entry['match']=='sensitive_json':
                if value in credential_values:
                    locations.append('<duplicate-json-key>' if duplicate_keys else '<credential-json-field>')
                for number, line in enumerate(content.splitlines(), 1):
                    header = re.match(r'^([A-Za-z0-9_-]+):[ \t]*(.*)$', line.decode('utf-8', errors='replace'))
                    if header and value in credential_header_values(header[1], header[2]):
                        locations.append('<credential-header-line:'+str(number)+'>')
            if (parsed is None or duplicate_keys) and not locations:
                for location, name, decoded in raw_representations:
                    if (value in credential_header_values(name, decoded) if entry['match']=='sensitive_json' else value in name or value in decoded):
                        locations.append('<'+location+'>')
            for index,(name,header) in enumerate(item.get('headers',[])):
                cleaned = header
                for rule in item.get('header_exceptions',[]):
                    if rule['index']==index and rule['value']==value and name.lower()=='set-cookie':
                        cleaned = cleaned.replace('city311_session='+value, 'city311_session=<SESSION_TRANSPORT>', 1)
                if (value in cleaned if entry['match']=='literal' else value in credential_header_values(name,cleaned)):
                    locations.append('<header:'+str(index)+'>')
            for location in sorted(set(locations)):
                for private in entries:
                    if private['match']=='literal':location = location.replace(private['value'], '<REDACTED>')
                offset = content.find(needle)
                if offset < 0:
                    start = next((start for start, _, field in decoded_strings if value in field), 0)
                    offset = len(content.decode('utf-8', errors='replace')[:start].encode('utf-8'))
                hits.append({'source':item['source'], 'file':str(path.relative_to(evidence)) if path.is_relative_to(evidence) else path.name,
                             'case_id':item.get('case_id'), 'line':content[:offset].count(b'\n')+1,
                             'location':location, 'secret_kind':key, 'sentinel_sha256':entry['sha256']})
        completed += 1
        last_progress = _progress('scan', completed, started, last_progress)
    _progress('scan_complete', completed, started, last_progress, True)
    return {'schema':'c311-sentinel-scan-v2', 'raw_hit_count':len(hits), 'sentinel_hashes':hashes,
            'scanned_files':len(visited), 'hits':hits,
            'product_hit_count':sum(hit['source'] != 'published_evidence' for hit in hits),
            'evidence_hit_count':sum(hit['source'] == 'published_evidence' for hit in hits),
            'dynamic_secret_count':len(dynamic),
            'boundary':'explicit product outputs and published evidence; fixture inputs and public pagination cursors excluded; one-time issuance exceptions bind exact response JSON pointers; JSON/Prometheus strings, standard form encoding and RFC4180 CSV are observed; short/repeated test values match only explicit credential fields, columns or headers'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', type=Path, required=True)
    parser.add_argument('--secrets', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--redact-evidence', action='store_true')
    parser.add_argument('--registry', type=Path)
    args = parser.parse_args()
    registry = args.registry or args.secrets.parent/'dynamic-secrets'
    result = scan([json.loads(line) for line in args.index.read_text().splitlines() if line],
                  json.loads(args.secrets.read_text()), args.evidence, registry)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    if args.redact_evidence:
        started = time.monotonic()
        last_progress = _progress('redaction_start', 0, started, started, True)
        completed = 0
        secrets = json.loads(args.secrets.read_text())
        for path in args.evidence.rglob('*'):
            if not path.is_file():
                continue
            last_progress = _progress('redaction', completed, started, last_progress)
            original = path.read_bytes()
            entries=[{'value':value,'match':match_mode(value)} for value in secrets.values() if value]+load_registry(registry)
            try:
                cleaned = redact_entries(original.decode('utf-8'),entries).encode('utf-8')
            except UnicodeDecodeError:
                cleaned=original
                for item in entries:
                    if item['match']=='literal':cleaned=cleaned.replace(item['value'].encode(),b'<REDACTED_RUNTIME_SECRET>')
            if original != cleaned:
                path.write_bytes(cleaned)
            completed += 1
        _progress('redaction_complete', completed, started, last_progress, True)

if __name__ == '__main__': main()
