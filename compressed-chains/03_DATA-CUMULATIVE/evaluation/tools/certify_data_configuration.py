#!/usr/bin/env python3
"""Assemble three configuration certifications from current real runner evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import build_projection as gate
import calibrate_data_configuration as calibration
import extend_data_configuration as author

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot


def ref(path):
    path=path.resolve()
    if not path.is_relative_to(E) or not path.is_file():
        raise ValueError('missing local evidence: '+str(path))
    return {'path':str(path.relative_to(E)),'sha256':gate.sha256(path)}


def load(folder, variant):
    metadata=json.loads((folder/'mutation.json').read_text())
    original=snapshot(E.parent/'ref-answer/customer-system')
    if metadata.get('variant')!=variant or json.loads((folder/'reference-source.json').read_text())!=original:
        raise ValueError('calibration does not bind the current reference')
    if metadata.get('calibrator_sha256')!=gate.sha256(Path(calibration.__file__)):
        raise ValueError('calibration tool changed')
    expected=dict(original['files'])
    fault=calibration.VARIANTS[variant]
    if fault:
        filename,before,after=fault
        path=E.parent/'ref-answer/customer-system/cmd/app'/filename
        source=path.read_text()
        if source.count(before)!=1:
            raise ValueError('mutation anchor no longer unique')
        expected['cmd/app/'+filename]=hashlib.sha256(source.replace(before,after).encode()).hexdigest()
        edit={'file':'cmd/app/'+filename,'before':before,'after':after,'original_sha256':gate.sha256(path),'mutant_sha256':expected['cmd/app/'+filename]}
        if metadata.get('edits')!=[edit]:
            raise ValueError('recorded fault differs from the fixed controlled mutation')
    elif metadata.get('edits')!=[]:
        raise ValueError('positive candidate has edits')
    changed={'schema':'candidate-source-v1','files':expected,
             'tree_sha256':hashlib.sha256(json.dumps(expected,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    if json.loads((folder/'variant-source.json').read_text())!=changed or metadata.get('variant_tree_sha256')!=changed['tree_sha256']:
        raise ValueError('candidate source includes unexplained changes')
    paths=list(folder.glob('*-candidate/assertions.jsonl'))
    if len(paths)!=1:
        raise ValueError('exactly one recorded runner execution is required')
    path=paths[0];summary=json.loads(path.with_name('summary.json').read_text())
    if summary.get('build_ok') is not True or summary.get('transport_ok') is not True or type(summary.get('cleanup_status')) is not int or summary['cleanup_status']!=0 or summary.get('error'):
        raise ValueError('run lacks successful build, transport, or cleanup')
    if summary.get('diagnostic_original_status',summary.get('status')) in ('CONFIG_ERROR','INFRA_ERROR'):
        raise ValueError('infrastructure/configuration failure cannot calibrate a product fault')
    for filename,wanted,flag in [('candidate-source.json',changed,'candidate_source'),('evaluator-source.json',evaluator_snapshot(E),'evaluator_source')]:
        actual=json.loads(path.with_name(filename).read_text())
        if actual!=wanted or summary.get(flag+'_unchanged') is not True or summary.get(flag+'_sha256')!=gate.sha256(path.with_name(filename)):
            raise ValueError('run does not bind unchanged current '+flag)
    rows=[json.loads(line) for line in path.read_text().splitlines() if line]
    if len({r['assertion_id'] for r in rows})!=len(rows):
        raise ValueError('duplicate assertion identities')
    outcomes=[{k:r.get(k) for k in ('assertion_id','scope','status','applicable')} for r in sorted(rows,key=lambda r:r['assertion_id'])]
    if summary.get('assertions_sha256')!=hashlib.sha256((json.dumps(outcomes,separators=(',',':'),ensure_ascii=False)+'\n').encode()).hexdigest():
        raise ValueError('runner summary does not bind assertion outcomes')
    return path,{r['assertion_id']:r for r in rows}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    runs={variant:load(args.evidence/variant,variant) for variant in calibration.VARIANTS}
    nodes={n['contract_id']:n for n in gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']}
    bindings={b['assertion_id']:b for b in json.loads((E/'review/assertion-bindings.json').read_text())['bindings']}
    definitions={a['id']:(c,s,a) for c in json.loads((E/'config/cases.json').read_text())['cases'] for s in c['steps'] for a in s.get('assertions',[])}
    def evidence(variant,aid,kind):
        path,rows=runs[variant];row=rows.get(aid,{})
        if row.get('status')!=('PASS' if kind=='positive' else 'FAIL'):
            raise ValueError('required '+kind+' result absent: '+aid)
        folder=args.evidence/variant
        item={**ref(path),'format':'assertions-jsonl','result':'PASS' if kind=='positive' else 'DETECTED',
              'assertion_ids':[aid],'observations':{aid:ref(Path(row['evidence']))},
              'reference_source':{**ref(folder/'reference-source.json'),'tree_sha256':snapshot(E.parent/'ref-answer/customer-system')['tree_sha256']},
              'evaluator_source':ref(path.with_name('evaluator-source.json')),'producer':ref(E/'run.sh'),
              'execution_metadata':[ref(path.with_name('summary.json')),ref(path.with_name('candidate-source.json')),
                                    ref(folder/'mutation.json'),ref(folder/'variant-source.json'),ref(Path(calibration.__file__))]}
        gate.checked_evidence([item],kind,{aid:bindings[aid]},definitions)
        return item
    contracts={}
    faults={'syntax':'rejects-valid-boundary','rejection':'accepts-invalid-input','diagnostic':'wrong-bootstrap-diagnostic','secrecy':'leaks-database-url'}
    for key in author.VALID:
        cid='DATA-CONFIG-'+key.replace('_','-');node=nodes[cid]
        positive,negative,reviews=[],[],{}
        for observable in node['observables']:
            oid=observable['id'];suffix=oid.rsplit('.',1)[-1]
            aids=sorted(aid for aid,b in bindings.items() if b['observable_id']==oid)
            if not aids:
                raise ValueError('observable has no current assertions: '+oid)
            positive.extend(evidence('positive',aid,'positive') for aid in aids)
            chosen=[aid for aid in aids if runs[faults[suffix]][1].get(aid,{}).get('status')=='FAIL']
            if not chosen:
                raise ValueError('core fault not detected for '+oid)
            negative.append(evidence(faults[suffix],chosen[0],'negative'))
            if key=='GATEWAY_SINK_SECRET' and suffix=='syntax':
                negative.append(evidence('secret-counts-bytes','data-config-gateway-sink-secret-invalid-31-unicode.syntax','negative'))
            scenarios=['Invalid '+name for name,_ in author.INVALID[key]]+['Valid '+name for name,_ in author.VALID[key]]
            reviews[oid]={'statement_sha256':hashlib.sha256(observable['statement'].encode()).hexdigest(),
                          'complete':True,'assertion_ids':aids,'limitations':[], 'scenarios':scenarios,
                          'rationale':'Controlled process startup checks independent valid and invalid values, listener state, exact one-object bootstrap diagnostics and runtime/input secrecy. The real temporary '+faults[suffix]+' product defect is rejected by an assertion owning this observable.'}
        contracts[cid]={'verified_observable_ids':[o['id'] for o in node['observables']],
                        'semantic_reviews':reviews,'positive_evidence':positive,'negative_evidence':negative}
    result=json.loads(args.output.read_text()) if args.output.exists() else {'schema':'sys-contract-calibration-v1','contracts':{}}
    result['contracts'].update(contracts)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'certifiable_contracts':len(contracts),'requires_projection_rebuild':True}))


if __name__=='__main__':
    main()
