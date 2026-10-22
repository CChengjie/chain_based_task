#!/usr/bin/env python3
"""Assemble SYS configuration certification only from clean real runner receipts.

No coverage state is edited. Missing positives, a collateral mutant failure, an
infrastructure/configuration error, or incomplete semantic review leaves the
Contract in `pending`; the normal projection gate still validates this output.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import build_projection as gate
import extend_configuration_acceptance as author

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot
FAULTS={'syntax':'rejects-valid-boundary','rejection':'accepts-invalid-sys-input',
        'diagnostic':'wrong-bootstrap-diagnostic','secrecy':'bootstrap-leaks-credentials'}
FORM_KEYS={'SESSION_SECRET','MAIL_SMTP_ADDR','MAIL_SENDER','OIDC_ISSUER_URL','SAML_METADATA_URL'}


def ref(path):
    path=path.resolve()
    if not path.is_relative_to(E):raise ValueError('receipt is outside evaluation')
    return {'path':str(path.relative_to(E)),'sha256':gate.sha256(path)}


def assertion_digest(rows):
    # run.sh binds the canonical outcome projection, not raw JSONL bytes.
    outcomes=[{key:row.get(key) for key in ('assertion_id','scope','status','applicable')}
              for row in sorted(rows,key=lambda row:row['assertion_id'])]
    return hashlib.sha256((json.dumps(outcomes,separators=(',',':'),ensure_ascii=False)+'\n').encode()).hexdigest()


def load_run(path, expected_source=None):
    summary_path=path.with_name('summary.json')
    if not summary_path.is_file():raise ValueError('missing runner summary: '+str(path))
    summary=json.loads(summary_path.read_text())
    actual=summary.get('diagnostic_original_status',summary.get('status'))
    if actual in ('CONFIG_ERROR','INFRA_ERROR') or summary.get('error'):
        raise ValueError('run has an infrastructure/evaluator error: '+str(path))
    if summary.get('build_ok') is not True or summary.get('transport_ok') is not True:
        raise ValueError('run did not build and reach the product: '+str(path))
    if type(summary.get('cleanup_status')) is not int or summary['cleanup_status']!=0:
        raise ValueError('run lacks successful cleanup: '+str(path))
    source_path=path.with_name('candidate-source.json')
    if not source_path.is_file() or summary.get('candidate_source_unchanged') is not True or summary.get('candidate_source_sha256')!=gate.sha256(source_path):
        raise ValueError('run lacks unchanged hash-bound whole candidate source: '+str(path))
    current_source=expected_source if expected_source is not None else snapshot(E.parent/'ref-answer/customer-system')
    if json.loads(source_path.read_text())!=current_source:
        raise ValueError('run is based on a different current reference source: '+str(path))
    evaluator_path=path.with_name('evaluator-source.json')
    if not evaluator_path.is_file() or summary.get('evaluator_source_unchanged') is not True or summary.get('evaluator_source_sha256')!=gate.sha256(evaluator_path):
        raise ValueError('run lacks unchanged hash-bound evaluator source: '+str(path))
    if json.loads(evaluator_path.read_text())!=evaluator_snapshot(E):
        raise ValueError('run used a different current evaluator or probe: '+str(path))
    rows=[json.loads(line) for line in path.read_text().splitlines() if line]
    if len({row['assertion_id'] for row in rows})!=len(rows):raise ValueError('duplicate assertion IDs')
    if summary.get('assertions_sha256')!=assertion_digest(rows):
        raise ValueError('runner summary does not bind assertion outcomes: '+str(path))
    return {row['assertion_id']:row for row in rows}


def evidence(path, rows, aid, kind, bindings, definitions):
    row=rows.get(aid)
    if not row or row.get('status')!=('PASS' if kind=='positive' else 'FAIL'):
        raise ValueError('required '+kind+' outcome absent: '+aid)
    if not row.get('evidence'):raise ValueError('assertion lacks observation: '+aid)
    source_path=path.with_name('candidate-source.json') if kind=='positive' else path.parent.parent/'reference-source.json'
    source=json.loads(source_path.read_text())
    item={**ref(path),'format':'assertions-jsonl','result':'PASS' if kind=='positive' else 'DETECTED',
          'reference_source':{**ref(source_path),'tree_sha256':source['tree_sha256']},
          'producer':ref(E/'run.sh'),
          'evaluator_source':ref(path.with_name('evaluator-source.json')),
          'execution_metadata':[ref(path.with_name('summary.json')),ref(path.with_name('candidate-source.json')),ref(path.with_name('evaluator-source.json'))],
          'assertion_ids':[aid],'observations':{aid:ref(Path(row['evidence']))}}
    gate.checked_evidence([item],kind,{aid:bindings[aid]},definitions)
    return item


def assemble(positive_paths, negative_roots, semantic_review, targets=None):
    nodes={node['contract_id']:node for node in gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']}
    cases=json.loads((E/'config/cases.json').read_text())['cases']
    definitions={a['id']:(c,s,a) for c in cases for s in c['steps'] for a in s.get('assertions',[])}
    bindings={b['assertion_id']:b for b in json.loads((E/'review/assertion-bindings.json').read_text())['bindings']}
    runs=[];rejected_runs=[]
    for path in positive_paths:
        try:runs.append((path,load_run(path)))
        except ValueError as error:rejected_runs.append(str(error))
    negatives={}
    for root in negative_roots:
        for mutation_path in root.glob('*/mutation.json'):
            variant=mutation_path.parent.name
            mutation=json.loads(mutation_path.read_text())
            if not mutation.get('before') or not mutation.get('after') or mutation['before']==mutation['after']:
                rejected_runs.append('missing actual source mutation: '+str(mutation_path));continue
            source_root=E.parent/'ref-answer/customer-system/cmd/app'
            source_files=[mutation]+mutation.get('additional_files',[])
            if any(item.get('original_sha256')!=gate.sha256(source_root/item['file']) for item in source_files):
                rejected_runs.append('mutant is based on a different current reference source: '+str(mutation_path));continue
            reconstructed=True
            for item in source_files:
                original=(source_root/item['file']).read_text()
                before,after=item.get('before'),item.get('after')
                if before is not None:
                    if not isinstance(before,str) or not before or not isinstance(after,str) or original.count(before)!=1:
                        reconstructed=False;break
                    original=original.replace(before,after)
                original+=item.get('appended_helper') or ''
                if hashlib.sha256(original.encode()).hexdigest()!=item.get('mutant_sha256'):
                    reconstructed=False;break
            if not reconstructed:
                rejected_runs.append('recorded mutant does not match its declared source edit: '+str(mutation_path));continue
            reference_path=mutation_path.with_name('reference-source.json');variant_path=mutation_path.with_name('variant-source.json')
            if not reference_path.is_file() or not variant_path.is_file():
                rejected_runs.append('mutant lacks whole source manifests: '+str(mutation_path));continue
            reference=json.loads(reference_path.read_text());changed=json.loads(variant_path.read_text())
            if reference!=snapshot(E.parent/'ref-answer/customer-system') or reference.get('tree_sha256')!=mutation.get('reference_tree_sha256'):
                rejected_runs.append('mutant is based on a different current reference source: '+str(mutation_path));continue
            expected_files={**reference['files'],**{'cmd/app/'+item['file']:item.get('mutant_sha256') for item in source_files}}
            expected_digest=hashlib.sha256(json.dumps(expected_files,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            if changed.get('files')!=expected_files or changed.get('tree_sha256')!=expected_digest or mutation.get('variant_tree_sha256')!=expected_digest:
                rejected_runs.append('mutant source differs from its declared exact patch: '+str(mutation_path));continue
            if mutation.get('calibrator_sha256')!=gate.sha256(E/'tools/calibrate_configuration_complete.py'):
                rejected_runs.append('mutant producer is stale or not hash-bound: '+str(mutation_path));continue
            for path in mutation_path.parent.glob('*-candidate/assertions.jsonl'):
                try:negatives.setdefault(variant,[]).append((path,load_run(path,changed)))
                except ValueError as error:rejected_runs.append(str(error))
    contracts={};pending={}
    for cid in targets or [author.identity(key) for key in author.KEYS]:
        key=cid.removeprefix('SYS-CONFIG-').replace('-','_')
        node=nodes[cid];reasons=[];positives=[];detected=[];reviews={}
        required_positive={f'config-valid-{key.lower().replace("_","-")}-{label}.accepted' for label,_ in author.VALID[key]}
        owned={aid for aid,binding in bindings.items() if binding['contract_id']==cid}
        if not required_positive<=owned:
            reasons.append('independent valid boundary assertions have not all been integrated')
        # These are corrections of broad old mappings, not a second scoring rule.
        for aid in owned:
            if aid.startswith('core.invalid.') and aid.endswith(('.form','.exit','.stream')):
                suffix={'.form':'.syntax','.exit':'.rejection','.stream':'.diagnostic'}[next(s for s in ('.form','.exit','.stream') if aid.endswith(s))]
                if not bindings[aid]['observable_id'].endswith(suffix):reasons.append('legacy assertion owner remains incorrect: '+aid)
        for observable in node['observables']:
            oid=observable['id'];suffix=oid.rsplit('.',1)[-1]
            aids=sorted(aid for aid in owned if bindings[aid]['observable_id']==oid)
            review=semantic_review.get('contracts',{}).get(cid,{}).get(oid,{})
            expected_hash=hashlib.sha256(observable['statement'].encode()).hexdigest()
            if review.get('statement_sha256')!=expected_hash or review.get('complete') is not True or review.get('limitations')!=[] or not review.get('rationale') or not review.get('scenarios'):
                reasons.append('complete current semantic review missing: '+oid)
            if set(review.get('assertion_ids',[]))!=set(aids):reasons.append('semantic review does not cover exact current assertion inventory: '+oid)
            reviews[oid]=review
            for aid in aids:
                found=None
                for path,rows in runs:
                    try:found=evidence(path,rows,aid,'positive',bindings,definitions);break
                    except ValueError:continue
                if found:positives.append(found)
                else:reasons.append('current PASS evidence missing: '+aid)
            faults=[FAULTS[suffix]]
            if suffix=='secrecy':
                faults.append('bootstrap-leaks-database-password')
                if key in FORM_KEYS:faults.append('bootstrap-leaks-invalid-input')
            for fault in faults:
                found=None
                for path,rows in negatives.get(fault,[]):
                    for aid in aids:
                        if suffix=='syntax' and not (aid in required_positive):continue
                        if suffix=='rejection' and not aid.endswith(('.rejection','.rejected','.exit')):continue
                        if suffix=='diagnostic' and not aid.endswith('.diagnostic'):continue
                        if suffix=='secrecy' and not aid.endswith(('.secrecy','.secret','.runtime-secrets','.input-value')):continue
                        try:found=evidence(path,rows,aid,'negative',bindings,definitions);break
                        except ValueError:continue
                    if found:break
                if found:detected.append(found)
                else:reasons.append('named core defect not detected by owner '+oid+': '+fault)
        if reasons:pending[cid]=sorted(set(reasons));continue
        contracts[cid]={'verified_observable_ids':[o['id'] for o in node['observables']],
                        'semantic_reviews':reviews,'positive_evidence':positives,'negative_evidence':detected}
    return {'schema':'sys-contract-calibration-v1','contracts':contracts,'pending':pending,'rejected_runs':rejected_runs,
            'note':'Only contracts with every current observable reviewed and clean actual positive/negative receipts are included; projection rebuild remains mandatory.'}


def review_template():
    nodes=gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']
    bindings=json.loads((E/'review/assertion-bindings.json').read_text())['bindings']
    return {'contracts':{node['contract_id']:{o['id']:{'statement_sha256':hashlib.sha256(o['statement'].encode()).hexdigest(),
             'complete':False,'assertion_ids':sorted(b['assertion_id'] for b in bindings if b['observable_id']==o['id']),
             'rationale':'','scenarios':[],'limitations':['Semantic review is required; a passing run is not a semantic completeness proof.']}
             for o in node['observables']} for node in nodes if node['contract_id'] in {author.identity(key) for key in author.KEYS}}}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--positive-assertions',type=Path,action='append',default=[])
    parser.add_argument('--negative-root',type=Path,action='append',default=[]);parser.add_argument('--semantic-review',type=Path)
    parser.add_argument('--review-template',action='store_true');parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.review_template:value=review_template()
    else:
        if not args.semantic_review:parser.error('--semantic-review is required')
        value=assemble(args.positive_assertions,args.negative_root,json.loads(args.semantic_review.read_text()))
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'certifiable_contracts':len(value.get('contracts',{})) if not args.review_template else 0,
                      'pending':len(value.get('pending',{})),'template':args.review_template}))


if __name__=='__main__':main()
