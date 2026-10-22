#!/usr/bin/env python3
"""Rebind fixed SYS runner declarations to DATA without copying certifications.

Old DATA cases remain inventoried; unresolved replacements are coverage gaps,
not removals on the basis of a product result. Run only before DATA case authoring.
"""
import copy
import hashlib
import json
from pathlib import Path

E=Path(__file__).resolve().parents[1]
SOURCE=E.parents[1]/'02_SYS-CUMULATIVE/evaluation'
ARCHIVE=E/'evidence/data-upgrade-20261016T131713+0800/evaluation-before'

def read(root,name):return json.loads((root/'config'/name).read_text())
def write(path,value):path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
def objects(value):
    if isinstance(value,dict):
        yield value
        for child in value.values():yield from objects(child)
    elif isinstance(value,list):
        for child in value:yield from objects(child)

def main():
    original=read(ARCHIVE,'cases.json'); inherited=read(SOURCE,'cases.json'); source_ids={c['id'] for c in inherited['cases']}
    preserved={'data-served-roots','data-unserved-roots','data-startup-configuration-variants',
               'cov90-data-local-origin-foreign','cov90-data-local-origin-missing'}
    preserved.update(c['id'] for c in original['cases'] if c['id'].startswith('data-expanded-protected-'))
    preserved.update('data-expanded-sink-'+variant for variant in ('invalid','expired','future','tampered','missing','missing-signature','invalid-hex','missing-timestamp'))
    preserved.update('cov90-data-boundary-'+name for name in ('system','compose','automation','federation','discovery','city311','gateway','documentation'))
    cases=copy.deepcopy(inherited)
    cases['task_id']='03_DATA-CUMULATIVE'
    for case in cases['cases']:
        case['scope']='inherited'
        for item in objects(case['steps']):
            request=item.get('request')
            if isinstance(request,dict):request['data_preconditions']=True
    data=[];ledger=[]
    for case in original['cases']:
        assertions=[item for item in objects(case['steps']) if 'matcher' in item and 'id' in item]
        refs=[ref for item in assertions for ref in item.get('workorder_refs',[])]
        entry={'case_id':case['id'],'old_assertion_ids':[a['id'] for a in assertions],
               'source_refs':refs,'replacement_assertion_ids':[], 'certification':'not_certified'}
        if case['id'] in source_ids:
            entry.update(disposition='replaced',reason='Same inherited case identity uses the repaired SYS evaluator body with DATA request preconditions; no prior active status carried forward.',replacement_assertion_ids=[item['id'] for c in cases['cases'] if c['id']==case['id'] for item in objects(c['steps']) if 'matcher' in item and 'id' in item])
        elif case['id'] in preserved:
            migrated=copy.deepcopy(case);migrated['scope']='current'
            if case['id'].startswith('cov90-data-local-origin-'):
                migrated['depends_on']=[]
                for item in objects(migrated['steps']):
                    if 'request' in item:
                        item['request']['path']='/api/v1/session'
                        item['request']['body']=json.dumps({'login_identifier':'platform.admin','password':'SysEval!Staff2026'})
            data.append(migrated)
            entry.update(disposition='preserved',reason='Normative route, signature rejection, configuration, or local Origin boundary can be observed without the old shared session/token fixtures.',replacement_assertion_ids=entry['old_assertion_ids'])
        else:
            entry.update(disposition='replacement_pending',reason='Legacy DATA implementation-specific or shared-state check requires clause review and a bound new data_probe assertion; remains an explicit coverage gap until that binding exists.',coverage_gap=True)
        ledger.append(entry)
    # Keep final long-horizon and network-window observations after all new data
    # cases; DATA authoring can use the same insertion point.
    manifest=read(SOURCE,'manifest.json');old_manifest=read(ARCHIVE,'manifest.json')
    manifest.update(task_id='03_DATA-CUMULATIVE',predecessor='02_SYS-CUMULATIVE')
    source_order=manifest['case_order'];tail=[cid for cid in source_order if cid in ('complete-real-time-lifetimes','complete-network-observation')]
    manifest['case_order']=[cid for cid in source_order if cid not in tail]+[c['id'] for c in data]+tail
    cases['cases'].extend(data)
    manifest['inherited_cases']=[c['id'] for c in inherited['cases']]
    manifest['current_cases']=[c['id'] for c in data]
    manifest['contract_scope']={c['id']:c['scope'] for c in cases['cases']}
    manifest['runtime']['env_defaults'].update({'OIDC_CLIENT_ID':'data-eval-client','OIDC_CLIENT_SECRET':'DATA-EVAL-oidc-secret-8932','SAML_ENTITY_ID':'urn:data:eval:sp'})
    manifest['runtime']['fixed_environment']={}
    # Hash refresh is deliberately deferred until all DATA sources/projection and
    # case extensions have been finalized by the coordinating task.
    manifest['evaluator_artifacts_sha256']={str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((E/'runtime').rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
    manifest.pop('input_sources_sha256',None)
    write(E/'config/cases.json',cases);write(E/'config/manifest.json',manifest)
    write(E/'config/policy.json',read(SOURCE,'policy.json'))
    write(E/'review/data-case-migration.json',{'schema':'data-case-migration-v1','source':'evidence/data-upgrade-20261016T131713+0800/evaluation-before/config/cases.json','old_case_count':len(original['cases']),'entries':ledger,'coverage_rule':'replacement_pending entries remain unverified; never infer acceptance from their absence in the executable inventory'})
    print(json.dumps({'inherited_cases':len(inherited['cases']),'preserved_data_cases':len(data),'replacement_pending':sum(x['disposition']=='replacement_pending' for x in ledger)}))

if __name__=='__main__':main()
