#!/usr/bin/env python3
"""Run two serial, complete evaluations of one immutable certified projection.

This evidence-side controller does not alter candidate code, case selection,
product clocks or evaluator time limits. A failed attempt stops the sequence.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def load_verifier():
    path = Path(__file__).resolve().parent / 'next-freeze-rerun-preparation/product-45/control.py'
    spec = importlib.util.spec_from_file_location('calibration_freeze_verifier', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verified_binding(verifier, task, freeze, final_decision, final_decision_sha256):
    binding = verifier.verify(task, freeze, mode='final-decision',
                              final_decision=final_decision,
                              final_decision_sha256=final_decision_sha256)
    own_path = Path(__file__).resolve()
    own_name = str(own_path.relative_to(task / 'evaluation'))
    if binding['artifact_producers'].get(own_name) != hashlib.sha256(own_path.read_bytes()).hexdigest():
        raise ValueError('formal controller is missing from frozen artifact producers')
    return binding


def declared_assertions(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == 'assertions':
                yield from (row['id'] for row in child)
            else:
                yield from declared_assertions(child)
    elif isinstance(value, list):
        for child in value:
            yield from declared_assertions(child)


def audit_inventory(summary, summary_path, expected_assertions, source, evaluator):
    """Independently reject a scored report with missing or mismatched rows."""
    rows = summary.get('cases', [])
    errors = []
    ids = [row.get('assertion_id') for row in rows]
    if len(ids) != len(set(ids)) or set(ids) != expected_assertions:
        errors.append('summary assertion inventory is incomplete or duplicated')
    raw_path = summary_path.parent / 'assertions.jsonl'
    if not raw_path.is_file():
        errors.append('raw assertion receipt is missing')
    else:
        raw = raw_path.read_bytes()
        raw_rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
        outcomes = [{key: row.get(key) for key in ('assertion_id', 'scope', 'status', 'applicable')}
                    for row in sorted(raw_rows, key=lambda row: row['assertion_id'])]
        outcome_bytes = (json.dumps(outcomes, separators=(',', ':'), ensure_ascii=False) + '\n').encode()
        if hashlib.sha256(outcome_bytes).hexdigest() != summary.get('assertions_sha256'):
            errors.append('canonical assertion outcome hash differs from summary')
        if raw_rows != rows:
            errors.append('raw assertion rows differ from summary')
    if any(row.get('applicable') is not True or row.get('status') != 'PASS' for row in rows):
        errors.append('a declared assertion did not execute and pass')
    if (summary.get('applicable_assertions') != len(expected_assertions)
            or summary.get('passed_assertions') != len(expected_assertions)
            or summary.get('failed_assertions') != 0):
        errors.append('summary assertion counts disagree with the complete inventory')
    for key, expected in [('candidate', source), ('evaluator', evaluator)]:
        manifest_path = summary_path.parent / (key + '-source.json')
        if (not manifest_path.is_file() or json.loads(manifest_path.read_text()) != expected
                or summary.get(key + '_source_sha256') != hashlib.sha256(manifest_path.read_bytes()).hexdigest()
                or summary.get(key + '_source_unchanged') is not True):
            errors.append(key + ' source binding is missing or changed')
    if summary.get('execution_scope') == 'diagnostic_subset' or summary.get('full_evidence') is False:
        errors.append('diagnostic subset cannot be formal complete evidence')
    return {'status': 'PASS' if not errors else 'FAIL',
            'expected_assertions': len(expected_assertions), 'actual_assertions': len(rows),
            'errors': errors}


def validate_startup_rejection(value):
    """Validate observation receipt shape, separately from live resource absence."""
    complete = value.get('status') == 'COMPLETE'
    if (value.get('status') not in ('COMPLETE', 'ERROR') or type(value.get('complete')) is not bool
            or value['complete'] is not complete
            or (not complete and (not isinstance(value.get('error'), str) or not value['error'].strip()))):
        raise ValueError('startup rejection outcome is malformed')
    booleans = ('listener_open', 'product_observed', 'all_threads_attached_before_exec', 'exec_observed',
                'unattributed_tcp_observed', 'http_response_observed', 'timed_out')
    for key in booleans:
        if (complete or key in value) and type(value.get(key)) is not bool:
            raise ValueError('startup rejection boolean is malformed')
    for key in ('elapsed_seconds', 'process_exit_code', 'observer_exit_code'):
        if (complete or key in value) and (type(value.get(key)) is not int or value[key] < (-1 if key == 'process_exit_code' else 0)):
            raise ValueError('startup rejection process observation is malformed')
    if complete or 'process_state' in value:
        if value.get('process_state') not in ('not_observed', 'exited', 'dead', 'timeout'):
            raise ValueError('startup rejection process state is malformed')
    if complete or 'helper_cleanup' in value:
        if value.get('helper_cleanup') not in ('PASS', 'ERROR', 'NOT_STARTED'):
            raise ValueError('startup rejection cleanup receipt is malformed')
    if complete or 'target' in value:
        target = value.get('target')
        if not isinstance(target, dict) or not isinstance(target.get('id'), str) or not re.fullmatch(r'[a-f0-9]{64}', target['id']):
            raise ValueError('startup rejection target identity is malformed')
        if complete and (type(target.get('pid')) is not int or target['pid'] <= 1
                         or not isinstance(target.get('started_at'), str) or not target['started_at']):
            raise ValueError('startup rejection completed target identity is missing')
    if complete or 'raw_trace_sha256' in value:
        if not isinstance(value.get('raw_trace_sha256'), str) or not re.fullmatch(r'[a-f0-9]{64}', value['raw_trace_sha256']):
            raise ValueError('startup rejection trace binding is malformed')
    for key in ('tcp_listens', 'trace_events', 'helper_events'):
        if (complete or key in value) and (not isinstance(value.get(key), list) or any(not isinstance(row, dict) for row in value[key])):
            raise ValueError('startup rejection event inventory is malformed')
    if complete and (value.get('error') or value['helper_cleanup'] != 'PASS' or value['observer_exit_code'] != 0
                     or any(value[key] is not True for key in ('product_observed', 'all_threads_attached_before_exec', 'exec_observed'))
                     or not 0 <= value['process_exit_code'] <= 255
                     or value['process_state'] not in ('exited', 'dead', 'timeout')
                     or value['timed_out'] != (value['process_state'] == 'timeout')
                     or not value['trace_events'] or not value['helper_events']
                     or value['helper_events'][-1].get('phase') != 'trace_closed'
                     or value['helper_events'][-1].get('returncode') != 0):
        raise ValueError('startup rejection completion receipt is inconsistent')


def receipt_helpers(run_directory):
    """Read exact namespace-helper names from this run's evaluator receipts."""
    requests = Path(run_directory) / 'requests'
    names, receipts, errors = set(), [], []
    if not requests.is_dir() or requests.is_symlink():
        return names, receipts, ['run request receipts are missing or not a directory']
    paths = sorted(set(requests.glob('startup-listener*.json')) | set(requests.glob('sys-probe-*.json')))
    for path in paths:
        record = {'path': str(path.relative_to(run_directory)), 'helpers': []}
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError('receipt is not a regular file')
            raw = path.read_bytes()
            record['sha256'] = hashlib.sha256(raw).hexdigest()
            value = json.loads(raw)
            if not isinstance(value, dict):
                raise ValueError('receipt is not an object')
            found = []
            if path.name.startswith('startup-listener'):
                if value.get('schema') == 'startup-rejection-v1':
                    validate_startup_rejection(value)
                    # These exact-name helpers use the already audited owned
                    # project prefix; there is no random namespace-helper name.
                    record.update(observation_status=value['status'], observation_complete=value['complete'])
                elif value.get('schema') == 'sys-startup-listener-v1':
                    found.append(value['helper'])
                elif (value.get('schema') is not None or value.get('listener_observed') is not True
                      or type(value.get('http_status')) is not int
                      or type(value.get('elapsed_seconds')) is not int or 'helper' in value):
                    raise ValueError('unrecognized startup listener receipt')
            elif value.get('schema') == 'sys-foundation-probe-v1':
                observations = value.get('observations')
                if not isinstance(observations, list) or any(not isinstance(row, dict) for row in observations):
                    raise ValueError('foundation observations are malformed')
                for row in observations:
                    if 'listener_namespace' in row:
                        found.append(row['listener_namespace']['helper'])
            elif not isinstance(value.get('schema'), str):
                raise ValueError('probe schema is missing')
            for name in found:
                if not isinstance(name, str) or not re.fullmatch(r'(?:c311-startup-observer-|sys-shutdown-observer-)[a-f0-9]{32}', name):
                    raise ValueError('invalid namespace helper name')
            record['helpers'] = sorted(set(found))
            names.update(found)
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(record['path'] + ': ' + type(error).__name__)
        receipts.append(record)
    return names, receipts, errors


