#!/usr/bin/env python3
"""Detect a real CLI HTTP-listener defect through the normal candidate runner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot

BEFORE='\tswitch args[0] {\n'
AFTER='''
 if args[0] == "export" {
  go func() { _ = http.ListenAndServe(os.Getenv("HTTP_ADDR"), http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(204) })) }()
  time.Sleep(time.Second)
 }
'''+BEFORE
TARGET='complete-data.cli.matrix.listener-absent'


def write(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();output=args.output.resolve()
    if not output.is_relative_to(E):parser.error('evidence must remain inside evaluation')
    output.mkdir(parents=True,exist_ok=False)
    reference=snapshot(E.parent/'ref-answer/customer-system');evaluator=evaluator_snapshot(E);results=[]
    for name in ('positive','opens-http-listener'):
        if reference!=snapshot(E.parent/'ref-answer/customer-system') or evaluator!=evaluator_snapshot(E):
            raise ValueError('source changed before calibration; all attempts retained')
        folder=output/name;folder.mkdir()
        with tempfile.TemporaryDirectory(prefix='data-cli-calibration-') as temporary:
            candidate=Path(temporary)/'customer-system';shutil.copytree(E.parent/'ref-answer/customer-system',candidate)
            file=candidate/'cmd/app/data_cli.go';original=file.read_text()
            if original.count(BEFORE)!=1:raise ValueError('CLI mutation anchor is not unique')
            changed=original if name=='positive' else original.replace(BEFORE,AFTER)
            file.write_text(changed);variant=snapshot(candidate)
            write(folder/'reference-source.json',reference);write(folder/'variant-source.json',variant)
            write(folder/'evaluator-source.json',evaluator)
            write(folder/'mutation.json',{'variant':name,'file':'cmd/app/data_cli.go',
                'before':BEFORE if name!='positive' else None,'after':AFTER if name!='positive' else None,
                'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'mutant_sha256':hashlib.sha256(changed.encode()).hexdigest(),
                'reference_tree_sha256':reference['tree_sha256'],'variant_tree_sha256':variant['tree_sha256'],
                'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'selected_case_ids':['complete-data-cli'],'target_assertion_id':TARGET})
            with (folder/'console.log').open('w') as log:
                run=subprocess.run(['bash','./run.sh','--candidate',str(candidate)],cwd=E,
                    env={**os.environ,'EVAL_CASE_IDS':'complete-data-cli','EVIDENCE_ROOT':str(folder)},
                    stdout=log,stderr=subprocess.STDOUT,timeout=1800)
            summaries=list(folder.glob('*-candidate/summary.json'))
            if len(summaries)!=1:raise ValueError('CLI calibration lacks one normal runner receipt')
            summary=json.loads(summaries[0].read_text())
            rows=[json.loads(line) for line in summaries[0].with_name('assertions.jsonl').read_text().splitlines() if line]
            selected=[row for row in rows if row.get('case_id')=='complete-data-cli' and row.get('applicable') is True]
            clean=(summary.get('build_ok') is True and summary.get('transport_ok') is True and
                   type(summary.get('cleanup_status')) is int and summary['cleanup_status']==0 and not summary.get('error') and
                   summary.get('candidate_source_unchanged') is True and summary.get('evaluator_source_unchanged') is True and
                   summary.get('diagnostic_original_status',summary.get('status')) not in ('CONFIG_ERROR','INFRA_ERROR') and
                   reference==snapshot(E.parent/'ref-answer/customer-system') and evaluator==evaluator_snapshot(E))
            passed=selected and all(row.get('status')=='PASS' for row in selected)
            detected=any(row.get('assertion_id')==TARGET and row.get('status')=='FAIL' for row in selected)
            status=('PASS' if passed else 'FAIL') if name=='positive' else ('DETECTED' if detected else 'NOT_DETECTED')
            if not clean:status='INFRA_ERROR'
            row={'variant':name,'status':status,'summary':str(summaries[0].relative_to(E)),
                 'exit_code':run.returncode,'target':TARGET}
            results.append(row);write(output/'results.json',{'results':results,'certifies_contracts':False});print(json.dumps(row),flush=True)
            if not clean:raise ValueError('CLI calibration infrastructure/source binding failed')
    return 0 if all(row['status'] in ('PASS','DETECTED') for row in results) else 1


if __name__=='__main__':raise SystemExit(main())
