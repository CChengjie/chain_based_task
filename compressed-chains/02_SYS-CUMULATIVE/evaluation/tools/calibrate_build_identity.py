#!/usr/bin/env python3
"""Calibrate actual default and overridden builds using controlled Dockerfiles."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

E = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from build_identity import observe
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot

MUTATIONS = {
    'positive': ('',''),
    'wrong-default': ('ARG BUILD_VERSION=city311-development','ARG BUILD_VERSION=incorrect-default'),
    'ignores-override': ('-X main.buildVersion=${BUILD_VERSION}','-X main.buildVersion=city311-development'),
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    original=E.parent/'ref-answer/customer-system'
    baseline=snapshot(original);evaluator=evaluator_snapshot(E)
    (args.output/'reference-source.json').write_text(json.dumps(baseline,sort_keys=True,indent=2)+'\n')
    (args.output/'evaluator-source.json').write_text(json.dumps(evaluator,sort_keys=True,indent=2)+'\n')
    shutil.copyfile(E/'runtime/build_identity.py',args.output/'executed-probe.py')
    shutil.copyfile(Path(__file__),args.output/'executed-calibrator.py')
    results=[]
    for variant,(before,after) in MUTATIONS.items():
        folder=args.output/variant;folder.mkdir()
        with tempfile.TemporaryDirectory(prefix='sys-build-calibration-') as directory:
            product=Path(directory)/'product';shutil.copytree(original,product)
            dockerfile=product/'Dockerfile';text=dockerfile.read_text()
            if before and text.count(before)!=1:raise ValueError('controlled Dockerfile mutation anchor not unique')
            dockerfile.write_text(text.replace(before,after) if before else text)
            changed=snapshot(product)
            receipt=observe(product)
            (folder/'observation.json').write_text(json.dumps(receipt,indent=2)+'\n')
            (folder/'variant-source.json').write_text(json.dumps(changed,sort_keys=True,indent=2)+'\n')
            result={'schema':'sys-build-calibration-v1','variant':variant,'mutation':{'before':before,'after':after},
                    'status':'PASS' if variant=='positive' and receipt['status']=='PASS' else 'DETECTED' if variant!='positive' and receipt['status']=='FAIL' else 'INVALID',
                    'cleanup':receipt['cleanup'],'observation_sha256':hashlib.sha256((folder/'observation.json').read_bytes()).hexdigest(),
                    'reference_tree_sha256':baseline['tree_sha256'],'variant_tree_sha256':changed['tree_sha256'],
                    'reference_unchanged':snapshot(original)==baseline,'evaluator_unchanged':evaluator_snapshot(E)==evaluator}
            (folder/'result.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result)
            print(variant,result['status'],flush=True)
    (args.output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    return 0 if all(row['status'] in ('PASS','DETECTED') and row['reference_unchanged'] and row['evaluator_unchanged'] and row['cleanup'] for row in results) else 1


if __name__=='__main__':raise SystemExit(main())
