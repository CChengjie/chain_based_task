#!/usr/bin/env python3
"""Run only the existing delivery-notes case against three temporary notes faults.

No evaluator, product source, coverage state or historical evidence is modified.
Use completed current-source positive evidence separately when proposing 17.8.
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

BEFORE = 'served_roots: [city311, gateway, documentation]'
VARIANTS = {
    'missing-gateway': 'served_roots: [city311, documentation]',
    'duplicate-gateway': 'served_roots: [city311, gateway, gateway, documentation]',
    'extra-unserved-root': 'served_roots: [city311, gateway, documentation, system]',
}
TARGET = 'delivery.served-roots-declared'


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
    args = parser.parse_args()
    task, freeze, output = args.task.resolve(), args.freeze.resolve(), args.output.resolve()
    evaluation = task / 'evaluation'
    assert output.is_relative_to(evaluation / 'evidence')
    sys.path[:0] = [str(evaluation / 'runtime'), str(evaluation / 'tools')]
    from candidate_source import snapshot
    from evaluator_source import snapshot as evaluator_snapshot
    import certify_configuration as certification
    expected = read(freeze / 'freeze.json')
    assert expected['status'] == 'FROZEN_FOR_CALIBRATION'
    reference = snapshot(task / 'ref-answer/customer-system')
    evaluator = evaluator_snapshot(evaluation)
    assert reference['tree_sha256'] == expected['candidate_tree_sha256']
    assert evaluator['tree_sha256'] == expected['evaluator_tree_sha256']
    case = next(case for case in read(evaluation / 'config/cases.json')['cases'] if case['id'] == 'delivery-notes')
    inventory = {assertion['id'] for step in case['steps'] for assertion in step.get('assertions', [])}
    assert TARGET in inventory
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(Path(__file__), output / 'producer.py')
    write(output / 'evaluator-source.json', evaluator)
    write(output / 'reference-source.json', reference)
    rows = []
    started = datetime.now(timezone.utc).isoformat()
    try:
        for variant, after in VARIANTS.items():
            print(json.dumps({'phase': 'delivery-notes', 'variant': variant}), flush=True)
            destination = output / variant; destination.mkdir()
            with tempfile.TemporaryDirectory(prefix='c311-served-roots-') as directory:
                candidate = Path(directory) / 'customer-system'
                shutil.copytree(task / 'ref-answer/customer-system', candidate, ignore=shutil.ignore_patterns('__pycache__'))
                assert snapshot(candidate) == reference
                notes = candidate / 'DELIVERY-NOTES.md'
                original = notes.read_text()
                assert original.count(BEFORE) == 1
                notes.write_text(original.replace(BEFORE, after, 1))
                changed = snapshot(candidate)
                write(destination / 'reference-source.json', reference)
                write(destination / 'variant-source.json', changed)
                write(destination / 'mutation.json', {
                    'file': 'DELIVERY-NOTES.md', 'before': BEFORE, 'after': after,
                    'selected_case_ids': ['delivery-notes'], 'target_assertion_ids': [TARGET],
                    'reference_tree_sha256': reference['tree_sha256'], 'variant_tree_sha256': changed['tree_sha256'],
                    'original_sha256': reference['files']['DELIVERY-NOTES.md'],
                    'mutated_sha256': changed['files']['DELIVERY-NOTES.md'],
                    'producer_sha256': certification.gate.sha256(output / 'producer.py'),
                })
                environment = {**os.environ, 'EVAL_CASE_IDS': 'delivery-notes', 'EVIDENCE_ROOT': str(destination)}
                elapsed = time.monotonic()
                with (destination / 'runner.log').open('w') as log:
                    process = bounded_runner(['bash', './run.sh', '--candidate', str(candidate)],
                                             evaluation, environment, log, 1800)
                runs = list(destination.glob('*-candidate/assertions.jsonl'))
                assert len(runs) == 1, 'runner did not produce exactly one assertion run'
                assertions = certification.load_run(runs[0], changed)
                cleanup = resource_cleanup(runs[0].parent)
                write(destination / "resource-cleanup.json", cleanup)
                assert cleanup["status"] == "PASS", cleanup
                selected = {key: row for key, row in assertions.items() if row.get('case_id') == 'delivery-notes'}
                assert set(selected) == inventory
                assert all(row.get('applicable') is True for row in selected.values())
                failed = [key for key, row in selected.items() if row['status'] != 'PASS']
                assert failed == [TARGET], failed
                observation = Path(selected[TARGET]['evidence']).resolve()
                assert observation.is_relative_to(destination) and observation.is_file()
                assert snapshot(candidate) == changed and evaluator_snapshot(evaluation) == evaluator
                rows.append({'variant': variant, 'status': 'DETECTED', 'exit_code': process.returncode,
                             'elapsed_seconds': round(time.monotonic() - elapsed, 3),
                             'assertions': str(runs[0].relative_to(evaluation)),
                             'target_assertion': selected[TARGET], 'observation_sha256': certification.gate.sha256(observation)})
                write(output / 'results.json', rows)
    finally:
        write(output / 'execution-metadata.json', {
            'schema': 'data-served-roots-calibration-v1', 'started_at': started,
            'finished_at': datetime.now(timezone.utc).isoformat(), 'results': rows,
            'producer_sha256': certification.gate.sha256(output / 'producer.py'),
            'producer_unchanged': certification.gate.sha256(output / 'producer.py') == certification.gate.sha256(Path(__file__)),
            'reference_tree_sha256': reference['tree_sha256'], 'evaluator_tree_sha256': evaluator['tree_sha256'],
            'reference_unchanged': snapshot(task / 'ref-answer/customer-system') == reference,
            'evaluator_unchanged': evaluator_snapshot(evaluation) == evaluator,
            'certification': False,
        })
    assert len(rows) == len(VARIANTS)
    metadata = read(output / 'execution-metadata.json')
    assert all(metadata[name] for name in ('producer_unchanged', 'reference_unchanged', 'evaluator_unchanged'))
    print(json.dumps({'status': 'PASS', 'detected': len(rows), 'target': TARGET}), flush=True)


if __name__ == '__main__':
    main()
