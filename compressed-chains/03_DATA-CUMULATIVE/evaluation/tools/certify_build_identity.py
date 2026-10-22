#!/usr/bin/env python3
"""Certify build identity only from current execution and real faulty builds."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import build_projection as gate
from certify_publication import runner_source_binding
from calibrate_build_identity import MUTATIONS

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot


def ref(path):
    path=path.resolve()
    return {'path':str(path.relative_to(E)),'sha256':gate.sha256(path)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positive-assertions',type=Path,required=True)
    parser.add_argument('--calibration',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();root=args.calibration;source_binding=runner_source_binding(args.positive_assertions)
    baseline=snapshot(E.parent/'ref-answer/customer-system')
    if json.loads((root/'reference-source.json').read_text())!=baseline:raise ValueError('build calibration source changed')
    if json.loads((root/'evaluator-source.json').read_text())!=evaluator_snapshot(E):raise ValueError('build calibration evaluator changed')
    if gate.sha256(root/'executed-probe.py')!=gate.sha256(E/'runtime/build_identity.py'):raise ValueError('build probe changed')
    evidence={}
    for variant,(before,after) in MUTATIONS.items():
        folder=root/variant;result=json.loads((folder/'result.json').read_text());receipt=json.loads((folder/'observation.json').read_text())
        expected_status='PASS' if variant=='positive' else 'DETECTED'
        if result.get('status')!=expected_status or not all(result.get(key) is True for key in ('cleanup','reference_unchanged','evaluator_unchanged')):
            raise ValueError('build calibration execution failed or changed')
        if result.get('mutation')!={'before':before,'after':after} or result.get('observation_sha256')!=gate.sha256(folder/'observation.json'):
            raise ValueError('build calibration receipt or mutation differs')
        original=(E.parent/'ref-answer/customer-system/Dockerfile').read_text()
        expected=dict(baseline['files']);expected['Dockerfile']=hashlib.sha256((original.replace(before,after) if before else original).encode()).hexdigest()
        changed=json.loads((folder/'variant-source.json').read_text())
        if changed.get('files')!=expected:raise ValueError('build calibration modified more than its named fault')
        if variant!='positive' and not any(row['id']==('default' if variant=='wrong-default' else 'override')+'.embedded-version' and row['status']=='FAIL' for row in receipt['checks']):
            raise ValueError('build identity core defect was not detected')
        metadata=[root/name for name in ('reference-source.json','evaluator-source.json','executed-probe.py','executed-calibrator.py')]
        metadata += [folder/name for name in ('result.json','variant-source.json')]
        evidence[variant]={**ref(folder/'observation.json'),'format':'probe-json','result':expected_status,
                           'evaluator_source':ref(root/'evaluator-source.json'),
                           'reference_source':{**ref(root/'reference-source.json'),'tree_sha256':baseline['tree_sha256']},
                           'producer':ref(E/'runtime/build_identity.py'),'execution_metadata':[ref(path) for path in metadata]}
    nodes=gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']
    cases=json.loads((E/'config/cases.json').read_text())['cases'];definitions={a['id']:(c,s,a) for c,s,a in gate.case_assertions(cases)}
    bindings=json.loads((E/'review/assertion-bindings.json').read_text())['bindings'];by_id={b['assertion_id']:b for b in bindings}
    rows={r['assertion_id']:r for r in map(json.loads,args.positive_assertions.read_text().splitlines())}
    targets={'CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION':'wrong-default','CURRENT-BASE-VERSION-B':'ignores-override'}
    contracts={}
    for node in nodes:
        if node['contract_id'] not in targets:continue
        positive=[];negative=[];reviews={}
        for observable in node['observables']:
            aids=[b['assertion_id'] for b in bindings if b['observable_id']==observable['id']]
            for aid in aids:
                row=rows.get(aid,{})
                if row.get('status')!='PASS':raise ValueError('current build assertion did not pass: '+aid)
                record={**ref(args.positive_assertions),**source_binding,'producer':ref(E/'run.sh'),'format':'assertions-jsonl','result':'PASS','assertion_ids':[aid],'observations':{aid:ref(Path(row['evidence']))}}
                gate.checked_evidence([record],'positive',{aid:by_id[aid]},definitions);positive.append(record)
                if definitions[aid][1].get('probe')=='build-identity':
                    for name,kind in (('positive','positive'),(targets[node['contract_id']],'negative')):
                        item={**evidence[name],'assertion_ids':[aid]};gate.checked_evidence([item],kind,{aid:by_id[aid]},definitions)
                        (positive if kind=='positive' else negative).append(item)
            reviews[observable['id']]={'statement_sha256':hashlib.sha256(observable['statement'].encode()).hexdigest(),'complete':True,'assertion_ids':aids,'rationale':'The delivered Dockerfile is built once with no build argument and once with an explicit override. Both resulting entrypoints report their build identity despite a conflicting runtime variable. Real wrong-default and ignored-override products are rejected.','scenarios':['No build override; explicit build override; conflicting runtime value; no database connection or runtime configuration.'],'limitations':[]}
        contracts[node['contract_id']]={'verified_observable_ids':[o['id'] for o in node['observables']],'semantic_reviews':reviews,'positive_evidence':positive,'negative_evidence':negative}
    args.output.write_text(json.dumps({'schema':'sys-contract-calibration-v1','contracts':contracts},indent=2)+'\n')
    print('Verified build identity evidence for',len(contracts),'Contracts.')


if __name__=='__main__':main()
