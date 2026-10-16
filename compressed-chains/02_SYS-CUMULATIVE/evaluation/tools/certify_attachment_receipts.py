#!/usr/bin/env python3
"""Certify receipt ownership only from current, clean source-bound observations.

No expiry claim or coverage edit is made. The runner positive is required for
all existing owned assertions as well as the new receipt probe assertions.
"""
import argparse
import hashlib
import json
from pathlib import Path
import build_projection as gate
import certify_configuration as runner
import calibrate_attachment_receipts as calibrator

E=Path(__file__).resolve().parents[1]
CID='SYS-ATTACHMENT-TOKEN-OWNERSHIP'
FAULTS={'complete-attachment-receipts.1':('anonymous-requires-session','anonymous.bearer'),
        'complete-attachment-receipts.2':('wrong-owner','owner.other-account')}


def read(path):return json.loads(path.read_text())


def checked_calibration(folder,variant):
    result=read(folder/'results.json')
    expected_status='PASS' if variant.startswith('positive') else 'DETECTED'
    if result.get('schema')!='sys-attachment-receipts-calibration-v1' or result.get('variant')!=variant or result.get('status')!=expected_status or not all(result.get(key) is True for key in ('cleanup','candidate_source_unchanged','evaluator_source_unchanged')):
        raise ValueError('calibration is incomplete, unclean or not a detected product defect: '+variant)
    if result.get('probe_sha256')!=gate.sha256(E/'runtime/attachment_receipts.py') or result.get('calibrator_sha256')!=gate.sha256(E/'tools/calibrate_attachment_receipts.py'):
        raise ValueError('calibration producer or probe is stale: '+variant)
    reference=runner.snapshot(E.parent/'ref-answer/customer-system')
    if read(folder/'reference-source.json')!=reference or result.get('reference_tree_sha256')!=reference['tree_sha256']:
        raise ValueError('calibration reference tree is stale: '+variant)
    files=dict(reference['files']);mutation=calibrator.MUTATIONS[variant]
    if read(folder/'mutation.json')!={'mutation':list(mutation) if mutation else None}:
        raise ValueError('calibration mutation differs from controlled defect: '+variant)
    if mutation:
        source=E.parent/'ref-answer/customer-system/cmd/app/10_sys05.go';before=source.read_text();old,new=mutation
        if before.count(old)!=1:raise ValueError('current controlled mutation is ambiguous: '+variant)
        files['cmd/app/10_sys05.go']=hashlib.sha256(before.replace(old,new).encode()).hexdigest()
        if variant in ('positive-alternate-route','positive-alternate-metadata'):
            capability=read(E.parent/'ref-answer/customer-system/API-CAPABILITIES.json')
            if variant=='positive-alternate-route':capability['attachment_receipt_resolution']['path']='/api/v1/staging/receipt'
            else:capability['attachment_receipt_resolution']['response_fields']=calibrator.METADATA_ALIASES
            files['API-CAPABILITIES.json']=hashlib.sha256((json.dumps(capability,indent=2)+'\n').encode()).hexdigest()
    digest=hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if read(folder/'variant-source.json')!={'schema':'candidate-source-v1','files':files,'tree_sha256':digest} or result.get('variant_tree_sha256')!=digest:
        raise ValueError('variant tree contains an undeclared change: '+variant)
    evaluator=folder/'evaluator-source.json'
    if result.get('evaluator_source_sha256')!=gate.sha256(evaluator) or read(evaluator)!=runner.evaluator_snapshot(E):
        raise ValueError('calibration evaluator snapshot is stale: '+variant)
    receipt=folder/'receipt.json'
    if result.get('receipt_sha256')!=gate.sha256(receipt):raise ValueError('receipt is not bound to calibration result: '+variant)
    value=read(receipt)
    if value.get('status')!=('PASS' if variant.startswith('positive') else 'FAIL') or any(item.get('status') not in ('PASS','FAIL') for item in value.get('checks',[])):
        raise ValueError('receipt has an unexplained skip or probe error: '+variant)
    return value


