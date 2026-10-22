#!/usr/bin/env python3
"""Certify inherited configuration only from current, clean, exact mutant receipts."""
import argparse
import hashlib
import json
from pathlib import Path

import certify_configuration as common
import extend_inherited_configuration as author
import calibrate_inherited_configuration as calibrator

E=Path(__file__).resolve().parents[1]


def negative_run(mutation_path):
    metadata=json.loads(mutation_path.read_text());variant=mutation_path.parent.name
    if variant not in calibrator.VARIANTS or metadata.get('variant')!=variant:raise ValueError('unknown inherited mutation')
    if metadata.get('calibrator_sha256')!=common.gate.sha256(Path(calibrator.__file__)) or metadata.get('author_sha256')!=common.gate.sha256(Path(author.__file__)):
        raise ValueError('stale inherited calibration producer')
    reference=common.snapshot(E.parent/'ref-answer/customer-system')
    if json.loads(mutation_path.with_name('reference-source.json').read_text())!=reference or metadata.get('reference_tree_sha256')!=reference['tree_sha256']:
        raise ValueError('mutant is based on different current whole reference source')
    expected={**reference['files']};records=metadata.get('edits',[]);edits=calibrator.edits(variant)
    if len(records)!=len(edits):raise ValueError('mutant edit inventory differs from current calibrator')
    for recorded,(filename,before,after,helper) in zip(records,edits):
        original=(E.parent/'ref-answer/customer-system/cmd/app'/filename).read_text()
        changed=calibrator.changed_text(original,before,after,helper)
        wanted={'file':filename,'before':before,'after':after,'appended_helper':helper,
                'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'mutant_sha256':hashlib.sha256(changed.encode()).hexdigest()}
        if recorded!=wanted:raise ValueError('mutant differs from exact current declared source edit')
        expected['cmd/app/'+filename]=wanted['mutant_sha256']
    changed=json.loads(mutation_path.with_name('variant-source.json').read_text())
    digest=hashlib.sha256(json.dumps(expected,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if changed.get('files')!=expected or changed.get('tree_sha256')!=digest or metadata.get('variant_tree_sha256')!=digest:
        raise ValueError('mutant has undeclared whole-source changes')
    if metadata.get('selected_case_ids')!=calibrator.selected_cases(variant):raise ValueError('mutation case selection differs from current calibrator')
    paths=list(mutation_path.parent.glob('*-candidate/assertions.jsonl'))
    if len(paths)!=1:raise ValueError('mutant lacks exactly one runner receipt')
    return variant,paths[0],common.load_run(paths[0],changed)


def assemble(positive_paths,negative_roots,semantic_review,targets=None):
    nodes={n['contract_id']:n for n in common.gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']}
    cases=json.loads((E/'config/cases.json').read_text())['cases']
    definitions={a['id']:(c,s,a) for c in cases for s in c['steps'] for a in s.get('assertions',[])}
    bindings={b['assertion_id']:b for b in json.loads((E/'review/assertion-bindings.json').read_text())['bindings']}
    runs=[];negatives={};rejected=[]
    for path in positive_paths:
        try:runs.append((path,common.load_run(path)))
        except ValueError as error:rejected.append(str(error))
    for root in negative_roots:
        for path in root.glob('*/mutation.json'):
            try:
                variant,receipt,rows=negative_run(path);negatives.setdefault(variant,[]).append((receipt,rows))
            except (ValueError,OSError,KeyError) as error:rejected.append(str(path)+': '+str(error))
    certified={};pending={}
    for cid in targets or [author.identity(key) for key in author.KEYS]:
        key=cid.removeprefix('CURRENT-BASE-INVALID-');node=nodes[cid]
        reasons=[];positive=[];negative=[];reviews={}
        owned={aid for aid,b in bindings.items() if b['contract_id']==cid}
        required_positive={author.valid_case(key,label)+'.accepted' for label,_ in author.VALID[key]}
        if not required_positive<=owned:reasons.append('independent valid input scenarios are not all bound')
        for aid in owned:
            if aid.startswith('core.invalid.'):
                suffix=aid.rsplit('.',1)[-1];expected={'form':'syntax','exit':'rejection','diagnostic':'diagnostic','stream':'diagnostic','secret':'secrecy','runtime-secrets':'secrecy','input-value':'secrecy'}.get(suffix)
                if expected and bindings[aid]['observable_id']!=author.observable(key,expected):reasons.append('wrong inherited assertion owner: '+aid)
        for suffix in author.SUFFIXES:
            oid=author.observable(key,suffix);observable=next(o for o in node['observables'] if o['id']==oid)
            aids=sorted(aid for aid in owned if bindings[aid]['observable_id']==oid)
            review=semantic_review.get('contracts',{}).get(cid,{}).get(oid,{})
            if review.get('statement_sha256')!=hashlib.sha256(observable['statement'].encode()).hexdigest() or review.get('complete') is not True or review.get('limitations')!=[] or not review.get('rationale') or not review.get('scenarios'):
                reasons.append('complete current semantic review missing: '+oid)
            if set(review.get('assertion_ids',[]))!=set(aids):reasons.append('semantic review differs from current owned assertion inventory: '+oid)
            reviews[oid]=review
            for aid in aids:
                found=None
                for path,rows in runs:
                    try:found=common.evidence(path,rows,aid,'positive',bindings,definitions);break
                    except ValueError:continue
                if found:positive.append(found)
                else:reasons.append('current PASS evidence missing: '+aid)
            faults={'syntax':['accepts-invalid-inherited-input' if key=='HTTP_METRICS' else 'rejects-valid-inherited-boundary'],
                    'rejection':['accepts-invalid-inherited-input'],'diagnostic':['wrong-bootstrap-diagnostic'],
                    'secrecy':['bootstrap-leaks-credentials','bootstrap-leaks-database-password']+([] if key in author.PLAIN else ['bootstrap-leaks-invalid-input'])}[suffix]
            for fault in faults:
                found=None
                for path,rows in negatives.get(fault,[]):
                    for aid in aids:
                        if suffix=='syntax' and key!='HTTP_METRICS' and aid not in required_positive:continue
                        if suffix=='syntax' and key=='HTTP_METRICS' and aid!='base.invalid-http_metrics':continue
                        if suffix=='rejection' and not aid.endswith(('.rejection','.rejected','.exit')):continue
                        if suffix=='diagnostic' and not aid.endswith('.diagnostic'):continue
                        if suffix=='secrecy' and not aid.endswith(('.secrecy','.secret','.runtime-secrets','.input-value')) and not aid.startswith('base.diag-value-'):continue
                        try:found=common.evidence(path,rows,aid,'negative',bindings,definitions);break
                        except ValueError:continue
                    if found:break
                if found:negative.append(found)
                else:reasons.append('named core defect missing from owner '+oid+': '+fault)
        if reasons:pending[cid]=sorted(set(reasons))
        else:certified[cid]={'verified_observable_ids':[o['id'] for o in node['observables']],
                            'semantic_reviews':reviews,'positive_evidence':positive,'negative_evidence':negative}
    return {'schema':'sys-contract-calibration-v1','contracts':certified,'pending':pending,'rejected_runs':rejected,
            'note':'Inherited identities and semantics are unchanged; only actual current complete observations can be certified. No coverage status is edited.'}


def review_template():
    nodes=common.gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']
    bindings=json.loads((E/'review/assertion-bindings.json').read_text())['bindings']
    return {'contracts':{n['contract_id']:{o['id']:{'statement_sha256':hashlib.sha256(o['statement'].encode()).hexdigest(),'complete':False,
            'assertion_ids':sorted(b['assertion_id'] for b in bindings if b['observable_id']==o['id']),
            'rationale':'','scenarios':[],'limitations':['Current semantic completeness review required.']} for o in n['observables']}
            for n in nodes if n['contract_id'] in {author.identity(key) for key in author.KEYS}}}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--positive-assertions',type=Path,action='append',default=[])
    parser.add_argument('--negative-root',type=Path,action='append',default=[]);parser.add_argument('--semantic-review',type=Path)
    parser.add_argument('--review-template',action='store_true');parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.review_template:result=review_template()
    else:
        if not args.semantic_review:parser.error('--semantic-review required')
        result=assemble(args.positive_assertions,args.negative_root,json.loads(args.semantic_review.read_text()))
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'certifiable_contracts':0 if args.review_template else len(result.get('contracts',{})),'pending':len(result.get('pending',{})),'rejected_runs':len(result.get('rejected_runs',[])),'template':args.review_template}))


if __name__=='__main__':main()
