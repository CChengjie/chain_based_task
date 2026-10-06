#!/usr/bin/env python3
"""Concrete document/public instant predicates, independent of candidate internals."""
import argparse,json,re,subprocess,urllib.request,urllib.error,datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from rfc3339 import parse_rfc3339
SCENARIOS=['utc','delivery-notes']
def run(base,scenario,step,ctx):
 out={}
 def record(key,status,reason):
  aid=next(a['id'] for a in step['assertions'] if a['id'].endswith('.'+key));out[aid]={'status':status,'reason':reason}
 candidate=Path(ctx['candidate'])
 if scenario=='utc':
  try:
   req=urllib.request.urlopen(base+'/api/v1/public/help/public_request_submission',timeout=10)
   b=json.loads(req.read());s=b.get('updated_at','');valid=bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)',s))
   if valid:parse_rfc3339(s)
   record('instant','PASS' if valid else 'FAIL','Observe public help updated_at UTC/RFC3339 representation')
  except (urllib.error.HTTPError,ValueError,TypeError):record('instant','FAIL','Required accepted public help operation/instant invalid')
  except (OSError,urllib.error.URLError):record('instant','BLOCKED','Candidate transport unavailable')
 else:
  notes=candidate/'DELIVERY-NOTES.md';text=notes.read_text() if notes.is_file() else ''
  record('exists','PASS' if text.strip() else 'FAIL','Root delivery document must be nonempty')
  if not text.strip():
   for key in ['commands','trace','limits']:record(key,'BLOCKED','No delivery document to inspect')
  else:
   # Accept structured YAML or purpose-labelled Markdown command declarations;
   # never impose an unrequired document format or a shell execution command.
   data={}
   parser=Path(ctx['evaluation'])/'runtime/parse_delivery_notes.rb'
   r=subprocess.run(['ruby',str(parser),str(notes)],capture_output=True,text=True)
   if r.returncode==0:
    try:data=json.loads(r.stdout)
    except ValueError:pass
   # AUT requires exactly eight YAML keys; FED commands may therefore be
   # documented in prose alongside the inherited block. Read missing purposes
   # from Markdown without replacing or relaxing an explicit YAML declaration.
   for key in ['build','test','launch','health','migration']:
    if data.get(key+'_command'):continue
    m=re.search(r'(?im)^\s*(?:[-*]\s*)?'+key+r'(?:_command| command|s)?\s*:\s*`?([^\n`]+)',text)
    if m:data[key+'_command']=m[1].strip()
   keys=['build_command','test_command','launch_command','health_command','migration_command']
   values=[data.get(k) for k in keys]
   values[3]=values[3] or data.get('health_endpoint');values[4]=values[4] or data.get('migrations')
   good=all(isinstance(v,str) and v.strip() for v in values)
   record('commands','PASS' if good else ('FAIL' if data else 'BLOCKED'),'Nonempty declared commands/health endpoint inspected individually, all five required purposes')
   src=Path(ctx['evaluation']).parent/'R/work-order.md';locs=set(re.findall(r'^\*\*(\d+\.\d+)\*\*',src.read_text(),re.M))
   evidence=data.get('provision_evidence',[]);good=isinstance(evidence,list) and bool(evidence)
   for row in evidence:
    if not isinstance(row,dict):good=False;continue
    refs=row.get('provisions',[]);refs=refs if isinstance(refs,list) else [refs]
    good=good and bool(refs) and all(str(l).split('(')[0].split('[')[0] in locs for l in refs) and isinstance(row.get('evidence'),str) and bool(row['evidence'].strip())
   record('trace','PASS' if good else ('FAIL' if data.get('provision_evidence') is not None else 'BLOCKED'),'Published delivery-specific verification evidence uses valid current workorder provision references')
   limits=data.get('limitations',data.get('operational_limitations'))
   if isinstance(limits,list) and limits and all(isinstance(l,str) and bool(l.strip()) for l in limits):record('limits','PASS','Explicit described limitations inventory; exhaustive completeness not certified')
   elif re.search(r'(?im)^#+\s*(?:operational )?limitations?\b',text) and re.split(r'(?im)^#+\s*(?:operational )?limitations?\b',text)[-1].strip():record('limits','PASS','Described limitations section; exhaustive completeness not certified')
   else:record('limits','BLOCKED','No explanatory operational limitation inventory or explicit statement found')
 return {'status':'fail' if any(v['status']=='FAIL' for v in out.values()) else 'blocked' if any(v['status']=='BLOCKED' for v in out.values()) else 'pass','assertions':out}
def main():
 p=argparse.ArgumentParser();p.add_argument('--list-scenarios',action='store_true');p.add_argument('--base-url');p.add_argument('--scenario');p.add_argument('--step-json');p.add_argument('--context-json');a=p.parse_args()
 if a.list_scenarios:print(json.dumps(SCENARIOS));return
 print(json.dumps(run(a.base_url,a.scenario,json.loads(Path(a.step_json).read_text()),json.loads(Path(a.context_json).read_text()))))
if __name__=='__main__':main()
