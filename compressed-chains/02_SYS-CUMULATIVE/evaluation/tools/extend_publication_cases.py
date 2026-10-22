#!/usr/bin/env python3
"""Project a publication inventory plus authored checks into provisional bindings.

Run only while no evaluation is using cases/manifest/bindings. Initial case runs
before all publication mutations; lifecycle runs after the legacy inventory.
The receipt supplies the existing check inventory, not current passing evidence.
New authored checks still require fresh runtime receipts before certification.
This generator does not set coverage or certify any Contract.
"""
import argparse
import json
from pathlib import Path
E=Path(__file__).resolve().parents[1]


def generate(initial, lifecycle):
    read=lambda p:json.loads((E/p).read_text())
    cases=read('config/cases.json');manifest=read('config/manifest.json');bindings=read('review/assertion-bindings.json')
    projection=read('config/contract-evaluators.json')
    owners={o['observable_id']:n for n in projection['nodes'] for o in n['observables']}
    for mode,path in [('initial',initial),('lifecycle',lifecycle)]:
        receipt=json.loads(path.read_text())
        if receipt.get('schema')!='sys-publication-matrix-v1' or receipt.get('mode')!=mode or receipt.get('status')!='PASS' or receipt.get('coverage_gaps'):
            raise ValueError('a complete successful publication inventory is required for '+mode)
        groups={};seen=set()
        for check in receipt['checks']:
            if check['id'] in seen or check.get('status')!='PASS' or check.get('observable_id') not in owners:
                raise ValueError('unknown, repeated, or failing publication check')
            seen.add(check['id']);groups.setdefault(check['observable_id'],[]).append(check['id'])
        if mode=='lifecycle':
            # Extend an existing runtime inventory without fabricating a normal
            # execution receipt for these newly authored observations.
            history=groups.get('sys-publication-history.13-13',[])
            for check in list(history):
                if check.endswith('.history-keeps-existing'):
                    added=check.removesuffix('.history-keeps-existing')+'.history-keeps-metadata'
                    if added not in history:history.append(added)
        caseid='complete-publication-'+mode
        cases['cases']=[c for c in cases['cases'] if c['id']!=caseid]
        bindings['bindings']=[b for b in bindings['bindings'] if b['case_id']!=caseid]
        for field in ('case_order','current_cases','inherited_cases'):
            if field in manifest:manifest[field]=[v for v in manifest[field] if v!=caseid]
        assertions=[]
        for number,(oid,checks) in enumerate(sorted(groups.items()),1):
            node=owners[oid];aid=caseid+'.'+str(number)
            predicate=json.dumps(checks)+' as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'
            assertions.append({'id':aid,'type':'json','contract':'invariant','hard':False,'source':{'kind':'json_response'},'matcher':{'predicate':predicate},'rule':'Publication matrix observations: '+', '.join(checks),'workorder_refs':node['requirement_source_refs']})
            bindings['bindings'].append({'assertion_id':aid,'case_id':caseid,'contract_id':node['contract_id'],'observable_id':oid,'scope':node['scope'],'basis':'Fixed Section 13 matrix checks; semantic completeness and positive/negative calibration remain separately required','related_contract_ids':[],'calibration':'unverified'})
        case={'id':caseid,'stage':'complete-observation','applies_to':['candidate','B','ref'],'steps':[{'op':'sys_probe','probe':'publication-'+mode,'assertions':assertions}]}
        if mode=='initial':cases['cases'].insert(0,case);manifest['case_order'].insert(0,caseid)
        else:cases['cases'].append(case);manifest['case_order'].append(caseid)
        manifest['current_cases'].append(caseid);manifest['contract_scope'][caseid]='current'
    for path,value in [('config/cases.json',cases),('config/manifest.json',manifest),('review/assertion-bindings.json',bindings)]:
        (E/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--initial-receipt',type=Path,required=True);p.add_argument('--lifecycle-receipt',type=Path,required=True);a=p.parse_args()
    generate(a.initial_receipt,a.lifecycle_receipt)
    print('publication cases and provisional observable bindings generated')
if __name__=='__main__':main()