def audit_resources(summary, run_directory):
    run_id = summary.get('run_id', '')
    if not re.fullmatch(r'\d+-\d+-\d+', run_id):
        return {'status': 'FAIL', 'errors': ['invalid evaluator run identity']}
    project = 'c311-eval-' + run_id + '-candidate'
    resources, errors = {}, []
    for owner in (project, project + '-city'):
        resources[owner] = {}
        for kind, command in [('containers', ['ps', '-aq']), ('networks', ['network', 'ls', '-q']),
                              ('volumes', ['volume', 'ls', '-q'])]:
            result = subprocess.run(['docker', *command, '--filter', 'label=com.docker.compose.project=' + owner],
                                    capture_output=True, text=True, timeout=30)
            resources[owner][kind] = result.stdout.splitlines()
            if result.returncode or result.stdout.strip():
                errors.append('owned resource remains or inventory failed: ' + owner + '/' + kind)
    for name, command in [
            ('owned_helpers', ['ps', '-aq', '--filter', 'name=^/' + project + '-']),
            ('city_network', ['network', 'ls', '--filter', 'name=^' + project + '-city$', '--format', '{{.Name}}'])]:
        result = subprocess.run(['docker', *command], capture_output=True, text=True, timeout=30)
        resources[name] = result.stdout.splitlines()
        if result.returncode or result.stdout.strip():
            errors.append('owned ' + name + ' remains or inventory failed')
    helpers, receipts, receipt_errors = receipt_helpers(run_directory)
    errors.extend(receipt_errors)
    resources['receipt_helpers'] = {}
    for helper in sorted(helpers):
        try:
            result = subprocess.run(['docker', 'ps', '-aq', '--filter', 'name=^/' + helper + '$'],
                                    capture_output=True, text=True, timeout=30)
            resources['receipt_helpers'][helper] = result.stdout.splitlines()
            if result.returncode or result.stdout.strip():
                errors.append('receipt helper remains or inventory failed: ' + helper)
        except (OSError, subprocess.SubprocessError) as error:
            errors.append('receipt helper inventory failed: ' + helper + '/' + type(error).__name__)
    return {'status': 'PASS' if not errors else 'FAIL', 'project': project,
            'resources': resources, 'helper_receipts': receipts, 'errors': errors,
            'boundary': 'Read-only inventory of this run; build cache images and unrelated projects excluded.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation', required=True, type=Path)
    parser.add_argument('--freeze', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    evaluation, freeze, output = map(Path.resolve, (args.evaluation, args.freeze, args.output))
    if not output.is_relative_to(evaluation / 'evidence'):
        parser.error('output must remain inside the evaluation evidence directory')
    sys.path[:0] = [str(evaluation / 'runtime')]
    from candidate_source import snapshot as candidate_snapshot
    from evaluator_source import snapshot as evaluator_snapshot
    candidate = evaluation.parent / 'ref-answer/customer-system'
    source = candidate_snapshot(candidate)
    evaluator = evaluator_snapshot(evaluation)
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    verifier = load_verifier()
    decisions = verifier.final_decision_snapshot(evaluation.parent, freeze)
    output.mkdir(parents=True, exist_ok=False)
    final_decision = output / 'final-decision-source.json'
    write(final_decision, decisions)
    final_decision_sha256 = digest(final_decision)
    binding = verified_binding(verifier, evaluation.parent, freeze, final_decision, final_decision_sha256)
    projection = json.loads((evaluation / 'config/contract-evaluators.json').read_text())
    if not any(node.get('applicability') == 'applicable' and node.get('coverage') == 'active'
               for node in projection['nodes']):
        raise ValueError('formal acceptance requires a reviewed active Contract before launch')
    cases = json.loads((evaluation / 'config/cases.json').read_text())['cases']
    expected_assertions = {'lifecycle.build', 'lifecycle.startup', 'lifecycle.readiness'}
    expected_assertions.update(declared_assertions(cases))

    def unchanged():
        return (candidate_snapshot(candidate) == source
                and evaluator_snapshot(evaluation) == evaluator
                and verified_binding(verifier, evaluation.parent, freeze,
                                     final_decision, final_decision_sha256) == binding)

    write(output / 'source-bindings.json', {'candidate': source, 'evaluator': evaluator,
                                           'certification_projection': decisions,
                                           'complete_freeze_verification': binding,
                                           'final_decision_sha256': final_decision_sha256})
    (output / 'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    environment = {key: value for key, value in os.environ.items()
                   if key not in ('EVAL_CASE_IDS', 'EVAL_CASE_PREFIX', 'EVIDENCE_ROOT')}
    records = []
    for number in (1, 2):
        if not unchanged():
            raise ValueError('frozen candidate, evaluator or certification projection changed')
        folder = output / ('run-' + str(number))
        folder.mkdir()
        env = {**environment, 'EVIDENCE_ROOT': str(folder)}
        record = {'run': number, 'started_at': datetime.now(timezone.utc).isoformat(),
                  'status': 'RUNNING', 'complete_selection': True}
        records.append(record)
        write(output / 'sequence.json', records)
        started = time.monotonic()
        with (folder / 'console.log').open('w') as log:
            validation = subprocess.run(['bash', './run.sh', '--validate-only'],
                                        cwd=evaluation, env=env, stdout=log, stderr=subprocess.STDOUT)
            if validation.returncode:
                record.update(status='VALIDATION_ERROR', exit_code=validation.returncode)
                write(output / 'sequence.json', records)
                return validation.returncode
            process = subprocess.Popen(['bash', './run.sh', '--candidate', str(candidate)],
                                       cwd=evaluation, env=env, stdout=log, stderr=subprocess.STDOUT)
            while process.poll() is None:
                try:
                    process.wait(timeout=45)
                except subprocess.TimeoutExpired:
                    counts = Counter()
                    for assertions in folder.glob('*-candidate/assertions.jsonl'):
                        for line in assertions.read_text().splitlines():
                            try:
                                row = json.loads(line)
                            except json.JSONDecodeError:
                                continue
                            counts[row.get('status', 'UNKNOWN')] += 1
                    print(json.dumps({'run': number, 'state': 'RUNNING',
                                      'elapsed_seconds': round(time.monotonic() - started),
                                      'assertions': dict(counts)}), flush=True)
        summaries = list(folder.glob('*-candidate/summary.json'))
        record.update(exit_code=process.returncode, elapsed_seconds=round(time.monotonic() - started, 3),
                      finished_at=datetime.now(timezone.utc).isoformat(), source_unchanged=unchanged())
        if len(summaries) != 1:
            record['status'] = 'MISSING_UNIQUE_SUMMARY'
        else:
            summary = json.loads(summaries[0].read_text())
            inventory = audit_inventory(summary, summaries[0], expected_assertions, source, evaluator)
            write(folder / 'independent-inventory-audit.json', inventory)
            resources = audit_resources(summary, summaries[0].parent)
            write(folder / 'post-cleanup-inventory.json', resources)
            applicable = [row for row in summary.get('cases', []) if row.get('applicable') is True]
            active = [row for row in summary.get('contracts', [])
                      if row.get('applicability') == 'applicable' and row.get('coverage') == 'active']
            acceptance = (inventory['status'] == 'PASS'
                          and resources['status'] == 'PASS'
                          and summary.get('case_selection', {}).get('complete_inventory') is True
                          and summary.get('score') == 100 and summary.get('assertion_score') == 100
                          and bool(applicable) and all(row.get('status') == 'PASS' for row in applicable)
                          and bool(active) and all(row.get('status') == 'PASS' for row in active)
                          and not summary.get('hard_failures') and not summary.get('error'))
            record.update(status=summary.get('status'), summary=str(summaries[0]),
                          cleanup_status=summary.get('cleanup_status'),
                          full_evidence=summary.get('full_evidence'), acceptance=acceptance,
                          score=summary.get('score'), assertion_score=summary.get('assertion_score'),
                          applicable_assertions=len(applicable), active_contracts=len(active))
            stable = [{'contract_id': row['contract_id'], 'applicability': row['applicability'],
                       'coverage': row['coverage'], 'status': row['status'], 'score': row['score']}
                      for row in summary['contracts']]
            write(folder / 'stable-contract-results.json', stable)
            if number == 2:
                first = json.loads((output / 'run-1/stable-contract-results.json').read_text())
                record['stable_contract_results_match'] = stable == first
                record['acceptance'] = acceptance and stable == first
            (folder / 'summary-copy.json').write_bytes(summaries[0].read_bytes())
        write(output / 'sequence.json', records)
        print(json.dumps(record), flush=True)
        if (record.get('status') != 'PASS' or process.returncode != 0
                or record.get('acceptance') is not True
                or not record['source_unchanged'] or type(record.get('cleanup_status')) is not int
                or record.get('cleanup_status') != 0
                or record.get('full_evidence') is False):
            return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
