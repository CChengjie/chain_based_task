#!/usr/bin/env python3
"""Reviewed main-workorder scenarios; inherited universal rules are integrated separately."""
import json
from pathlib import Path
OUT=Path(__file__).resolve().parent
CASES=[]; LINKS=[]
def case(task, name, rows, contract='relational'):
    cid='late-'+task.lower()+'-'+name
    assertions=[]
    for key, locs, expected in rows:
        aid=cid+'.'+key
        a={'id':aid,'type':'json','contract':contract,'hard':False,'source':{'kind':'response_json','provisions':[{'task_id':task,'artifact':'R/work-order.md','locator':loc} for loc in locs]},'matcher':({'operator':'equal','left':{'kind':'response','path':'.assertions['+json.dumps(aid)+'].status'},'right':{'kind':'literal','value':'PASS'}} if contract=='relational' else {'predicate':'.assertions['+json.dumps(aid)+'].status=="PASS"'}),'rule':expected,'scope_claim':'specific_observed_scenarios_only'}
        assertions.append(a)
        LINKS.extend({'source_task':task,'locator':loc,'case_id':cid,'assertion_id':aid} for loc in locs)
    CASES.append({'id':cid,'stage':'late-native-workorder','applies_to':['candidate','B','ref'],'depends_on':[],'steps':[{'op':'external_case','adapter':'runtime/late/c311_ops/probe.py','scenario':task+':'+name,'assertions':assertions}],'scope':'Partial concrete scenario; not full annex closure.'})
C='09_C311-CUMULATIVE'; O='10_OPS-CUMULATIVE'
case(C,'service-request',[
 ('create',['3.1'],'Source-valid authenticated service request creates durable SUBMITTED record, retrievable through the shared API.'),
 ('replay',['2.9'],'Equivalent replay retains business identifier and original response; no second request.'),
 ('invalid',['2.6','2.7'],'Missing mandatory summary fails validation and cannot overwrite the committed request.'),
])
case(C,'accepted-surfaces',[
 ('records',['3.2'],'New service request is observable through the accepted Compose record surface, with source-case mapping.'),
 ('workflow',['3.4'],'City311 fixture workflow is inspectable through accepted workflow definition and execution surfaces.'),
 ('report',['3.5'],'City311 fixture report is inspectable through accepted report catalogue and builder surfaces.'),
])
case(C,'callback',[
 ('signature',['4.3','4.3(a)'],'Invalid signature leaves request status/version unchanged.'),
 ('version',['4.3(b)'],'Stale external version cannot mutate committed request.'),
 ('order',['4.3(c)'],'Out-of-order event is rejected without changing current committed state.'),
 ('replay',['4.3(d)','4.3(e)'],'Valid duplicate event is acknowledged without duplicate transition or side effects.'),
])
case(C,'external-observation',[
 ('mapping',['4.1'],'Initiating mapping request appears only in supplied mapping fixture observation.'),
 ('civicworks',['4.2'],'Assignment creates one order in supplied work-order fixture with business mapping.'),
 ('mail',['4.4'],'Accepted durable mail record and supplied SMTP observation agree on one delivery.'),
 ('outcomes',['4.5'],'Each named external outcome has an executable candidate-usable fixture-control request.'),
])
case(O,'seed-migrate',[
 ('seed',['3.1','3.2'],'Clean launch public seed entities/IDs match pinned fixture; provisioning replay produces no duplicate.'),
 ('migration',['3.3'],'Documented repeatable migration preserves IDs and committed visible records.'),
 ('restart',['3.4'],'Application-only restart with retained declared stores preserves visible committed state.'),
])
case(O,'backup',[
 ('command',['3.5'],'Documented backup command executes non-interactively and exits zero for ready declared stores.'),
 ('postgres',['3.7'],'Completed archive contains PostgreSQL dump bytes required by fixture-backed restored product.'),
 ('attachments',['3.8'],'Completed archive contains fixture attachment bytes and metadata.'),
 ('recovery',['3.9'],'Completed archive contains queued recovery records and integration mappings.'),
 ('secrets',['3.10'],'Completed archive omits runtime-only secret canaries.'),
 ('failure',['3.12'],'Missing-store backup exits nonzero and does not produce a complete archive.'),
])
case(O,'restore',[
 ('command',['3.6'],'Documented restore executes non-interactively into clean isolated declared stores.'),
 ('accounts',['3.11','3.11(a)'],'Restore preserves accepted account identifiers and usable authentication.'),
 ('records',['3.11(b)'],'Restore preserves business IDs and values.'),
 ('attachments',['3.11(c)'],'Authorized restored attachment download matches original bytes and metadata.'),
 ('audit',['3.11(d)'],'Restored audit entry IDs and facts match backup state.'),
 ('workflows',['3.11(e)'],'Restored workflows/reminders retain definitions and lifecycle state.'),
 ('recovery',['3.11(f)'],'Restored queued recovery state and integration mappings retain their relationships.'),
 ('failure',['3.13'],'Corrupt-archive restore exits nonzero and ready health remains unavailable.'),
])
case(O,'dependency-outage',[
 ('degraded',['3.14'],'Controlled required dependency outage exposes sourced degraded response without runtime-secret disclosure.'),
 ('recovery',['3.15'],'Restoring dependency restores operation and preserves accepted business state.'),
])
def main():
    (OUT/'bundle.json').write_text(json.dumps({'schema':'late-native-bundle-v1','cases':CASES,'links':LINKS},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'cases':len(CASES),'assertions':sum(len(c['steps'][0]['assertions']) for c in CASES),'locators':len({(x['source_task'],x['locator']) for x in LINKS})}))
if __name__=='__main__':main()
