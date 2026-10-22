#!/usr/bin/env python3
"""Certify five inherited obligations from current run and targeted real mutants."""
import argparse
import hashlib
import json
from pathlib import Path
import build_projection as gate
from certify_publication import runner_source_binding, tree, tree_hash
import calibrate_public_api
import calibrate_public_foundation
import calibrate_shutdown
from evaluator_source import snapshot as evaluator_snapshot
E=Path(__file__).resolve().parents[1]
TARGETS={
 'CURRENT-PROD-UNKNOWN-HELP':('unknown-help-success','Unknown help key returns 404, NOT_FOUND, nonempty message and retryable=false; a temporary product returning 200 is rejected.'),
 'CURRENT-PROD-MISSING-LANGUAGE':('missing-language-error-code','Missing language is rejected with the exact status/error/message/retryable/field/code for anonymous and authenticated preference operations; wrong REQUIRED code is rejected.'),
 'CURRENT-PROD-UNSUPPORTED-LANGUAGE':('unsupported-language-error-code','Unsupported and lowercase language are rejected with required validation details; wrong INVALID_VALUE code is rejected.'),
 'CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS':('wrong-status-label','Each required status has exactly one entry with exact EN/ES/VI catalogue label and fallback language; both wrong labels and duplicate statuses are rejected.'),
 'CURRENT-OPS-SHUTDOWN-FINAL':(None,'SIGTERM refuses new requests and exits within ten seconds for both a completing and a persistently blocked request; a product delaying shutdown beyond ten seconds is rejected.'),
 'UNTESTED-01_FND-CUMULATIVE-9.2':(None,'A real language preference request is observed waiting inside PostgreSQL before SIGTERM, then completes after the lock is released; immediate HTTP connection closure is rejected.'),
}

def ref(path):
 path=path.resolve()
 if not path.is_relative_to(E):raise ValueError('evidence outside evaluator')
 return {'path':str(path.relative_to(E)),'sha256':gate.sha256(path)}

