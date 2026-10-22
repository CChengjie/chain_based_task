"""Public source receipts bind final bytes independently of source-drift checks."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
import candidate_source
import evaluator_source


class Tests(unittest.TestCase):
    def test_final_public_hashes_after_real_redaction_keep_source_drift_detection(self):
        runner=(E/'run.sh').read_text()
        start=runner.index('    if ! python3 "$EVAL_ROOT/runtime/candidate_source.py" --candidate "$candidate" --check')
        end=runner.index('    summary_tmp=',start)
        fragment=runner[start:end]
        for drift in (None,'candidate','evaluator'):
            with self.subTest(drift=drift),tempfile.TemporaryDirectory() as folder:
                task=Path(folder);mini=task/'evaluation';candidate=task/'candidate';candidate.mkdir();(candidate/'main.go').write_text('package main')
                for name in ('run.sh','config/cases.json','config/policy.json','review/assertion-bindings.json','review/data-supersession.json','review/data-certification-readiness.json','review/data-source-resolutions.json','review/data-source-manifest.json','tools/build_projection.py','config/manifest.json'):
                    path=mini/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('{}')
                (mini/'runtime').mkdir();(task/'B').mkdir();(task/'B/current-system.md').write_text('baseline')
                for name in ('candidate_source.py','evaluator_source.py'):shutil.copyfile(E/'runtime'/name,mini/'runtime'/name)
                evidence=task/'evidence';evidence.mkdir();initial={}
                for key,value in (('candidate',candidate_source.snapshot(candidate)),('evaluator',evaluator_source.snapshot(mini))):
                    path=evidence/(key+'-source.json');path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n');initial[key]=hashlib.sha256(path.read_bytes()).hexdigest()
                (task/'secrets.json').write_text('{}');(task/'index.jsonl').write_text('')
                subprocess.run([sys.executable,str(E/'runtime/sentinel_scan.py'),'--index',str(task/'index.jsonl'),'--secrets',str(task/'secrets.json'),'--evidence',str(evidence),'--output',str(evidence/'sentinel-scan.json'),'--redact-evidence'],check=True,capture_output=True)
                self.assertEqual(json.loads((evidence/'sentinel-scan.json').read_text())['raw_hit_count'],0)
                if drift=='candidate':(candidate/'main.go').write_text('package changed')
                if drift=='evaluator':(mini/'run.sh').write_text('changed runner')
                script='''
file_hash() { shasum -a 256 "$1" | awk '{print $1}'; }
mark_aggregation_failure() { failure=true; }
resolve_result() { :; }
'''+fragment+'''
jq -n --arg c "$candidate_source_sha256" --arg e "$evaluator_source_sha256" --argjson cu "$candidate_source_unchanged" --argjson eu "$evaluator_source_unchanged" --argjson failed "${failure:-false}" '{candidate:$c,evaluator:$e,candidate_unchanged:$cu,evaluator_unchanged:$eu,failed:$failed}'
'''
                env={**os.environ,'EVAL_ROOT':str(mini),'candidate':str(candidate),'evidence_dir':str(evidence),'candidate_source_sha256':initial['candidate'],'evaluator_source_sha256':initial['evaluator'],'candidate_source_unchanged':'true','evaluator_source_unchanged':'true'}
                p=subprocess.run(['bash','-c',script],env=env,capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stderr);result=json.loads(p.stdout)
                for key in ('candidate','evaluator'):
                    final=hashlib.sha256((evidence/(key+'-source.json')).read_bytes()).hexdigest()
                    self.assertNotEqual(initial[key],final)
                    self.assertEqual(result[key],final)
                    self.assertEqual(result[key+'_unchanged'],drift!=key)
                self.assertEqual(result['failed'],drift is not None)


if __name__=='__main__':unittest.main()
