import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

RUNNER=Path(os.environ.get('TEST_RUNNER_FILE',str(Path(__file__).resolve().parents[1]/'run.sh')))

class Tests(unittest.TestCase):
    def tail(self):
        runner=RUNNER.read_text()
        function=runner.split('  run_startup_variant() {',1)[1].split('\n  }\n',1)[0]
        return function[function.index('    last_process_state="$container_state"'):]

    def execute(self,root,mode,product,logs_exit='0',remove_exit='0'):
        (root/'product.log').write_text(product)
        (root/'launch.log').write_text(' Container owned Creating\n Container owned Created\n')
        (root/'startup-variant-7.err').write_text(' Container owned Starting\n')
        script='''
work_dir="$1"; requests_dir="$1"; output_file="$1/launch.log"; fixture_product="$1/product.log"
sequence=7; service=application; expect="$2"; variant_container_name=owned-startup; container_id=owned-container
container_state=exited; process_exit_code=1; last_process_elapsed=1; rc=0; cleanup_status=0; current_case=config-case
redact() { cat; }
register_product_output() { printf '%s\\n' "$1" > "$work_dir/registered-path"; }
note_failure() { printf '%s %s\\n' "$1" "$2" >> "$work_dir/failures"; }
compose_run() { if [[ "$1" == logs ]]; then cat "$fixture_product"; fi; }
docker() {
 case "$1" in
 logs) printf 'logs\\n' >> "$work_dir/call-order"; cat "$fixture_product"; return "$3" ;;
 rm) printf 'rm\\n' >> "$work_dir/call-order"; return "$4" ;;
 *) return 0 ;;
 esac
}
'''
        # Keep stub statuses fixed: the production command does not receive test flags.
        script=script.replace('return "$3"','return '+logs_exit).replace('return "$4"','return '+remove_exit)
        script+='\nobserve_tail() {\n'+self.tail()+'\n}\nif observe_tail; then result=0; else result=$?; fi\nprintf "%s|%s|%s\\n" "$result" "$last_error" "$cleanup_status" > "$work_dir/result"\ncat "$last_variant_log_file"\n'
        return subprocess.run(['/bin/bash','-c',script,'probe',str(root),mode],capture_output=True,text=True,check=True)

    def test_compose_messages_are_separate_from_product_bytes(self):
        for mode in ('zero','nonzero'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);product=json.dumps({'event':'config_invalid','input':'SESSION_SECRET'},indent=2)+'\n'
                result=self.execute(root,mode,product)
                self.assertEqual(result.stdout,product)
                self.assertEqual((root/'call-order').read_text().splitlines(),['logs','rm'])
                self.assertEqual((root/'startup-orchestration-7.log').read_text(),' Container owned Creating\n Container owned Created\n Container owned Starting\n')
                self.assertEqual(Path((root/'registered-path').read_text().strip()).read_text(),product)

    def test_unstructured_product_bytes_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);product='{"event":"config_invalid"}\nunsafe=synthetic-only-password'
            self.assertEqual(self.execute(root,'nonzero',product).stdout,product)

    def test_log_collection_error_does_not_become_product_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            result=self.execute(root,'nonzero','Docker diagnostic, not product data',logs_exit='1')
            self.assertEqual(result.stdout,'')
            self.assertIn('3 config-case.log', (root/'failures').read_text())
            self.assertIn('startup variant product logs unavailable',(root/'result').read_text())

    def test_product_exit_is_taken_from_inspect_not_compose_cli(self):
        function=RUNNER.read_text().split('  run_startup_variant() {',1)[1].split('\n  }\n',1)[0]
        start=function.index('        variant_inspect_file=')
        end=function.index('\n      fi\n      last_process_elapsed',start)
        fragment=function[start:end]
        for state,exit_code,expected in (('exited',1,'exited|1|1'),('exited',0,'exited|0|0'),('running',0,'observation_failed|-1|1')):
            with self.subTest(state=state,exit_code=exit_code),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);fixture=root/'state.json';fixture.write_text(json.dumps({'Status':state,'ExitCode':exit_code}))
                script='work_dir="$1"; sequence=7; variant_container_name=owned; current_case=case; rc=87; fixture="$2"\n'
                script+='docker() { cat "$fixture"; }\nnote_failure() { printf "%s" "$1" > "$work_dir/failure"; }\n'
                script+=fragment+'\nprintf "%s|%s|%s" "$container_state" "$process_exit_code" "$rc"\n'
                result=subprocess.run(['/bin/bash','-c',script,'probe',directory,str(fixture)],capture_output=True,text=True,check=True)
                self.assertEqual(result.stdout,expected)
                if state=='running':self.assertEqual((root/'failure').read_text(),'3')

    def test_one_shot_container_survives_until_product_logs_are_read(self):
        function=RUNNER.read_text().split('  run_startup_variant() {',1)[1].split('\n  }\n',1)[0]
        line=next(line for line in function.splitlines() if 'docker compose' in line and ' run ' in line)
        self.assertNotIn('run --rm',line)
        self.assertIn('--name "$variant_container_name"',line)

if __name__=='__main__':unittest.main()
