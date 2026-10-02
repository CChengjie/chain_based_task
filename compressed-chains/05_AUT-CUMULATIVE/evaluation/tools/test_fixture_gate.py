"""Verify missing setup never becomes a malformed product request."""
import subprocess,tempfile,json,unittest
from pathlib import Path
RUNNER=(Path(__file__).resolve().parent.parent / 'run.sh').read_text(); FUNCTIONS=RUNNER[RUNNER.index('  request_fixture_ready() {'):RUNNER.index('  run_case() {')]
class FixtureGateTest(unittest.TestCase):
 def run_probe(self,capture):
  with tempfile.TemporaryDirectory() as d:
   if capture is not ...:Path(d,'save-token').write_text(json.dumps(capture))
   script='work_dir="$1"\nstage=test\nhttp_request() { echo SENT; }\nassert_one() { echo ASSERTED; }\nrecord() { echo "RECORDED:$2:$6"; }\n'+FUNCTIONS+'\nrun_request_step \'{"request":{"method":"GET","path":"/item/{{saved.token}}"},"assertions":[{"id":"probe"}]}\'\n'
   return subprocess.check_output(['bash','-c',script,'gate',d],text=True)
 def test_missing_capture_blocks_request(self):
  out=self.run_probe(...);self.assertNotIn('SENT',out);self.assertIn('SKIPPED',out);self.assertIn('BLOCKED_BY_FIXTURE',out)
 def test_null_capture_blocks_request(self):self.assertNotIn('SENT',self.run_probe(None))
 def test_empty_capture_blocks_request(self):self.assertNotIn('SENT',self.run_probe(''))
 def test_valid_capture_sends_request(self):self.assertIn('SENT',self.run_probe('a-real-session'))
if __name__=='__main__':unittest.main()
