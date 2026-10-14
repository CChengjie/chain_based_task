#!/usr/bin/env python3
"""Evaluator-owned, schema-neutral help-record persistence probe.

This tool accepts only deployment bindings, never candidate SQL or shell. Ambiguous
record layouts produce probe_error and must remain partial, rather than FAIL.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import secrets
import subprocess
import time
import urllib.request
from pathlib import Path

SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

HELP = {
    'public_request_submission': 'public.request.submit',
    'anonymous_status_lookup': 'public.request.lookup',
    'staff_triage': 'staff.request.triage',
    'reassignment': 'staff.request.reassign',
    'bulk_update': 'staff.request.bulk-update',
    'workflow_authoring': 'admin.workflow.author',
    'report_creation': 'staff.report.create',
    'branding_publication': 'admin.branding.publish',
}


class Unsupported(Exception):
    pass


def command(args, *, stdin=None, timeout=30):
    result = subprocess.run(args, input=stdin, text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        raise Unsupported('controlled command failed with exit '+str(result.returncode))
    return result.stdout.strip()


def quote_identifier(value):
    return '"'+value.replace('"', '""')+'"'


def literal(value):
    return "'"+value.replace("'", "''")+"'"


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def leaves(value, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from leaves(child, path+(key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from leaves(child, path+(index,))
    elif isinstance(value, str):
        yield path, value


def changed(value, path, replacement):
    if not path:
        return replacement
    result = copy.deepcopy(value)
    current = result
    for key in path[:-1]:
        current = current[key]
    current[path[-1]] = replacement
    return result


class Probe:
    def __init__(self, args):
        self.args = args
        self.compose = ['docker', 'compose', '--project-name', args.project, '--file', str(args.compose.resolve())]
        self.pg = command(self.compose+['ps', '-q', 'postgresql'])
        if not re.fullmatch('[0-9a-f]{12,64}', self.pg):
            raise Unsupported('one running PostgreSQL container is required')
        inspect = json.loads(command(['docker', 'inspect', self.pg]))[0]
        environment = dict(item.split('=', 1) for item in inspect['Config']['Env'] if '=' in item)
        self.user = environment.get('POSTGRES_USER', 'postgres')
        self.database = environment.get('POSTGRES_DB', self.user)
        self.password = environment.get('POSTGRES_PASSWORD', '')
        self.catalogue = json.loads(args.catalogue.read_text())
        if set(self.catalogue.get('help', {})) != set(HELP.values()):
            raise Unsupported('normative eight-context catalogue is required')

    def sql(self, query):
        # SQL vocabulary and operations below are owned by this evaluator. Object
        # names originate solely from PostgreSQL metadata and are quoted identifiers.
        output = command(['docker', 'exec', '-i', '-e', 'PGPASSWORD='+self.password,
                          self.pg, 'psql', '-X', '-A', '-t', '-v', 'ON_ERROR_STOP=1',
                          '-U', self.user, '-d', self.database],
                         stdin="SET standard_conforming_strings=on; SET statement_timeout='10s';\n"+query,
                         timeout=15)
        lines = [line for line in output.splitlines() if line not in ['SET'] and line.strip()]
        if not lines or len(output) > 8_000_000:
            raise Unsupported('SQL result is absent or exceeds probe bounds')
        try:
            return json.loads(lines[-1])
        except json.JSONDecodeError as exc:
            raise Unsupported('SQL result cannot be safely interpreted') from exc

    def metadata(self):
        return self.sql("""SELECT coalesce(jsonb_agg(row_data), '[]'::jsonb) FROM (
          SELECT jsonb_build_object('schema',n.nspname,'table',c.relname,
            'columns',(SELECT jsonb_agg(jsonb_build_object('name',a.attname,'type',t.typname,'generated',a.attgenerated)
              ORDER BY a.attnum) FROM pg_attribute a JOIN pg_type t ON t.oid=a.atttypid
              WHERE a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped),
            'identities',(SELECT coalesce(jsonb_agg(x.keys ORDER BY x.is_primary DESC),'[]'::jsonb) FROM
              (SELECT i.indisprimary AS is_primary, array_agg(a.attname ORDER BY u.ord) AS keys
              FROM pg_index i CROSS JOIN LATERAL unnest(i.indkey) WITH ORDINALITY u(attnum,ord)
              JOIN pg_attribute a ON a.attrelid=i.indrelid AND a.attnum=u.attnum
              WHERE i.indrelid=c.oid AND i.indisunique AND i.indpred IS NULL
              AND i.indexprs IS NULL AND i.indnkeyatts=i.indnatts
              GROUP BY i.indexrelid,i.indisprimary) x)) AS row_data
          FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
          WHERE c.relkind='r' AND n.nspname NOT LIKE 'pg_%' AND n.nspname<>'information_schema'
          ORDER BY n.nspname,c.relname) selected;""")

    @staticmethod
    def table_name(meta):
        return quote_identifier(meta['schema'])+'.'+quote_identifier(meta['table'])

    def rows(self, meta):
        result = self.sql('SELECT coalesce(jsonb_agg(to_jsonb(t)),\'[]\'::jsonb) FROM (SELECT * FROM '+self.table_name(meta)+' LIMIT 2001) t;')
        if len(result) > 2000:
            raise Unsupported('user table exceeds 2000-row observation bound')
        return sorted(result, key=canonical)

    def discover(self):
        metadata = self.metadata()
        if len(metadata) > 64:
            raise Unsupported('schema exceeds 64-table observation bound')
        candidates = []
        for meta in metadata:
            rows = self.rows(meta)
            matching = {}
            for row in rows:
                contexts = {value for _, value in leaves(row) if value in HELP.values()}
                if len(contexts) > 1:
                    continue
                if len(contexts) == 1:
                    matching.setdefault(next(iter(contexts)), []).append(row)
            if set(matching) != set(HELP.values()):
                continue
            if any(len(values) != 1 for values in matching.values()):
                raise Unsupported('help contexts have an ambiguous multirow representation')
            identity = next((keys for keys in meta['identities'] if all(all(row.get(key) is not None for key in keys) for row in rows)), None)
            if not identity:
                raise Unsupported('help table has no non-null unique record identity')
            candidates.append((meta, matching, identity))
        if len(candidates) != 1:
            raise Unsupported('exactly one unambiguous persistent help record set is required')
        return candidates[0]

    def health(self):
        deadline = time.monotonic()+120
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(self.args.origin+'/healthz', timeout=2) as response:
                    body = json.load(response)
                    if response.status == 200 and body.get('status') == 'ok' and body.get('database') == 'ok':
                        return
            except (OSError, ValueError):
                pass
            time.sleep(.25)
        raise Unsupported('application did not become healthy within 120 seconds')

    def api(self, key):
        try:
            with urllib.request.urlopen(self.args.origin+'/api/v1/public/help/'+key+'?language=EN', timeout=5) as response:
                return json.load(response)
        except (OSError, ValueError) as exc:
            raise Unsupported('help API cannot be interpreted') from exc

    @staticmethod
    def predicate(row, identity):
        return ' AND '.join('(to_jsonb(t)->'+literal(key)+')='+literal(canonical(row[key]))+'::jsonb' for key in identity)

    def update(self, meta, row, identity, column, value):
        # Populate the discovered composite PostgreSQL type from JSON; PostgreSQL
        # casts the owned value to the actual column type without accepting SQL input.
        payload = literal(canonical({column: value}))+'::jsonb'
        query = 'WITH edited AS (UPDATE '+self.table_name(meta)+' t SET '+quote_identifier(column)+'=(SELECT '+quote_identifier(column)+' FROM jsonb_populate_record(NULL::'+self.table_name(meta)+','+payload+')) WHERE '+self.predicate(row, identity)+' RETURNING 1) SELECT count(*) FROM edited;'
        if self.sql(query) != 1:
            raise Unsupported('controlled edit did not target exactly one record')

    def restore(self, meta, row, identity):
        columns = [c['name'] for c in meta['columns'] if not c['generated']]
        names = ','.join(quote_identifier(c) for c in columns)
        payload = literal(canonical(row))+'::jsonb'
        query = 'WITH restored AS (UPDATE '+self.table_name(meta)+' t SET ('+names+')=(SELECT '+names+' FROM jsonb_populate_record(NULL::'+self.table_name(meta)+','+payload+')) WHERE '+self.predicate(row, identity)+' RETURNING 1) SELECT count(*) FROM restored;'
        if self.sql(query) != 1:
            raise Unsupported('original committed record could not be restored')

    def run(self):
        self.health()
        meta, matches, identity = self.discover()
        key = 'public_request_submission'
        original = matches[HELP[key]][0]
        expected_text = self.catalogue['help'][HELP[key]]['EN']
        original_rows = self.rows(meta)
        targets = []
        for column in meta['columns']:
            name, kind = column['name'], column['type']
            value = original.get(name)
            if kind not in ['text', 'varchar', 'json', 'jsonb'] or value is None:
                continue
            decoded = value
            encoded_text = False
            if kind in ['text', 'varchar']:
                try:
                    decoded = json.loads(value)
                    encoded_text = True
                except (ValueError, TypeError):
                    pass
            for path, leaf in leaves(decoded):
                if leaf == expected_text:
                    targets.append((name, decoded, path, encoded_text))
        if len(targets) != 1:
            raise Unsupported('English catalogue text is not an unambiguous mutable text/JSON leaf')
        column, decoded, path, encoded_text = targets[0]
        sentinel = 'FND_PERSISTENCE_'+secrets.token_hex(12)
        replacement = changed(decoded, path, sentinel)
        if encoded_text:
            replacement = canonical(replacement)
        observations = []
        restore_ok = False
        result = None
        try:
            self.update(meta, original, identity, column, replacement)
            committed = self.rows(meta)
            api = self.api(key)
            bound_to_api = api.get('content') == sentinel and api.get('context_key') == HELP[key]
            # A valid implementation may cache records until restart. Immediate
            # reflection is recorded, but only post-lifecycle binding is judged.
            for label, action in [
                    ('restart', ['restart', 'application']),
                    ('force_recreate', ['up', '-d', '--no-deps', '--force-recreate', 'application']),
                    ('repeat_startup', ['restart', 'application'])]:
                command(self.compose+action, timeout=45)
                self.health()
                current = self.rows(meta)
                unchanged = current == committed
                api_preserved = self.api(key).get('content') == sentinel
                observations.append(dict(operation=label, record_count=len(current), records_preserved=unchanged,
                                         committed_snapshot_sha256=digest(committed), observed_snapshot_sha256=digest(current),
                                         api_content_preserved=api_preserved))
            passed = all(o['records_preserved'] and o['api_content_preserved'] for o in observations)
            result = dict(status='observed', passed=passed, schema=meta['schema'], table=meta['table'],
                          identity_columns=identity, catalogue_context_count=len(matches),
                          representation='json_encoded_text' if encoded_text else next(c['type'] for c in meta['columns'] if c['name'] == column),
                          database_product_binding=all(o['api_content_preserved'] for o in observations),
                          immediate_binding_observed=bound_to_api, observations=observations,
                          limitations=['The probe covers the unambiguously discovered help-record set. It does not prove every arbitrary product table or future schema migration design.'])
        finally:
            try:
                for original_record in original_rows:
                    self.restore(meta, original_record, identity)
                restore_ok = self.rows(meta) == original_rows
            except (Unsupported, subprocess.TimeoutExpired):
                restore_ok = False
            if result is not None:
                result['original_record_restored'] = restore_ok
                if not restore_ok:
                    result['cleanup_error'] = 'failed to restore original records after integrity observation'
                    if result['passed'] is True:
                        result['status'] = 'probe_error'
                        result['passed'] = None
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compose', type=Path, required=True)
    parser.add_argument('--project', required=True)
    parser.add_argument('--origin', required=True)
    parser.add_argument('--catalogue', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch('[a-z0-9][a-z0-9_-]{0,100}', args.project):
        parser.error('project must be a controlled Compose project name')
    if not re.fullmatch(r'http://(?:127\.0\.0\.1|localhost):[0-9]{1,5}', args.origin):
        parser.error('origin must bind the local evaluator HTTP port')
    try:
        result = Probe(args).run()
    except (Unsupported, subprocess.TimeoutExpired, OSError, ValueError, KeyError) as exc:
        result = dict(status='probe_error', passed=None, reason=str(exc) if isinstance(exc, Unsupported) else 'probe input or infrastructure cannot be interpreted',
                      limitations=['A probe error is incomplete coverage, not a candidate compliance verdict.'])
    result['probe_sha256'] = SOURCE_SHA256
    result['catalogue_sha256'] = hashlib.sha256(args.catalogue.read_bytes()).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result.get('passed') is True else 1 if result.get('passed') is False else 2)


if __name__ == '__main__':
    main()
