#!/usr/bin/env python3
"""Run small declared case sets via each node's sole run.sh; not full release evidence."""
import argparse,concurrent.futures,hashlib,json,os,socket,subprocess
from collections import Counter
from pathlib import Path
from build import ROOT,TASKS
OUT=ROOT/'docs/evaluation-results/late-coverage90'
def candidate_hash(candidate):
 files=[f for f in candidate.rglob('*') if f.is_file() and 'reference-slice' not in f.parts and '.git' not in f.parts and (f.suffix in ['.go','.mod','.sum'] or f.name=='Dockerfile')]
 return hashlib.sha256(''.join(str(f.relative_to(candidate))+':'+hashlib.sha256(f.read_bytes()).hexdigest()+'\n' for f in sorted(files)).encode()).hexdigest()
def run(task,role):
 e=ROOT/'compressed-chains'/task/'evaluation';stage=task.split('_')[1].split('-')[0].lower();registry=json.loads((e/'config/cases.json').read_text())
 chosen=['late-'+stage+'-common-utc','late-'+stage+'-common-delivery-notes']
 external=next((c['id'] for c in registry['cases'] if any(s.get('op')=='external_case' and '/common/' not in s['adapter'] for s in c['steps']) and c['id'] in json.loads((e/'config/manifest.json').read_text())['current_cases']),None)
 if external:chosen.append(external)
 path=ROOT/'compressed-chains'/task/role/'customer-system';ev=e/'evidence'/('late-diagnostic-'+role);ev.mkdir(parents=True,exist_ok=True)
 with socket.socket() as probe:
  probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
 env={**os.environ,'C311_EVAL_PORT':str(port),'EVAL_CASE_IDS':','.join(chosen),'EVIDENCE_ROOT':str(ev)}
 version={f:hashlib.sha256((e/f).read_bytes()).hexdigest() for f in ['run.sh','config/cases.json','config/manifest.json','config/contract-evaluators.json']}
 before=candidate_hash(path)
 r=subprocess.run(['bash',str(e/'run.sh'),'--candidate',str(path)],env=env,cwd=ROOT,stdout=(ev/'run.log').open('w'),stderr=subprocess.STDOUT)
 summary_files=sorted(ev.glob('*/summary.json'),key=lambda f:f.stat().st_mtime)
 summary=json.loads(summary_files[-1].read_text()) if summary_files else {}
 assertions=summary_files[-1].parent/'assertions.jsonl' if summary_files else None
 rows=[json.loads(line) for line in assertions.read_text().splitlines()] if assertions and assertions.exists() else []
 selected=set(chosen);counts=Counter(x['status'] for x in rows if x.get('case_id') in selected)
 return {'task_id':task,'candidate_role':role,'entrypoint':'evaluation/run.sh','selected_cases':chosen,'full_evidence':False,'exit_code':r.returncode,'status':summary.get('status'),'assertion_counts_selected':dict(counts),'lifecycle':[{'assertion_id':x['assertion_id'],'status':x['status']} for x in rows if x.get('case_id')=='lifecycle'],'cleanup_status':summary.get('cleanup_status'),'definition_sha256':version,'candidate_code_sha256':before,'candidate_code_scope':'Go/module/Dockerfile excluding reference-slice; not full distributed candidate fingerprint','candidate_unchanged':before==candidate_hash(path),'summary':str(summary_files[-1].relative_to(ROOT)) if summary_files else None}
def main():
 p=argparse.ArgumentParser();p.add_argument('--tasks',nargs='+',default=[t for t in TASKS if 'WEB' not in t]);p.add_argument('--roles',nargs='+',default=['ref-answer','B']);p.add_argument('--workers',type=int,default=1);a=p.parse_args();OUT.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
  jobs=[pool.submit(run,t,r) for t in a.tasks for r in a.roles];results=[]
  for job in concurrent.futures.as_completed(jobs):
   row=job.result();results.append(row);print(row['task_id'],row['candidate_role'],row['status'],row['assertion_counts_selected'],flush=True);(OUT/'diagnostic-summary.json').write_text(json.dumps({'scope':'small diagnostic subset, not release/full calibration','runs':sorted(results,key=lambda x:(x['task_id'],x['candidate_role']))},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
