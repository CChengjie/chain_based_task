#!/usr/bin/env python3
"""Integrate reviewed executable bundles; preserve historical definitions and honest partial scope."""
import argparse, copy, hashlib, json, re, shutil, subprocess
from collections import defaultdict
from pathlib import Path
import yaml

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from evaluation_layout import path as evaluation_path, relative as evaluation_relative
ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
TASKS = ['03_DATA-CUMULATIVE', '04_CMP-CUMULATIVE', '05_AUT-CUMULATIVE']
def load(p): return json.loads(p.read_text())
def write(p, v): p.write_text(json.dumps(v, ensure_ascii=False, indent=2)+'\n')
def assertions(v):
    if isinstance(v, dict):
        for a in v.get('assertions', []): yield a
        for k, x in v.items():
            if k != 'assertions': yield from assertions(x)
    elif isinstance(v, list):
        for x in v: yield from assertions(x)
def walk(v):
    if isinstance(v,dict):
        yield v
        for x in v.values():yield from walk(x)
    elif isinstance(v,list):
        for x in v:yield from walk(x)
def isolate_destructive_cases(cases):
    """Keep an outage/recovery pair adjacent and final termination last.

    Reused cases are part of the assembled sequence too. Moving terminal
    cases only in the historical slice leaves a reused shutdown in the
    middle, while separating database outage from recovery poisons later
    healthy-runtime assertions.
    """
    ordered=list(cases)
    ids=[case['id'] for case in ordered]
    if 'base-database-down' in ids:
        if 'base-database-up' not in ids:
            raise ValueError('database outage case requires its recovery case')
        recovery=ordered.pop(ids.index('base-database-up'))
        outage=next(i for i,case in enumerate(ordered) if case['id']=='base-database-down')
        ordered.insert(outage+1,recovery)
    terminal=[]; regular=[]
    for case in ordered:
        (terminal if any(step.get('op')=='signal' for step in case['steps']) or 'shutdown' in case['id'] else regular).append(case)
    return regular+terminal
def bundle(cases, mapping, source=None):
    c = load(BASE/cases); c = c['cases'] if isinstance(c, dict) else c
    m = load(BASE/mapping)
    links = m.get('links', m.get('bindings', m.get('mappings', [])))+m.get('reuse_bindings',[])
    if 'assertions_by_source_locator' in m:
        links=[{'source_task':t,'locator':l,'assertion_id':a} for t,ls in m['assertions_by_source_locator'].items() for l,ids in ls.items() for a in ids]
    for link in links:
        link['source_task'] = link.get('source_task', link.get('task_id', source))
    return c, links