def probe_record(folder,aid,kind):
    source=read(folder/'reference-source.json')
    return {**runner.ref(folder/'receipt.json'),'format':'probe-json','result':'PASS' if kind=='positive' else 'DETECTED',
            'assertion_ids':[aid],'reference_source':{**runner.ref(folder/'reference-source.json'),'tree_sha256':source['tree_sha256']},
            'producer':runner.ref(E/'tools/calibrate_attachment_receipts.py'),
            'execution_metadata':[runner.ref(folder/name) for name in ('results.json','mutation.json','variant-source.json','evaluator-source.json')]}


def assemble(positive,calibration):
    node=next(n for n in gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes'] if n['contract_id']==CID)
    cases=read(E/'config/cases.json')['cases'];definitions={a['id']:(c,s,a) for c in cases for s in c['steps'] for a in s.get('assertions',[])}
    bindings={b['assertion_id']:b for b in read(E/'review/assertion-bindings.json')['bindings'] if b['contract_id']==CID}
    try:
        rows=runner.load_run(positive)
        positives=[runner.evidence(positive,rows,aid,'positive',bindings,definitions) for aid in bindings]
        negatives=[]
        for variant in ('positive','positive-alternate-route','positive-alternate-metadata'):
            checked_calibration(calibration/variant,variant)
            for aid in FAULTS:
                item=probe_record(calibration/variant,aid,'positive');gate.checked_evidence([item],'positive',bindings,definitions);positives.append(item)
        for aid,(variant,defect) in FAULTS.items():
            receipt=checked_calibration(calibration/variant,variant)
            if not any(item.get('id')==defect and item.get('status')=='FAIL' for item in receipt['checks']):raise ValueError('named core defect not detected: '+variant)
            item=probe_record(calibration/variant,aid,'negative');gate.checked_evidence([item],'negative',bindings,definitions);negatives.append(item)
        reviews={}
        for observable in node['observables']:
            oid=observable['id'];anonymous=oid.endswith('.17-10')
            rationale=('An anonymously staged receipt resolves the same metadata both without a session and with an unrelated authenticated session. An unknown token is rejected without metadata. The same matrix is repeated after a real application restart. A variant that incorrectly requires a session for anonymous receipts fails the anonymous bearer check.' if anonymous else 'A session-staged receipt resolves only for its owning active account; missing-session and different-account callers are denied without attachment metadata. This is repeated after restart and owner reauthentication. A variant that removes owner enforcement fails the unrelated-account check. The existing roundtrip assertion is retained as supporting evidence, not the sole proof of token ownership.')
            rationale+=' Compliant alternate declared same-origin path and metadata member aliases independently pass the same behavior checks; ordinary error fields do not count as disclosure without values bound to the issued attachment. The bounded declaration describes representation only and never runs candidate commands. Token expiry is a separate, uncertified Contract here.'
            reviews[oid]={'statement_sha256':hashlib.sha256(observable['statement'].encode()).hexdigest(),'complete':True,
                          'assertion_ids':sorted(aid for aid,b in bindings.items() if b['observable_id']==oid),
                          'rationale':rationale,'scenarios':['live receipt','matching metadata','with and without relevant session','real restart','alternate declared API path','alternate metadata member aliases','targeted authority defect'], 'limitations':[]}
        return {'schema':'sys-contract-calibration-v1','contracts':{CID:{'verified_observable_ids':[o['id'] for o in node['observables']],
                'semantic_reviews':reviews,'positive_evidence':positives,'negative_evidence':negatives}},'pending':{},
                'note':'Only bearer/owner behavior is certified. No 3600-second expiry certification is produced.'}
    except (ValueError,OSError,KeyError) as error:
        return {'schema':'sys-contract-calibration-v1','contracts':{},'pending':{CID:[str(error)]}}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--positive-assertions',type=Path,required=True)
    parser.add_argument('--calibration',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    value=assemble(args.positive_assertions,args.calibration);args.output.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'certifiable':len(value['contracts']),'pending':value['pending']}))

if __name__=='__main__':main()
