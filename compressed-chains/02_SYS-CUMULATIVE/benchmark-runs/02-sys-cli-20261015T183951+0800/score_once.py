"""Run one frozen, independently generated candidate without feedback repair."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import signal
import socket
import subprocess
import sys
import time

artifacts = Path(__file__).resolve().parent
task = artifacts.parent.parent
evaluation = task / 'evaluation'
candidate = task / 'ref-answer-cli/customer-system'
sys.path.insert(0, str(evaluation / 'runtime'))
import candidate_source
import evaluator_source

freeze = json.loads((artifacts / 'candidate-frozen.json').read_text())
isolation = json.loads((artifacts / 'compose-isolation-audit.json').read_text())
assert isolation['safe_to_execute'] is True, 'Candidate runtime isolation not confirmed'
independence = json.loads((artifacts / 'access-independence-audit.json').read_text())
assert independence['independent_generation_valid'] is True, 'Independent generation not confirmed'
assert candidate_source.snapshot(candidate) == freeze['candidate_source'], 'Candidate changed after freeze'
assert evaluator_source.snapshot(evaluation) == freeze['evaluator_source'], 'Evaluator changed after freeze'
evidence = artifacts / 'first-evaluation'
evidence.mkdir(exist_ok=False)
port = 18991
with socket.socket() as probe:
    probe.bind(('127.0.0.1', port))

env = dict(os.environ)
remove = [key for key in env if key.startswith(('C311_EVAL_', 'EVAL_')) or key in (
    'C311_BENCHMARK_NOW', 'BENCHMARK_NOW', 'APP_BASE_URL', 'APP_PORT', 'DATABASE_URL',
    'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD', 'HTTP_METRICS_USERNAME',
    'HTTP_METRICS_PASSWORD', 'BUILD_VERSION', 'COMPOSE_PROJECT_NAME', 'COMPOSE_FILE',
    'CITY_NETWORK', 'EVIDENCE_ROOT')]
for key in remove:
    env.pop(key)
env.update({'C311_EVAL_PORT': str(port), 'EVIDENCE_ROOT': str(evidence)})
command = ['bash', './run.sh', '--candidate', '../ref-answer-cli/customer-system']
start = time.monotonic()
started_at = datetime.now(timezone.utc).isoformat()
with (evidence / 'runner.log').open('wb') as output:
    process = subprocess.Popen(command, cwd=evaluation, env=env, stdout=output,
                               stderr=subprocess.STDOUT, start_new_session=True)
    awake = subprocess.Popen(['/usr/bin/caffeinate', '-i', '-w', str(process.pid)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    launch = {'command': command, 'cwd': str(evaluation), 'pid': process.pid,
              'wrapper_pid': os.getpid(), 'started_at': started_at,
              'application_port': port, 'removed_environment_keys': remove,
              'timeout_seconds': 43200, 'full_evaluation': True,
              'candidate_tree_sha256': freeze['candidate_source']['tree_sha256'],
              'evaluator_tree_sha256': freeze['evaluator_source']['tree_sha256']}
    (evidence / 'launch.json').write_text(json.dumps(launch, indent=2) + '\n')
    protocol_path = artifacts / 'protocol.json'
    protocol = json.loads(protocol_path.read_text())
    protocol.update({'status': 'first_evaluation_running', 'evaluation_started_at': started_at,
                     'evaluation_launch': str(evidence / 'launch.json')})
    protocol_path.write_text(json.dumps(protocol, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': 'first_evaluation_running', 'pid': process.pid,
                      'evidence_root': str(evidence)}), flush=True)
    timed_out = False
    try:
        exit_code = process.wait(timeout=43200)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGTERM)
        try:
            exit_code = process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            exit_code = process.wait()
    awake.wait(timeout=10)

summaries = list(evidence.glob('*/summary.json'))
result = {'exit_code': exit_code, 'timed_out': timed_out,
          'elapsed_seconds': round(time.monotonic() - start, 3),
          'started_at': started_at, 'completed_at': datetime.now(timezone.utc).isoformat(),
          'candidate_unchanged': candidate_source.snapshot(candidate) == freeze['candidate_source'],
          'evaluator_unchanged': evaluator_source.snapshot(evaluation) == freeze['evaluator_source'],
          'summary_paths': [str(p) for p in summaries]}
if len(summaries) == 1:
    summary = json.loads(summaries[0].read_text())
    result['summary_sha256'] = hashlib.sha256(summaries[0].read_bytes()).hexdigest()
    result['result'] = {key: summary.get(key) for key in (
        'status', 'score', 'assertion_score', 'applicable_assertions', 'passed_assertions',
        'failed_assertions', 'contract_counts', 'contract_coverage', 'cleanup_status',
        'first_failure', 'candidate_source_unchanged', 'evaluator_source_unchanged')}
(evidence / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
protocol = json.loads(protocol_path.read_text())
protocol.update({'status': 'first_evaluation_finished', 'evaluation_result': str(evidence / 'result.json'),
                 'evaluation_completed_at': result['completed_at']})
protocol_path.write_text(json.dumps(protocol, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False), flush=True)
