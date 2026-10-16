#!/usr/bin/env python3
"""Draft component-password checks for SYS configuration secrecy observables.

Only --apply edits the assertion definitions. This tool never changes coverage,
semantic review, calibration results, or any historical evidence.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from extend_configuration_acceptance import secrecy_predicate

E=Path(__file__).resolve().parents[1]



def generate(cases, bindings):
    definitions={a['id']:(c,a) for c in cases['cases'] for s in c['steps'] for a in s.get('assertions',[])}
    updates=[];owners=[]
    for binding in bindings['bindings']:
        if not (binding['contract_id'].startswith('SYS-CONFIG-') and binding['observable_id'].endswith('.secrecy')):continue
        case,assertion=definitions[binding['assertion_id']]
        predicate=assertion.get('matcher',{}).get('predicate')
        if assertion.get('type')!='json' or not isinstance(predicate,str):
            raise ValueError('configuration secrecy requires a JSON predicate: '+assertion['id'])
        key=binding['contract_id'].removeprefix('SYS-CONFIG-').replace('-','_')
        environment=next((step.get('environment',{}) for step in case['steps'] if step.get('op')=='startup_variant'),{})
        expected=secrecy_predicate(environment.get(key))
        if predicate==expected and assertion['matcher'].get('expect')=='absent':continue
        updated=copy.deepcopy(assertion)
        updated['matcher']['predicate']=expected
        updated['matcher']['expect']='absent'
        updates.append(updated)
        owners.append({key:binding[key] for key in ('assertion_id','contract_id','observable_id')})
    return {'schema':'sys-configuration-secrecy-bundle-v1','draft_only':True,
            'assertion_updates':updates,'ownership':owners,
            'required_negative_variant':'bootstrap-leaks-database-password',
            'reason':'Each owning assertion compares decoded scalar values against invalid input and all runtime credentials, including database password components; JSON escaping cannot hide a secret.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    files={'cases':'config/cases.json','bindings':'review/assertion-bindings.json'}
    sources={key:json.loads((E/path).read_text()) for key,path in files.items()}
    bundle=generate(**sources)
    bundle['source_hashes']={path:hashlib.sha256((E/path).read_bytes()).hexdigest() for path in files.values()}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
    if args.apply:
        updates={a['id']:a for a in bundle['assertion_updates']}
        for case in sources['cases']['cases']:
            for step in case['steps']:
                if 'assertions' in step:step['assertions']=[updates.get(a['id'],a) for a in step['assertions']]
        (E/files['cases']).write_text(json.dumps(sources['cases'],ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'assertion_updates':len(bundle['assertion_updates']),
                      'contracts':len({b['contract_id'] for b in bundle['ownership']}),'applied':args.apply}))


if __name__=='__main__':main()
