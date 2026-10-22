import json
from pathlib import Path
import subprocess
import tempfile
import unittest

E = Path(__file__).resolve().parents[1]


class DatabaseSnapshotTests(unittest.TestCase):
    def test_credential_measurement_stays_boolean_for_assertion_and_evidence(self):
        runner = (E / 'run.sh').read_text()
        redaction = runner[runner.index('redact() {'):runner.index('write_config_error() {')]
        snapshot = 'run_database_snapshot() {' + runner.split('  run_database_snapshot() {', 1)[1].split('\n\n  run_database_target()', 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'compose-config.json').write_text(json.dumps({'services': {'postgresql': {'volumes': [{'type': 'volume', 'source': 'data', 'target': '/data'}]}}, 'volumes': {'data': {'name': 'owned-data'}}}))
            script = '''EVAL_ROOT="$1"; work_dir="$2"; requests_dir="$2"; evidence_dir="$2"; sequence=1
export POSTGRES_PASSWORD=fixture-database-password
POSTGRES_USER=fixture; POSTGRES_DB=fixture; run_id=snapshot
compose_run() { printf '%s' owned-postgres; }
docker() {
  if [[ "$1" == inspect ]]; then
    printf '%s' '[{"Type":"volume","Name":"owned-data","Destination":"/data"}]'
  else printf '%s' /data; fi
}
database_snapshot_psql() {
  if [[ "$3" != "$POSTGRES_PASSWORD" ]]; then
    printf '%s' 'password authentication failed' >&2; return 1
  fi
  printf '%s' '{"database":"fixture","user":"fixture","data_directory":"/data","tcp_connection":true}'
}
''' + redaction + snapshot + '\nrun_database_snapshot \'{"service":"postgresql"}\'\ncat "$last_response_file"'
            result = subprocess.run(['/bin/bash', '-c', script, 'probe', str(E), str(root)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            observed = json.loads(result.stdout)
            self.assertIs(observed['credential_initialized'], True)
            self.assertIs(observed['incorrect_password_rejected'], True)
            self.assertNotIn('fixture-database-password', result.stdout)


if __name__ == '__main__':
    unittest.main()
