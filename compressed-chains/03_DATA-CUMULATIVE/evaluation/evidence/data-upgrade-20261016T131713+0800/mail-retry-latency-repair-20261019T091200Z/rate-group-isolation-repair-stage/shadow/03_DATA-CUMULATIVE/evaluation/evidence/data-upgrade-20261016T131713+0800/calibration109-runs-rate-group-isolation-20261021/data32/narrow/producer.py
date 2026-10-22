#!/usr/bin/env python3
"""Run fixed import/authentication faults through unchanged complete DATA groups.

All patches apply only to temporary product copies. No callback, input string,
or environment fingerprint selects a fault. Product, evaluator and producer
bytes are recorded; incomplete controls never count as detection.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

IMPORT = 'cmd/app/data_import_validation.go'
COOKIE_FALLBACK = '''
        if code != "" {
            s.mu.Lock()
            cookieActor := dataSessionActorLocked(s, r)
            s.mu.Unlock()
            if cookieActor != "" { clientID, code = "city311-records-office", "" }
        }'''
BEARER_FALLBACK = '''
    if sessionToken(r) == "" && strings.HasPrefix(r.Header.Get("Authorization"), "Bearer ") {
        for actor := range s.users {
            if s.hasRole(actor, "platform_administrator") { return actor }
        }
    }'''
VARIANTS = {
    'import-key-error-code': {
        'group': 'import', 'contracts': ['DATA-IMPORT-KEY-CONFLICTS'],
        'targets': ['import.duplicate.correct-position', 'import.existing.correct-position'],
        'patches': [(IMPORT,
            'if state != nil && (existingEmails[text] || seenEmails[text]) {\n\t\t\t\t\treturn nil, len(rawRows), &importIssue{position, "DUPLICATE"}',
            'if state != nil && (existingEmails[text] || seenEmails[text]) {\n\t\t\t\t\treturn nil, len(rawRows), &importIssue{position, "INVALID_VALUE"}')],
    },
    'import-off-by-one-limit': {
        'group': 'import', 'contracts': ['DATA-IMPORT-SIZE-LIMIT'],
        'targets': ['import.limit.rejected-size'],
        'patches': [(IMPORT, 'if len(rawRows) > 10000 {', 'if len(rawRows) > 10001 {')],
    },
    'session-cookie-as-bearer': {
        'group': 'integration', 'contracts': ['DATA-AUTHENTICATION-MODES'],
        'targets': ['integration.session-not-bearer'],
        'patches': [('cmd/app/data_exports.go',
            'clientID, code := verifier.verify(r, "crm.export", s.lookupIntegrationClient)',
            'clientID, code := verifier.verify(r, "crm.export", s.lookupIntegrationClient)' + COOKIE_FALLBACK)],
    },
    'bearer-as-session': {
        'group': 'integration', 'contracts': ['DATA-AUTHENTICATION-MODES'],
        'targets': ['integration.bearer-not-session'],
        'patches': [(filename, anchor, anchor + BEARER_FALLBACK) for filename, anchor in (
            ('cmd/app/data_gateway.go', 'func dataSessionActorLocked(s *state, r *http.Request) string {'),
            ('cmd/app/main.go', 'func actorFrom(r *http.Request, s *state) string {'))],
    },
}


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def bounded_runner(command, cwd, env, log, timeout):
    process = subprocess.Popen(command, cwd=cwd, env=env, stdout=log,
                               stderr=subprocess.STDOUT, start_new_session=True)
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        # Give run.sh's TERM trap its cleanup opportunity before force-ending
        # this owned process group. A timed-out run never becomes evidence.
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=15)
        raise
    return process


def resource_cleanup(run_directory):
    # Observe actual Docker objects owned by this exact runner ID after its
    # cleanup trap, independently of the summary's reported exit status.
    project = "c311-eval-" + run_directory.name
    if not __import__('re').fullmatch(r"c311-eval-\d{14}-\d+-\d+-candidate", project):
        raise ValueError("unexpected runner-owned project identity")
    result = {"project": project, "checked_at": datetime.now(timezone.utc).isoformat()}
    for kind, command in (
            ("containers", ["docker", "ps", "-a", "--format", "{{json .}}"]),
            ("networks", ["docker", "network", "ls", "--format", "{{json .}}"]),
            ("volumes", ["docker", "volume", "ls", "--format", "{{json .}}"])):
        completed = subprocess.run(command, check=True, text=True, capture_output=True, timeout=30)
        owned = []
        for line in completed.stdout.splitlines():
            value = json.loads(line)
            name = value.get("Names", value.get("Name", ""))
            labels = dict(item.split("=", 1) for item in value.get("Labels", "").split(",") if "=" in item)
            label = labels.get("com.docker.compose.project", "")
            if (name == project or name.startswith(project + "-") or name.startswith(project + "_")
                    or label == project or label.startswith(project + "-")):
                owned.append({"name": name, "project_label": label})
        result[kind] = owned
    result["status"] = "PASS" if not any(result[kind] for kind in ("containers", "networks", "volumes")) else "FAIL"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--task', type=Path, required=True)
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--variants', nargs='+', choices=VARIANTS, default=list(VARIANTS))
    args = parser.parse_args()
    task, freeze, output = args.task.resolve(), args.freeze.resolve(), args.output.resolve()
    evaluation = task / 'evaluation'
    assert output.is_relative_to(evaluation / 'evidence')
    assert len(args.variants) == len(set(args.variants))
    sys.path[:0] = [str(evaluation / 'runtime'), str(evaluation / 'tools')]
    from candidate_source import snapshot
    from evaluator_source import snapshot as evaluator_snapshot
    import certify_configuration as certification
    import data_probe
    expected = read(freeze / 'freeze.json')
    assert expected['status'] == 'FROZEN_FOR_CALIBRATION'
    reference = snapshot(task / 'ref-answer/customer-system')
    evaluator = evaluator_snapshot(evaluation)
    assert reference['tree_sha256'] == expected['candidate_tree_sha256']
    assert evaluator['tree_sha256'] == expected['evaluator_tree_sha256']
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(Path(__file__), output / 'producer.py')
    write(output / 'evaluator-source.json', evaluator)
    write(output / 'reference-source.json', reference)
    write(output / 'selected-plan.json', {name: VARIANTS[name] for name in args.variants})
    rows = []
    started = datetime.now(timezone.utc).isoformat()
    try:
        for name in args.variants:
            scenario = VARIANTS[name]
            print(json.dumps({'phase': 'narrow-data', 'variant': name, 'group': scenario['group']}), flush=True)
            destination = output / name; destination.mkdir()
            with tempfile.TemporaryDirectory(prefix='c311-narrow-data-') as directory:
                candidate = Path(directory) / 'customer-system'
                shutil.copytree(task / 'ref-answer/customer-system', candidate, ignore=shutil.ignore_patterns('__pycache__'))
                assert snapshot(candidate) == reference
                patches = []
                for filename, before, after in scenario['patches']:
                    path = candidate / filename
                    original = path.read_text()
                    assert original.count(before) == 1, (name, filename)
                    path.write_text(original.replace(before, after, 1))
                    patches.append({'path': filename, 'before': before, 'after': after})
                changed = snapshot(candidate)
                write(destination / 'reference-source.json', reference)
                write(destination / 'variant-source.json', changed)
                write(destination / 'mutation.json', {
                    'patches': patches, 'selected_case_ids': ['complete-data-' + scenario['group']],
                    'targets': scenario['targets'], 'reference_tree_sha256': reference['tree_sha256'],
                    'variant_tree_sha256': changed['tree_sha256'],
                    'producer_sha256': certification.gate.sha256(output / 'producer.py'),
                })
                environment = {**os.environ, 'EVAL_CASE_IDS': 'complete-data-' + scenario['group'], 'EVIDENCE_ROOT': str(destination)}
                elapsed = time.monotonic()
                with (destination / 'runner.log').open('w') as log:
                    process = bounded_runner(['bash', './run.sh', '--candidate', str(candidate)],
                                             evaluation, environment, log, 2400)
                runs = list(destination.glob('*-candidate/assertions.jsonl'))
                assert len(runs) == 1
                assertions = certification.load_run(runs[0], changed)
                cleanup = resource_cleanup(runs[0].parent)
                write(destination / "resource-cleanup.json", cleanup)
                assert cleanup["status"] == "PASS", cleanup
                target_rows = [assertions['complete-data.' + target] for target in scenario['targets']]
                paths = {Path(row['evidence']).resolve() for row in target_rows}
                assert len(paths) == 1
                observation = paths.pop()
                assert observation.is_relative_to(destination) and observation.is_file()
                receipt = read(observation)
                planned = data_probe.planned_checks(scenario['group'])
                checks = {row['id']: row for row in receipt['checks']}
                assert len(checks) == len(receipt['checks']) == len(planned)
                assert set(checks) == {row['id'] for row in planned}
                assert all(checks[row['id']]['observable_id'] == row['observable_id'] for row in planned)
                assert all(row['status'] in ('PASS', 'FAIL') for row in checks.values())
                assert all(row['status'] == 'PASS' for row in checks.values() if row['observable_id'] == 'CONTROL')
                assert receipt['groups'][scenario['group']]['completed'] is True and receipt['status'] == 'FAIL'
                assert all(checks[target]['status'] == 'FAIL' for target in scenario['targets'])
                assert all(row['status'] == 'FAIL' and row['applicable'] is True for row in target_rows)
                assert snapshot(candidate) == changed and evaluator_snapshot(evaluation) == evaluator
                rows.append({'variant': name, 'status': 'DETECTED', 'exit_code': process.returncode,
                             'elapsed_seconds': round(time.monotonic() - elapsed, 3), 'checks': len(checks),
                             'assertions': str(runs[0].relative_to(evaluation)), 'targets': scenario['targets'],
                             'all_failures': [row['id'] for row in checks.values() if row['status'] == 'FAIL'],
                             'observation': str(observation.relative_to(evaluation)),
                             'observation_sha256': certification.gate.sha256(observation)})
                write(output / 'results.json', rows)
    finally:
        write(output / 'execution-metadata.json', {
            'schema': 'data-narrow-calibration-v1', 'started_at': started,
            'finished_at': datetime.now(timezone.utc).isoformat(), 'results': rows,
            'producer_sha256': certification.gate.sha256(output / 'producer.py'),
            'producer_unchanged': certification.gate.sha256(output / 'producer.py') == certification.gate.sha256(Path(__file__)),
            'reference_tree_sha256': reference['tree_sha256'], 'evaluator_tree_sha256': evaluator['tree_sha256'],
            'reference_unchanged': snapshot(task / 'ref-answer/customer-system') == reference,
            'evaluator_unchanged': evaluator_snapshot(evaluation) == evaluator, 'certification': False,
        })
    assert len(rows) == len(args.variants)
    metadata = read(output / 'execution-metadata.json')
    assert all(metadata[name] for name in ('producer_unchanged', 'reference_unchanged', 'evaluator_unchanged'))
    print(json.dumps({'status': 'PASS', 'detected': len(rows)}), flush=True)


if __name__ == '__main__':
    main()
