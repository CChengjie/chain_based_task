"""Generate an auditable current-workorder ledger without promoting aggregate case links."""
import re,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent.parent;source=p.parent/'R/work-order.md';lines=source.read_text().splitlines(keepends=True); loc={};current=None;table=False;header=False
for i,line in enumerate(lines,1):
 m=re.match(r'^\*\*(\d+\.\d+)\*\*',line)
 if m:current=m[1];loc[current]=i;table='Each row is independently addressable' in line;header=table;continue
 m=re.match(r'^\*\*\(([a-z])\)\*\*',line)
 if m and current:loc[current+'('+m[1]+')']=i
 if table and line.startswith('|'):
  if header:header=False;continue
  cells=[x.strip() for x in line.split('|') if x.strip()]
  if len(cells)>1 and not re.fullmatch('-+',cells[0]):loc[current+'['+cells[0].replace('`','')+']']=i
inv=json.loads((p / 'review/expanded-case-inventory.json').read_text());attached={}
for row in inv:attached.setdefault(row['source_locator'],[]).append(row)
# Include exact source-tagged engine and corrected legacy assertions; do not expand aggregate owners.
for case in json.loads((p / 'config/cases.json').read_text())['cases']:
 if case['id'].startswith('aut-expanded-'):continue
 for step in case['steps']:
  groups=step['requests'] if step.get('op')=='sequence' else [step]
  for group in groups:
   for assertion in group.get('assertions',[]):
    for reference in assertion.get('source',{}).get('provisions',[]):
     if reference.get('task_id')!=p.parent.name:continue
     attached.setdefault(reference['locator'],[]).append({'case_id':case['id'],'assertion_ids':[assertion['id']]})
starts=sorted(set(loc.values()));rows=[]
for key,line in loc.items():
 end=next((x-1 for x in starts if x>line),len(lines));text=''.join(lines[line-1:end]);cases=attached.get(key,[])
 rows.append({'locator':key,'source':{'path':'R/work-order.md','sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'line':line,'end_line':end,'text':text,'text_sha256':hashlib.sha256(text.encode()).hexdigest()},'review_status':'scoped_boundary_probes' if cases else 'requires_assertion_review','case_ids':[c['case_id'] for c in cases],'assertion_ids':[a for c in cases for a in c['assertion_ids']],'coverage':'partial' if cases else 'not_reviewed','required_assertion_set_complete':False,'missing_assertions':['Full source-span predicate decomposition, all mandatory partitions and required fixture observations have not been independently certified.'],'needed_capability':('Existing request/definition fixtures cover listed probes; aggregate workflow requirements remain open.' if cases else 'Review exact source predicates against current case registry; runtime/annex and execution-engine fixtures may be needed.')})
result={'schema':'workorder-scoped-assertion-review-v1','task_id':p.parent.name,'scope':'main_workorder_only','source_locator_count':len(rows),'direct_new_case_locator_count':sum(bool(r['case_ids']) for r in rows), 'direct_scope_note':'All current exact source-tagged assertions, including corrected legacy and engine probes; aggregate links are excluded','fully_certified_locator_count':0,'rows':rows,'limitations':['Independent source locator denominator includes numbered provisions, lettered children and declared table rows, but annex and inherited sources are separate.','This ledger only reviews new probes. Existing projection aggregate links must not automatically mark all locator predicates fully executable.']}
(p / 'review/locator-assertion-review.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(result['source_locator_count'],result['direct_new_case_locator_count'])