def validate_calibration(path):
 folder=path.parent;result=json.loads((folder/'results.json').read_text())
 if result.get('schema')!='sys-public-calibration-v2' or result.get('variant')!=folder.name or result.get('status') not in ('PASS','DETECTED'):
  raise ValueError('calibration execution metadata is missing or incomplete')
 if result.get('cleanup')!={'compose':True,'network':True}:raise ValueError('calibration cleanup did not complete')
 current_evaluator=evaluator_snapshot(E)
 if (result.get('evaluator_unchanged') is not True or result.get('reference_unchanged') is not True
     or json.loads((folder/'evaluator-source.json').read_text())!=current_evaluator
     or result.get('evaluator_source_sha256')!=current_evaluator['tree_sha256']):
  raise ValueError('calibration evaluator or reference changed during execution')
 probe=E/'runtime'/('sys_foundation_probe.py' if path.name=='shutdown.json' else 'semantic_matrix.py')
 if result.get('probe_sha256')!=gate.sha256(probe) or result['probe_sha256']!=gate.sha256(folder.parent/'executed-probe.py'):
  raise ValueError('calibration probe differs from current source')
 producers=[module for module in (calibrate_public_api,calibrate_public_foundation,calibrate_shutdown)
            if folder.name in module.VARIANTS and path.stem==('shutdown' if module is calibrate_shutdown else 'semantic')]
 if not producers:raise ValueError('calibration variant has no current controlled execution producer')
 for field,name,sources in (('calibrator_sha256','executed-calibrator.py',producers),
                            ('harness_sha256','executed-harness.py',[calibrate_public_api])):
  archived=gate.sha256(folder.parent/name)
  if result.get(field)!=archived or archived not in {gate.sha256(Path(module.__file__)) for module in sources}:
   raise ValueError('calibration source differs from current controlled execution: '+name)
 baseline=json.loads((folder/'reference-tree.json').read_text());current=tree(E.parent/'ref-answer/customer-system')
 if baseline!=current or result.get('original_product_hashes')!=current:raise ValueError('calibration product differs from current tree')
 variants={**calibrate_public_api.VARIANTS,**calibrate_public_foundation.VARIANTS,**calibrate_shutdown.VARIANTS}
 if folder.name not in variants:raise ValueError('unknown controlled mutation')
 filename,before,after=variants[folder.name]
 if folder.name=='positive':filename=result['mutation_file'].removeprefix('cmd/app/')
 module='cmd/app/'+filename
 mutation=json.loads((folder/'mutation.json').read_text())
 if mutation!={'before':before,'after':after} or result.get('mutation_sha256')!=gate.sha256(folder/'mutation.json'):
  raise ValueError('calibration changed the named controlled fault')
 original=(E.parent/'ref-answer/customer-system'/module).read_text()
 if before and before not in original:raise ValueError('calibration mutation anchor no longer exists')
 changed=original.replace(before,after) if before else original
 expected=dict(current);expected[module]=hashlib.sha256(changed.encode()).hexdigest()
 if result.get('mutation_file')!=module or result.get('variant_product_hashes')!=expected or json.loads((folder/'variant-tree.json').read_text())!=expected:
  raise ValueError('calibration has unexplained candidate modifications')
 if result.get('original_module_sha256')!=current[module] or result.get('variant_module_sha256')!=expected[module]:
  raise ValueError('calibration mutated module hash mismatch')
 receipt=json.loads(path.read_text());observed=result.get('probe_results',{}).get(path.stem,{})
 if observed.get('sha256')!=gate.sha256(path) or observed.get('status')!=str(receipt.get('status')).upper():
  raise ValueError('calibration receipt was not the recorded executed result')
 metadata=[folder/name for name in ('results.json','reference-tree.json','variant-tree.json','evaluator-source.json','mutation.json','city-startup.log','build.log','cleanup.log','network-cleanup.log')]
 metadata += [folder.parent/name for name in ('executed-probe.py','executed-calibrator.py','executed-harness.py')]
 if any(not p.is_file() or not p.stat().st_size for p in metadata):raise ValueError('calibration execution evidence missing')
 return {'evaluator_source':ref(folder/'evaluator-source.json'),'reference_source':{**ref(folder/'reference-tree.json'),'tree_sha256':tree_hash(current)},'producer':ref(probe),'execution_metadata':[ref(p) for p in metadata]}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--positive-assertions',type=Path,required=True);p.add_argument('--negative-root',type=Path,required=True);p.add_argument('--shutdown-negative',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 source_binding=runner_source_binding(a.positive_assertions)
 nodes={n['contract_id']:n for n in gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())['nodes']}
 cases=json.loads((E/'config/cases.json').read_text())['cases']
 definitions={a['id']:(c,s,a) for c,s,a in gate.case_assertions(cases)}
 bindings=json.loads((E/'review/assertion-bindings.json').read_text())['bindings'];by_id={b['assertion_id']:b for b in bindings}
 rows={r['assertion_id']:r for r in (json.loads(line) for line in a.positive_assertions.read_text().splitlines() if line.strip())}
 updates={}
 for cid,(mutant,rationale) in TARGETS.items():
  node=nodes[cid];positive=[];negative=[];reviews={}
  for o in node['observables']:
   aids=[b['assertion_id'] for b in bindings if b['observable_id']==o['id']]
   for aid in aids:
    row=rows.get(aid)
    if not row or row.get('status')!='PASS':raise ValueError('current assertion did not pass: '+aid)
    record={**ref(a.positive_assertions),'format':'assertions-jsonl','result':'PASS','assertion_ids':[aid],'observations':{aid:ref(Path(row['evidence']))},**source_binding,'producer':ref(E/'run.sh')}
    gate.checked_evidence([record],'positive',{aid:by_id[aid]},definitions);positive.append(record)
   selected=[aid for aid in aids if definitions[aid][1].get('op')=='sys_probe']
   paths=[a.negative_root/mutant/'semantic.json'] if mutant else [a.shutdown_negative.parent.parent/('late-sigterm' if cid=='CURRENT-OPS-SHUTDOWN-FINAL' else 'immediate-close')/'shutdown.json']
   if cid=='CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS':paths.append(a.negative_root/'duplicate-status/semantic.json')
   for path in paths:
    detected=False
    for aid in selected:
     record={**ref(path),**validate_calibration(path),'format':'probe-json','result':'DETECTED','assertion_ids':[aid]}
     try:gate.checked_evidence([record],'negative',{aid:by_id[aid]},definitions)
     except ValueError:continue
     negative.append(record);detected=True;break
    if not detected:raise ValueError('core mutant not detected by owner: '+str(path))
   reviews[o['id']]={'statement_sha256':hashlib.sha256(o['statement'].encode()).hexdigest(),'complete':True,'assertion_ids':aids,'rationale':rationale,'scenarios':[rationale],'limitations':[]}
  updates[cid]={'verified_observable_ids':[o['id'] for o in node['observables']],'semantic_reviews':reviews,'positive_evidence':positive,'negative_evidence':negative}
 value=json.loads(a.output.read_text()) if a.output.exists() else {'schema':'sys-contract-calibration-v1','contracts':{}}
 value['contracts'].update(updates);a.output.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
 print('Verified evidence for '+str(len(updates))+' inherited Contracts; regenerate projection to apply certification.')
if __name__=='__main__':main()