def integrate(task):
    stage = task.split('_')[1].split('-')[0]
    p=ROOT/'compressed-chains'/task; e=p/'evaluation'
    archive=evaluation_path(e, 'historical-before-coverage90')
    if not archive.exists():
        archive.mkdir()
        for name in ['cases.json','manifest.json','contract-evaluators.json','baseline.json','run.sh']:
            shutil.copy2(evaluation_path(e, name), archive/name)
        shutil.copy2(p/'R/contract-dag.yaml', archive/'contract-dag.yaml')
    # Rebuild from the preserved input snapshot so removed/superseded bundle
    # cases do not survive repeated integrations.
    c=load(archive/'cases.json'); m=load(archive/'manifest.json'); proj=load(archive/'contract-evaluators.json')
    dag=yaml.safe_load((archive/'contract-dag.yaml').read_text())
    packs=[bundle('foundation/cases.json','foundation/locator-map.json')]
    packs += [bundle('foundation/reuse-cases.json','foundation/locator-map.json')]
    if (BASE/'foundation/bridge-cases.json').exists():
        packs += [bundle('foundation/bridge-cases.json','foundation/locator-map.json')]
    packs += [bundle('data_cmp/DATA-cases.json','data_cmp/DATA-locator-map.json','03_DATA-CUMULATIVE')]
    if stage in ['CMP','AUT']:
        packs += [bundle('data_cmp/CMP-cases.json','data_cmp/CMP-locator-map.json','04_CMP-CUMULATIVE')]
    if stage=='AUT': packs += [bundle('aut/cases.json','aut/bindings.json','05_AUT-CUMULATIVE')]
    newcases=[]; links=[]
    for cs, ls in packs: newcases+=cs; links+=ls
    if (BASE/'common-bindings.json').exists():
        sources={s['task_id'] for s in dag['behavior_sources']}
        links += [l for l in load(BASE/'common-bindings.json')['links'] if l['source_task'] in sources]
    original={x['id']:x for x in load(archive/'cases.json')['cases']}
    reuse_ids={x['id'] for x in load(BASE/'foundation/reuse-cases.json')['cases']}
    # The later stage's precedence-reviewed matchers take priority over a
    # predecessor copy (for example extended catalogue/delivery-note schemas).
    newcases=[copy.deepcopy(original[x['id']]) if x['id'] in reuse_ids and x['id'] in original else x for x in newcases]
    superseded=[]
    if stage in ['CMP','AUT']:superseded.append('cov90-data-boundary-compose')
    if stage=='AUT':superseded.append('cov90-data-boundary-automation')
    newcases=[x for x in newcases if x['id'] not in superseded]
    links=list({(l['source_task'],l['locator'],l['assertion_id']):l for l in links}.values())
    password=m['runtime'].get('env_defaults',{}).get('SEED_STAFF_PASSWORD')
    if not password:
        # Passwords must follow candidate fixture contracts, never a new product rule.
        password={'DATA':'SysEval!Staff2026','CMP':'correct-password','AUT':'correct-password'}[stage]
    inherited_env=load(ROOT/'compressed-chains/03_DATA-CUMULATIVE/evaluation/config/manifest.json')['runtime']['env_defaults']
    for k,v in inherited_env.items():
        m['runtime']['env_defaults'].setdefault(k,v)
        if k not in m['runtime']['allowed_environment_keys']:m['runtime']['allowed_environment_keys'].append(k)
    m['runtime']['env_defaults']['SEED_STAFF_PASSWORD']=password
    newcases=json.loads(json.dumps(newcases).replace('__COV90_SEED_PASSWORD__',password).replace('correct-password',password).replace('{{env.APP_BASE_URL}}','{{generated.app_base_url}}'))
    for case in newcases:
        fixture_ready=[]
        for i,step in enumerate(walk(case['steps'])):
            request=step.get('request')
            if not isinstance(request,dict):continue
            for key in fixture_ready:
                if key not in step.setdefault('required_captures',[]):step['required_captures'].append(key)
            if request.get('fixture')=='workflow' and request['path'] in ['/_reset','/_control']:
                key='cov90-fixture-'+case['id']+'-'+str(i)
                if not step.get('assertions'):
                    step['assertions']=[{'id':key+'.protocol','type':'status','contract':'exact','hard':False,'source':{'kind':'http_status'},'matcher':{'status':200},'rule':'Evaluator workflow fixture acknowledges its controlled reset/configuration protocol; this is not a product requirement.'}]
                expected='reset' if request['path']=='/_reset' else 'configured'
                step.setdefault('captures',[]).append({'key':key,'source':'response_json','path':'if .status=="'+expected+'" then true else null end'})
                fixture_ready.append(key)
    # Builders regenerate serial suffixes. Reused bindings may follow a stable
    # assertion stem only when there is exactly one match in the same case.
    available={z['id']:z for z in c['cases']+newcases}
    present={a['id'] for z in available.values() for a in assertions(z)}
    unresolved=[]
    for link in links:
        if link['assertion_id'] in present:continue
        case=available.get(link.get('case_id'))
        stem=re.sub(r'\.\d+$','',link['assertion_id'])
        candidates=[a['id'] for a in assertions(case or {}) if re.sub(r'\.\d+$','',a['id'])==stem]
        if len(candidates)==1:
            link['previous_serial_assertion_id']=link['assertion_id'];link['assertion_id']=candidates[0]
        else:unresolved.append(link)
    newids={x['id'] for x in newcases}
    assert len(newids)==len(newcases), 'Duplicate bundle case IDs'
    oldcases=[x for x in c['cases'] if x['id'] not in newids]
    previous_scopes=dict(m['contract_scope'])
    mapped_ids={a for n in proj['nodes'] if not n['contract_id'].startswith('COV90-') for o in n['observables'] for a in o['assertion_ids']}|set(proj['controls']['assertion_ids'])
    c['cases']=isolate_destructive_cases(oldcases+newcases)
    for obj in walk(c):
        if 'poll_until' in obj:
            if isinstance(obj['poll_until'],str):obj['poll_until']={'predicate':obj['poll_until'],'max_seconds':obj.pop('poll_timeout_seconds',10) or 10,'status':200}
            obj['poll_until'].setdefault('status',200)
    # Reuse scenarios for literally identical inherited standing rules. Lettered
    # subclauses include the parent subject, preventing a generic '(a) MUST ...'
    # from being matched to an unrelated rule.
    source_text={};bytext=defaultdict(set)
    for source in dag['behavior_sources']:
        path=ROOT/source['resolved_path'];lines=path.read_text().splitlines()
        for o in dag['source_obligations']:
            s=o['source'];loc=s['locator'].split('#split-')[0]
            if s['task_id']!=source['task_id']:continue
            if 'line' not in s:continue
            text=' '.join(lines[s['line']-1:s['end_line']]).strip()
            text=re.sub(r'^\*\*[^*]+\*\*\s*','',text)
            parent=loc.split('(')[0]
            if '(' in loc:
                po=next((p for p in dag['source_obligations'] if p['source']['task_id']==s['task_id'] and p['source']['locator']==parent),None)
                if po:text=re.sub(r'^\*\*[^*]+\*\*\s*','',lines[po['source']['line']-1]).strip()+' '+text
            text=re.sub(r'\s+',' ',text)
            key=(s['task_id'],loc);source_text[key]=text
            if 'MUST' in text and len(text.split())>=8:bytext[text].add(key)
    aliases=[]
    for case in c['cases']:
        for a in assertions(case):
            refs=a.get('workorder_refs',[])
            for ref in refs:
                for loc in ref.get('provisions',[]):
                    original=(ref['task_id'],loc);text=source_text.get(original)
                    for target in sorted(bytext.get(text,set())):
                        if target!=original:aliases.append({'source_task':target[0],'locator':target[1],'assertion_id':a['id'],'case_id':case['id'],'reuse_reason':'literal source wording identical; tests cover the same observed slice, not all new capability operations','reused_from':{'task_id':original[0],'locator':original[1]}})
    # Bundled maps carry refs even where the assertion was previously untagged.
    for l in links[:]:
        text=source_text.get((l['source_task'],l['locator']))
        for target in sorted(bytext.get(text,set())):
            if target!=(l['source_task'],l['locator']):aliases.append({**l,'source_task':target[0],'locator':target[1],'reuse_reason':'literal source wording identical; partial scenario reuse only'})
    links=list({(l['source_task'],l['locator'],l['assertion_id']):l for l in links+aliases}.values())
    for case in c['cases']:
        for a in assertions(case):
            refs=defaultdict(set)
            for oldref in a.get('workorder_refs',[]):
                for loc in oldref.get('provisions',[oldref.get('locator')]):
                    if loc is not None:refs[oldref['task_id']].add(loc)
            for link in links:
                if link['assertion_id']==a['id']:refs[link['source_task']].add(link['locator'])
            if refs:a['workorder_refs']=[{'task_id':t,'provisions':sorted(ls)} for t,ls in sorted(refs.items())]
    for case in newcases:
        aids={a['id'] for a in assertions(case)}
        exact=[x for x in links if x['assertion_id'] in aids]
        for a in assertions(case):
            refs=defaultdict(set)
            for link in exact:
                if link['assertion_id']==a['id']: refs[link['source_task']].add(link['locator'])
            if refs: a['workorder_refs']=[{'task_id':t,'provisions':sorted(ls)} for t,ls in sorted(refs.items())]
        iscurrent=any(l['source_task']==task for l in exact)
        scope=previous_scopes.get(case['id'],'current' if iscurrent else 'inherited')
        iscurrent=scope=='current'
        m['contract_scope'][case['id']]=scope
        for k in ['current_cases','inherited_cases','control_cases']:
            m[k]=[x for x in m[k] if x!=case['id']]
        m[scope+'_cases'].append(case['id'])
        cid='COV90-'+case['id'].upper()
        refs=defaultdict(set)
        for l in exact: refs[l['source_task']].add(l['locator'])
        sr=[{'task_id':t,'artifact':'R/work-order.md','provisions':sorted(ls)} for t,ls in sorted(refs.items())]
        obs=[]; dobs=[]
        for a in assertions(case):
            if a['id'] in mapped_ids: continue
            oid=a['id']+'.observable'
            obs.append({'observable_id':oid,'statement':a.get('rule',a['id']),'evaluator_kind':'static' if a['type'] in ['path','hash'] else 'integration','assertion_ids':[a['id']]})
            dobs.append({'id':oid,'statement':a.get('rule',a['id'])})
        if not obs: continue
        proj['nodes']=[n for n in proj['nodes'] if n['contract_id']!=cid]
        proj['nodes'].append({'contract_id':cid,'title':case['id'],'scope':'delta' if iscurrent else 'inherited','weight':1,'prerequisites':[], 'coverage':'partial','aggregation':'all_observables','requirement_source_refs':sr,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':obs,'evidence_classes':['integration'],'evidence_strength':'medium','limitations':['Specific executable scenarios only; complete predicate closure and runtime calibration are reported separately.'],'unverified_observable_ids':[o['observable_id'] for o in obs],'coverage_reason':'Cases are implemented; complete semantic closure is not certified.'})
        dag['nodes']=[n for n in dag['nodes'] if n['contract_id']!=cid]
        dag['nodes'].append({'contract_id':cid,'title':case['id'],'outcome':'Source-linked executable scenarios; see case matcher and supplemental boundary index.','scope':'delta' if iscurrent else 'inherited','introduced_in_stage':stage.lower(),'weight':1,'weight_tier':'supporting','weight_rationale':'Source-linked scenario coverage without a claim of full semantic closure.','behavior_refs':sr,'observables':dobs})
        for obligation in dag['source_obligations']:
            s=obligation['source']
            if s['locator'] in refs.get(s['task_id'],set()) and cid not in obligation['target_ids']: obligation['target_ids'].append(cid)
    m['case_order']=[x['id'] for x in c['cases']]
    # Reused assertions keep their original evaluator and gain precise source
    # targets; one assertion is never registered twice for inflated scoring.
    assertion_nodes={a:n['contract_id'] for n in proj['nodes'] for o in n['observables'] for a in o['assertion_ids']}
    for l in links:
        cid=assertion_nodes.get(l['assertion_id'])
        if not cid:continue
        for nodes,key in [(dag['nodes'],'behavior_refs'),(proj['nodes'],'requirement_source_refs')]:
            n=next(n for n in nodes if n['contract_id']==cid)
            ref=next((r for r in n.get(key,[]) if r['task_id']==l['source_task']),None)
            if ref is None:n.setdefault(key,[]).append({'task_id':l['source_task'],'artifact':'R/work-order.md','provisions':[l['locator']]})
            elif l['locator'] not in ref['provisions']:ref['provisions'].append(l['locator'])
        for obligation in dag['source_obligations']:
            s=obligation['source']
            if (s['task_id'],s['locator'])==(l['source_task'],l['locator']) and cid not in obligation['target_ids']:obligation['target_ids'].append(cid)
    proj['topological_order']=[x for x in proj['topological_order'] if not x.startswith('COV90-')]+[n['contract_id'] for n in proj['nodes'] if n['contract_id'].startswith('COV90-')]
    for case in newcases:
        for step in case['steps']:
            if step.get('op')=='entrypoint':
                for key in step.get('environment',step.get('env',{})):
                    if key=='BUILD_VERSION' and key not in m['runtime']['allowed_environment_keys']:m['runtime']['allowed_environment_keys'].append(key)
            if step.get('op')=='startup_variant':
                for key in step.get('env',step.get('environment',{})):
                    if key not in m['runtime']['allowed_environment_keys']:m['runtime']['allowed_environment_keys'].append(key)
            for key in step.get('build_args',{}):
                if key=='BUILD_VERSION' and key not in m['runtime']['allowed_build_args']:m['runtime']['allowed_build_args'].append(key)
    (p/'R/contract-dag.yaml').write_text(yaml.safe_dump(dag,sort_keys=False,allow_unicode=True))
    proj['sources']['dag']['sha256']=hashlib.sha256((p/'R/contract-dag.yaml').read_bytes()).hexdigest()
    write(evaluation_path(e, 'cases.json'),c);write(evaluation_path(e, 'manifest.json'),m);write(evaluation_path(e, 'contract-evaluators.json'),proj)
    write(evaluation_path(e, 'coverage90-bindings.json'),{'schema':'coverage90-integrated-bindings-v1','task_id':task,'bindings':links,'semantic_complete':False})
    write(evaluation_path(e, 'coverage90-unresolved-bindings.json'),{'bindings':unresolved,'reason':'Absent or ambiguous assertion identities are not counted as direct case coverage.'})
    write(evaluation_path(e, 'coverage90-supersession.json'),{'removed_case_ids':superseded,'reason':'Later workorders serve compose/automation roots; earlier unserved-root 404 scenarios are withdrawn at those later stages. Source denominator remains visible.'})
    artifacts={evaluation_relative(e,k):v for k,v in m.get('evaluator_artifacts_sha256',{}).items()}; m['evaluator_artifacts_sha256']=artifacts
    m['contract_evaluators']=evaluation_relative(e,'contract-evaluators.json')
    for name in ['prepare_compose.py','compose_clock.py','fixture_payload.py','predicate_adapter.py','workflow_target.py','sys_case_adapter.py','sink-signature.rb','docs-observation.rb','notes_schema.rb','parse_delivery_notes.rb']:
        if (evaluation_path(e, name)).exists():artifacts[evaluation_relative(e,name)]=hashlib.sha256((evaluation_path(e, name)).read_bytes()).hexdigest()
    for file in (evaluation_path(e, 'sys_bridge')).glob('*') if (evaluation_path(e, 'sys_bridge')).exists() else []:
        if file.is_file():artifacts[str(file.relative_to(e))]=hashlib.sha256(file.read_bytes()).hexdigest()
    for file in (evaluation_path(e, 'foundation')).rglob('*'):
        if file.is_file() and '__pycache__' not in str(file):artifacts[str(file.relative_to(e))]=hashlib.sha256(file.read_bytes()).hexdigest()
    write(evaluation_path(e, 'manifest.json'),m)
    refresh={'DATA':'refresh-bindings.py','CMP':'refresh_definition_bindings.py','AUT':'refresh_expectations.py'}[stage]
    subprocess.run(['python3',str(evaluation_path(e, refresh))],check=True)
    print(task, 'added',len(newcases),'cases',sum(len(list(assertions(x))) for x in newcases),'assertions')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--tasks',nargs='+',default=TASKS)
    for t in ap.parse_args().tasks:integrate(t)
