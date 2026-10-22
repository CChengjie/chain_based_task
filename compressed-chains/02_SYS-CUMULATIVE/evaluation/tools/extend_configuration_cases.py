#!/usr/bin/env python3
"""Add explicit missing, empty and syntax boundaries, with observable ownership."""
import copy
import json
from pathlib import Path
E = Path(__file__).resolve().parents[1]
read=lambda name:json.loads((E/name).read_text())
write=lambda name,value:(E/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
cases=read('config/cases.json');manifest=read('config/manifest.json');bindings=read('review/assertion-bindings.json')
projection=read('config/contract-evaluators.json'); pmap={n['contract_id']:n for n in projection['nodes']}
base=['APP_BASE_URL','HTTP_ADDR','DATABASE_URL','LOG_LEVEL','HTTP_METRICS','HTTP_METRICS_NAME','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD']
extra=['SESSION_SECRET','SEED_STAFF_PASSWORD','MAIL_SMTP_ADDR','MAIL_SMTP_USERNAME','MAIL_SMTP_PASSWORD','MAIL_SENDER','OIDC_ISSUER_URL','OIDC_CLIENT_ID','OIDC_CLIENT_SECRET','SAML_METADATA_URL','SAML_ENTITY_ID']
checks=[]
for key in base+extra:
 checks.extend([(key,'missing',None),(key,'empty','')])
checks.extend([('SESSION_SECRET','unicode-short','密'*16),('SESSION_SECRET','31-chars','x'*31),('APP_BASE_URL','path','https://city.example/path'),('APP_BASE_URL','hostless','http://:80'),('MAIL_SMTP_ADDR','hostless',':25'),('MAIL_SMTP_ADDR','zero-port','smtp.city.example:0'),('MAIL_SMTP_ADDR','high-port','smtp.city.example:65536'),('HTTP_ADDR','zero-port','0.0.0.0:0'),('HTTP_ADDR','high-port','0.0.0.0:65536')])
for key, label, value in checks:
 caseid='config-boundary-'+key.lower().replace('_','-')+'-'+label
 if any(c['id']==caseid for c in cases['cases']):continue
 cid='CURRENT-BASE-INVALID-'+key if key in base else 'SYS-CONFIG-'+key.replace('_','-')
 node=pmap[cid];oids=[o['observable_id']for o in node['observables']]
 def assertion(suffix,typ,source,matcher,obs):
  aid=caseid+'.'+suffix
  bindings['bindings'].append({'assertion_id':aid,'case_id':caseid,'contract_id':cid,'observable_id':oids[obs],'scope':node['scope'],'basis':'Explicit SYS4.1-4.4 missing/empty/form boundary, fixed startup process and its own diagnostics','related_contract_ids':[],'calibration':'unverified'})
  return {'id':aid,'type':typ,'contract':'invariant','hard':False,'source':{'kind':source},'matcher':matcher,'rule':f'SYS4.1-4.4: {key} {label} is rejected before listening with one safe diagnostic','workorder_refs':[{'task_id':'02_SYS-CUMULATIVE','provisions':['4.1['+key+']','4.2','4.3','4.4']}]}
 process=[assertion('syntax','process','process',{'exit':'nonzero','listener':'closed'},0),assertion('rejection','process','process',{'exit':'nonzero','listener':'closed'},1)]
 diag=assertion('diagnostic','json','application_log',{'predicate':'.level=="error" and .component=="bootstrap" and .event=="config_invalid" and .input=='+json.dumps(key),'json_document_count':1},2)
 secrets='[env.DATABASE_URL,env.SESSION_SECRET,env.SEED_STAFF_PASSWORD,env.HTTP_METRICS_USERNAME,env.HTTP_METRICS_PASSWORD,env.MAIL_SMTP_USERNAME,env.MAIL_SMTP_PASSWORD,env.OIDC_CLIENT_SECRET]'
 secrecy=assertion('secrecy','json','application_log',{'predicate':'. as $line | '+secrets+' | all(.[]; . as $secret | if type=="string" and length>0 then ($line|tostring|contains($secret)|not) else true end)'},3)
 cases['cases'].append({'id':caseid,'stage':'configuration','applies_to':['candidate','B','ref'],'steps':[{'op':'startup_variant','service':'application','expect_exit':'nonzero','environment':{key:value},'assertions':process},{'op':'log_json','service':'application','assertions':[diag,secrecy]}]})
 manifest['case_order'].append(caseid)
 group='inherited_cases' if node['scope']=='inherited' else 'current_cases'
 manifest[group].append(caseid);manifest['contract_scope'][caseid]='inherited' if node['scope']=='inherited' else 'current'
write('config/cases.json',cases);write('config/manifest.json',manifest);write('review/assertion-bindings.json',bindings)
print('configuration boundaries bound:',len(checks))
