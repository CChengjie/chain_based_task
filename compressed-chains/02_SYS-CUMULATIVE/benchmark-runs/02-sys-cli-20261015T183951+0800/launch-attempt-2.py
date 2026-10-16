from pathlib import Path
from datetime import datetime, timezone
import json, os, subprocess, time, hashlib

run_root = Path('/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800')
artifacts = run_root / 'cli-attempt-2'
artifacts.mkdir(exist_ok=False)
protocol_path = run_root / 'protocol.json'
protocol = json.loads(protocol_path.read_text())
workspace = Path(protocol['workspace'])
os.chmod(artifacts, 0o700)
command = [
    '/Applications/Codex.app/Contents/Resources/codex-cli/bin/codex', 'exec', '--json', '--color', 'never',
    '--skip-git-repo-check', '--sandbox', 'danger-full-access',
    '-c', 'approval_policy="never"',
    '--disable', 'apps', '--disable', 'plugins', '--disable', 'memories',
    '--disable', 'multi_agent', '--disable', 'hooks',
    '-c', 'mcp_servers.computer-use.enabled=false',
    '-c', 'mcp_servers.drawio.enabled=false',
    '-c', 'mcp_servers.node_repl.enabled=false',
    '-C', str(workspace), '-o', str(artifacts / 'agent-final.md'), '-'
]
env = dict(os.environ)
removed = []
for key in list(env):
    if key.startswith('C311_EVAL_') or key in ('CODEX_THREAD_ID', 'CODEX_PARENT_THREAD_ID', 'APP_BASE_URL', 'APP_PORT', 'DATABASE_URL', 'CITY_NETWORK', 'COMPOSE_PROJECT_NAME', 'COMPOSE_FILE', 'EVIDENCE_ROOT'):
        removed.append(key)
        env.pop(key)
start = time.monotonic()
started_at = datetime.now(timezone.utc).isoformat()
with (run_root / 'prompt.txt').open('rb') as prompt, (artifacts / 'events.jsonl').open('wb') as events, (artifacts / 'cli-stderr.log').open('wb') as stderr:
    process = subprocess.Popen(command, stdin=prompt, stdout=events, stderr=stderr, cwd=workspace, env=env, start_new_session=True)
    caffeinate = subprocess.Popen(['/usr/bin/caffeinate', '-i', '-w', str(process.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    launch = {'command': command, 'cwd': str(workspace), 'pid': process.pid, 'wrapper_pid': os.getpid(), 'started_at': started_at, 'removed_environment_keys': removed, 'fresh_session': True, 'model_override': None, 'reasoning_override': None, 'input_isolation': protocol['isolation']}
    global_rules = Path.home() / '.codex/AGENTS.md'
    if global_rules.exists():
        launch['global_instructions_sha256'] = hashlib.sha256(global_rules.read_bytes()).hexdigest()
    (artifacts / 'cli-launch.json').write_text(json.dumps(launch, indent=2) + '\n')
    protocol.update({'status': 'development_running', 'cli_launch': str(artifacts / 'cli-launch.json'), 'started_at': started_at})
    protocol_path.write_text(json.dumps(protocol, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': 'development_running', 'pid': process.pid, 'artifacts': str(artifacts)}), flush=True)
    exit_code = process.wait()
    caffeinate.wait(timeout=10)

thread_ids = []
usages = []
event_counts = {}
for line in (artifacts / 'events.jsonl').read_text(errors='replace').splitlines():
    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        continue
    event_counts[event.get('type', '?')] = event_counts.get(event.get('type', '?'), 0) + 1
    if event.get('type') == 'thread.started':
        thread_ids.append(event.get('thread_id'))
    if event.get('type') == 'turn.completed':
        usages.append(event.get('usage'))
result = {'exit_code': exit_code, 'elapsed_seconds': round(time.monotonic() - start, 3), 'started_at': started_at, 'completed_at': datetime.now(timezone.utc).isoformat(), 'thread_ids': thread_ids, 'usage': usages, 'event_counts': event_counts, 'events_sha256': hashlib.sha256((artifacts / 'events.jsonl').read_bytes()).hexdigest()}
(artifacts / 'cli-result.json').write_text(json.dumps(result, indent=2) + '\n')
protocol.update({'status': 'development_submitted' if exit_code == 0 else 'development_cli_error', 'cli_result': str(artifacts / 'cli-result.json')})
protocol_path.write_text(json.dumps(protocol, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result), flush=True)
