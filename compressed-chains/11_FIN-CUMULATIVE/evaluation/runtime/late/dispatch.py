#!/usr/bin/env python3
"""Allowlisted version-bound adapter dispatch with complete per-assertion receipts."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ALLOW={'runtime/late/fin/probe.py':('python3',),'runtime/late/common/probe.py':('python3',),'runtime/late/fed_rpt/probe.py':('python3',),'runtime/late/c311_ops/probe.py':('python3',),'runtime/late/web/browser_adapter.mjs':('node',)}
def load(p):return json.loads(p.read_text())
def collect(case):
    for s in case['steps']:
        for step in (s.get('requests',[]) if s.get('op')=='sequence' else [s]):
            yield from step.get('assertions',[])
def bindings(root):
    repo=root.parents[2]
    r=subprocess.run(['ruby','-ryaml','-rjson','-e','puts JSON.generate(YAML.load_file(ARGV[0]))',str(root.parent/'R/contract-dag.yaml')],capture_output=True,text=True,check=True)
    dag=json.loads(r.stdout)
    for source in dag['behavior_sources']:
        path=repo/source['resolved_path']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=source['sha256']:raise ValueError('authoritative workorder changed: '+source['task_id'])
    own=next(s for s in dag['behavior_sources'] if s['task_id']==dag['task_id'])
    if hashlib.sha256((root.parent/'R/work-order.md').read_bytes()).hexdigest()!=own['sha256']:raise ValueError('local source snapshot differs from authoritative source')
    return {s['task_id']:s['sha256'] for s in dag['behavior_sources']}
def validate(root):
    bindings(root)
    cases=load(root/'config/cases.json')['cases'];manifest=load(root/'config/manifest.json');byid={c['id']:c for c in cases};seen=set();scenarios={}
    for c in cases:
        deps=c.get('depends_on',[])
        if any(d not in seen for d in deps):raise ValueError(f'{c["id"]}: non-topological/missing dependency')
        seen.add(c['id'])
        for s in c['steps']:
            if s.get('op') not in ['external_case','browser']:continue
            name=s['adapter'];path=root/name
            if name not in ALLOW or not path.is_file():raise ValueError('adapter not allowlisted/present: '+name)
            if manifest['evaluator_artifacts_sha256'].get(name)!=hashlib.sha256(path.read_bytes()).hexdigest():raise ValueError('unpinned adapter '+name)
            if name not in scenarios:
                engine=shutil.which(ALLOW[name][0])
                if not engine:raise ValueError('validation dependency absent: '+ALLOW[name][0])
                r=subprocess.run([engine,str(path),'--list-scenarios'],capture_output=True,text=True,timeout=20)
                if r.returncode:raise ValueError('scenario registry failed '+name+' '+r.stderr[:300])
                scenarios[name]=json.loads(r.stdout)
            if s['scenario'] not in scenarios[name]:raise ValueError('unimplemented scenario: '+s['scenario'])
            # Native adapter must identify actual test bodies, not file existence.
            ids=[a['id'] for a in s['assertions']]
            if len(ids)!=len(set(ids)):raise ValueError('duplicate native assertions')
    print('late adapter dispatch/source dependencies: valid')
def run(args):
    step=load(args.step_json);root=args.evaluation;name=step['adapter'];ids=[a['id'] for a in step['assertions']]
    def blocked(reason):return {'status':'blocked','assertions':{id:{'status':'BLOCKED','reason':reason} for id in ids}}
    if name not in ALLOW:raise ValueError('adapter not allowlisted')
    engine=shutil.which(ALLOW[name][0])
    if not engine:return blocked('missing adapter runtime '+ALLOW[name][0])
    argv=[engine,str(root/name),'--base-url',args.base_url,'--scenario',step['scenario'],'--step-json',str(args.step_json),'--context-json',str(args.context_json)]
    descriptors={}
    context_env=load(args.context_json).get('env',{})
    for key in ['EVAL_LATE_BINDINGS','EVAL_WEB_UI_PROFILE','LATE_C311_OPS_FIXTURE_JSON','FIN_EVALUATOR_PROFILE_JSON']:
        value=context_env.get(key) or os.environ.get(key)
        if value:
            path=Path(value)
            if not path.is_file():return blocked('fixture descriptor absent: '+key)
            descriptors[key]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    try:r=subprocess.run(argv,capture_output=True,text=True,timeout=step.get('budget_seconds',180))
    except subprocess.TimeoutExpired:return blocked('adapter observation budget exhausted; product SLA not asserted')
    if r.returncode:raise ValueError('adapter rejected operation or crashed (exit '+str(r.returncode)+')')
    obj=json.loads(r.stdout);results=obj.get('assertions',{})
    if set(results)!=set(ids):raise ValueError('missing/extra adapter assertion receipts')
    if any(v.get('status') not in ['PASS','FAIL','BLOCKED','NOT_EVALUATED'] for v in results.values()):raise ValueError('invalid receipt status')
    for key,binding in descriptors.items():
        path=Path(binding['path'])
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=binding['sha256']:return blocked('fixture descriptor changed during execution: '+key)
    obj['fixture_descriptor_bindings']={k:{'sha256':v['sha256']} for k,v in descriptors.items()}
    obj['implementation_sha256']=hashlib.sha256((root/name).read_bytes()).hexdigest()
    return obj

def main():
    p=argparse.ArgumentParser();p.add_argument('--evaluation',type=Path,required=True);p.add_argument('--validate',action='store_true');p.add_argument('--binding-check',action='store_true');p.add_argument('--base-url');p.add_argument('--step-json',type=Path);p.add_argument('--context-json',type=Path);a=p.parse_args()
    if a.binding_check:print(json.dumps(bindings(a.evaluation)));return 0
    if a.validate:validate(a.evaluation);return 0
    print(json.dumps(run(a),ensure_ascii=False));return 0
if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as e:print(str(e),file=sys.stderr);sys.exit(30)
