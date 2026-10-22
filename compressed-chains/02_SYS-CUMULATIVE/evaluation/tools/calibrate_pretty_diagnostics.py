#!/usr/bin/env python3
"""Verify a permitted pretty-printed JSON diagnostic using an isolated source copy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import calibrate_configuration as initial
import certify_configuration as common
import extend_configuration_acceptance as sys_author
import extend_inherited_configuration as inherited

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot


def mutation(original):
    before='\t\t_ = json.NewEncoder(os.Stderr).Encode('+initial.DIAGNOSTIC+')'
    after='\t\tencoder := json.NewEncoder(os.Stderr)\n\t\tencoder.SetIndent("", "  ")\n\t\t_ = encoder.Encode('+initial.DIAGNOSTIC+')'
    if original.count(before)!=1:raise ValueError('pretty diagnostic mutation target is not unique')
    return original.replace(before,after),before,after


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    destination=args.output.resolve();destination.mkdir(parents=True,exist_ok=False)
    selected=['config-boundary-'+key.lower().replace('_','-')+'-missing' for key in (*inherited.KEYS,*sys_author.KEYS)]
    cases=json.loads((E/'config/cases.json').read_text())['cases'];inventory={case['id'] for case in cases}
    if set(selected)-inventory:raise ValueError('missing independent configuration cases')
    expected={a['id'] for c in cases if c['id'] in selected for s in c['steps'] for a in s.get('assertions',[])}
    with tempfile.TemporaryDirectory(prefix='sys-pretty-diagnostic-') as temporary:
        candidate=Path(temporary)/'customer-system';shutil.copytree(E.parent/'ref-answer/customer-system',candidate)
        reference=snapshot(candidate);path=candidate/'cmd/app/main.go';original=path.read_text();changed,before,after=mutation(original);path.write_text(changed)
        modified=snapshot(candidate)
        for filename,value in [('reference-source.json',reference),('variant-source.json',modified)]:
            (destination/filename).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
        (destination/'mutation.json').write_text(json.dumps({'kind':'allowed-positive-response-format','file':'cmd/app/main.go','before':before,'after':after,
            'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'variant_sha256':hashlib.sha256(changed.encode()).hexdigest(),
            'reference_tree_sha256':reference['tree_sha256'],'variant_tree_sha256':modified['tree_sha256'],
            'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'selected_case_ids':selected},indent=2)+'\n')
        env={**os.environ,'EVAL_CASE_IDS':','.join(selected),'EVIDENCE_ROOT':str(destination)}
        with (destination/'runner.log').open('w') as log:
            completed=subprocess.run(['bash','./run.sh','--candidate',str(candidate)],cwd=E,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1800)
        receipts=list(destination.glob('*-candidate/assertions.jsonl'))
        if len(receipts)!=1:raise ValueError('pretty compatibility run lacks exactly one receipt')
        rows=common.load_run(receipts[0],modified)
        failures={aid:rows.get(aid,{}).get('status','MISSING') for aid in expected if rows.get(aid,{}).get('status')!='PASS'}
        result={'kind':'allowed-positive-response-format','pass':not failures,'expected_assertions':len(expected),
                'failures':failures,'runner_exit_code':completed.returncode,'receipt':str(receipts[0].relative_to(E)),
                'reference_tree_sha256':reference['tree_sha256'],'variant_tree_sha256':modified['tree_sha256'],
                'note':'This source variant is compatibility evidence, not an unchanged-reference receipt and not a negative mutant.'}
        (destination/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
        if failures:raise ValueError('legal pretty diagnostic format was not accepted by every owned configuration assertion')


if __name__=='__main__':main()
