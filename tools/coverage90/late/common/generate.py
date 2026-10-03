#!/usr/bin/env python3
import json,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
sys.path.insert(0,str(BASE.parent));from build import TASKS,inventory
sys.path.insert(0,str(ROOT/'tools/coverage90'));from integrate import assertions
old=json.loads((ROOT/'compressed-chains/05_AUT-CUMULATIVE/evaluation/config/cases.json').read_text())
amap={a['id']:(c,a) for c in old['cases'] for a in assertions(c)}
# Explicit reviewed observations: these are bounded slices, not complete global proofs.
reuse={
'1.1':['base.source-root'],
'1.2':['base.health-status','prod.vocab.top-fields'],
'2.1':['aut-expanded-unauthenticated-get-workflows.status','aut-expanded-unauthenticated-get-workflows.payload'],
'2.2':['cov90.aut.unauthorized.GET./api/v1/admin/workflows.487','cov90.aut.unauthorized.error./api/v1/admin/workflows.488'],
'2.3':['cov90.cmp.navigation.scope.207'],
'2.4':['cov90.cmp.page.direct.scope.208'],
'2.5':['cov90.sys.profile.platform-admin.secrets','cov90.sys.audit.secrets','base.public-credentials'],
'2.6':['cov90.data.profile.type.unchanged.473'],
'2.7':['cov90.aut.failed-record-transaction.state-atomic.618'],
'2.9':['cov90.data.record.stable-id.289'],
'2.10':['cov90.sys.audit.immutable-PATCH','cov90.sys.audit.immutable-DELETE'],
'2.11':['cov90.aut.http-accepted.oauth-request.282'],
'2.12':['cov90.aut.http-accepted.actual-posts.281'],
}
# Resolve the semantically named native outputs without guessing builder serial suffixes.
for loc,ids in reuse.items():
 for i,aid in enumerate(ids):
  if aid not in amap:
   stem=aid.rsplit('.',1)[0];matches=[x for x in amap if x.rsplit('.',1)[0]==stem]
   if len(matches)==1:ids[i]=matches[0]
   else:raise ValueError((loc,aid,matches))
cases=[];links=[]
for task in TASKS:
 stage=task.split('_')[1].split('-')[0];inv=inventory(ROOT/f'specification-first/episodes/C311-REF-{stage}/R/work-order.md')
 for loc,ids in reuse.items():
  if loc not in inv:continue
  for aid in ids:links.append({'source_task':task,'locator':loc,'case_id':amap[aid][0]['id'],'assertion_id':aid,'scope_claim':'bounded inherited scenario only','reuse_reason':'Reviewed predicate correspondence; '+amap[aid][1].get('rule',aid),'semantic_complete':False})
 notes={'FED':'6','RPT':'9','WEB':'9','C311':'5','OPS':'4'}[stage]
 # Discover FED's notes numbering from current text, never silently bind a wrong section.
 for loc,row in inv.items():
  if 'The delivered tree MUST contain `DELIVERY-NOTES.md`' in row['text']:notes=loc.split('.')[0]
 frame={'FED':'7','RPT':'10','WEB':'10','C311':'6','OPS':'5'}[stage]
 for loc,row in inv.items():
  if 'The product MUST launch' in row['text']:frame=loc.split('.')[0]
 for suffix,ids in {'1':['base.compose-file','base.compose-transport'],'2':['base.origin-transport'],'3':['base.outage-status','base.health-db-field'],'4':['cov90-sys-bridge-ops-city-runtime.outcome']}.items():
  loc=frame+'.'+suffix
  if loc not in inv:continue
  for aid in ids:links.append({'source_task':task,'locator':loc,'case_id':amap[aid][0]['id'],'assertion_id':aid,'scope_claim':'bounded observable; runtime draft fixture may block','reuse_reason':'Same specified runtime/public operation check: '+amap[aid][1].get('rule',aid)})
 for name,rows in [
  ('utc',[('instant',['2.8'],'Public help updated_at is a real RFC3339 UTC instant (Z/+00:00); nonUTC and malformed values fail.')]),
  ('delivery-notes',[('exists',[notes+'.1'],'Nonempty root DELIVERY-NOTES.md'),('commands',[notes+'.2'],'Actual nonempty build/test/launch/health/migration command declarations; syntax checked, not executed as arbitrary shell.'),('trace',[notes+'.3'],'Published provision-evidence mappings cite valid current workorder provisions; this is a bounded mapping-list check, not certification of every verification command.'),('limits',[notes+'.4'],'Published operational limitations have explanatory descriptions; absence of inventory does not imply none.')])]:
  cid='late-'+stage.lower()+'-common-'+name;aas=[]
  for key,locs,rule in rows:
   aid=cid+'.'+key;aas.append({'id':aid,'type':'json','contract':'invariant','source':{'kind':'response_json'},'matcher':{'predicate':'.assertions['+json.dumps(aid)+'].status=="PASS"'},'rule':rule})
   links.extend({'source_task':task,'locator':loc,'case_id':cid,'assertion_id':aid} for loc in locs if loc in inv)
  cases.append({'id':cid,'source_task':task,'stage':'late-common','applies_to':['candidate','B','ref'],'depends_on':[],'fixture_ids':[],'steps':[{'op':'external_case','adapter':'runtime/late/common/probe.py','scenario':name,'assertions':aas}]})
(BASE/'bundle.json').write_text(json.dumps({'cases':cases,'links':links},ensure_ascii=False,indent=2)+'\n')
