#!/usr/bin/env python3
"""Bind the fixed mail observation matrix; this does not certify completeness."""
import json
from collections import defaultdict
from pathlib import Path
E=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((E/p).read_text())
c=read('config/cases.json');m=read('config/manifest.json');b=read('review/assertion-bindings.json')
owners={o['observable_id']:n for n in read('config/contract-evaluators.json')['nodes'] for o in n['observables']}
receipt=read('review/mail-probe-20261014T080123/mail-final.json')
assert receipt['status']=='PASS' and len(receipt['checks'])==78
fixed={
 'preview.schema':'sys-mail-preview.16-34','preview.template-null':'sys-mail-preview.16-36',
 'preview.sanitized':'sys-mail-preview.16-35-a','preview.no-message':'sys-mail-preview.16-15',
 'preview.absent-html-null':'sys-mail-preview.16-35-b','send.idempotency-required':'sys-mail-send.16-18',
 'smtp.subject':'sys-smtp-transport.16-1','smtp.text':'sys-smtp-transport.16-1','smtp.sender':'sys-smtp-transport.16-3',
 'smtp.sanitized-html':'sys-mail-html-sanitization.16-6','delivery.accepted':'sys-mail-delivery-read.16-29',
 'delivery.one-attempt':'sys-mail-retry.16-26','delivery.shape':'sys-mail-delivery-read.16-28',
 'idempotency.same-result':'sys-mail-idempotency.16-20','idempotency.changed-content-conflict':'sys-mail-idempotency.16-22',
 'idempotency.other-actor-conflict':'sys-mail-idempotency.16-22','persistence.accepted-record':'sys-mail-outage-recovery.16-30',
 'persistence.idempotency':'sys-mail-idempotency.16-20','idempotency.one-message-after-restart':'sys-mail-idempotency.16-21',
 'outage.recorded':'sys-mail-outage-recovery.16-31-a','outage.healthy':'current-base-initial-health.result-1',
 'outage.failed-record-after-restart':'sys-mail-outage-recovery.16-32','outage.new-key-attempted':'sys-mail-outage-recovery.16-33',
}
# These newly authored checks have no runtime receipt yet. Their positive and
# negative evidence must be collected before any completeness certification.
scope_checks={
 'scope.owner-read':'sys-mail-delivery-read.16-28',
 'scope.supervisor-read':'sys-mail-delivery-read.16-28',
 'scope.manager-read':'sys-mail-delivery-read.16-28',
 'scope.admin-read':'sys-mail-delivery-read.16-28',
 'scope.outside-denied':'sys-scoped-record-reads.7-10',
}
fixed.update(scope_checks)
groups=defaultdict(list)
for check in [item['id'] for item in receipt['checks']]+list(scope_checks):
 if check=='protocol.cleanup':continue # Probe returns INFRA_ERROR if owned rule/container cleanup fails.
 if check.startswith('notification.'):
  if check.endswith('.sender'):oid='sys-smtp-transport.16-3'
  elif check.endswith('.known-secrets-excluded'):oid='sys-security-notification-secrecy.16-13'
  elif check.endswith('.body'):oid='sys-security-notification-templates.16-12'
  else:oid='sys-security-notification-templates.16-10' if check.startswith('notification.EN.') else 'sys-security-notification-templates.16-11'
 elif check.startswith('protocol.'):
  code,operation=check.split('.')[1:]
  if operation=='starttls-auth':oid='sys-smtp-transport.16-2'
  elif code=='250':oid='sys-mail-retry.16-26'
  elif code in ('550','553'):oid='sys-mail-retry.16-25'
  elif operation=='retry-times':oid='sys-mail-retry.16-23'
  elif operation in ('exhausted','stopped'):oid='sys-mail-retry.16-27'
  else:oid='sys-mail-retry.16-24'
 else:oid=fixed[check]
 groups[oid].append(check)
caseid='complete-mail-observation';assertions=[]
b['bindings']=[x for x in b['bindings'] if x['case_id']!=caseid]
for index,(oid,checks) in enumerate(sorted(groups.items()),1):
 node=owners[oid];aid=caseid+'.'+str(index)
 predicate=json.dumps(checks)+' as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'
 assertions.append({'id':aid,'type':'json','contract':'invariant','hard':False,'source':{'kind':'json_response'},'matcher':{'predicate':predicate},'rule':'Fixed City SMTP observation: '+', '.join(checks),'workorder_refs':node['requirement_source_refs']})
 b['bindings'].append({'assertion_id':aid,'case_id':caseid,'contract_id':node['contract_id'],'observable_id':oid,'scope':node['scope'],'basis':'Actual mail protocol and API observations; receipt retains explicit scope gaps; no automatic certification','related_contract_ids':[],'calibration':'unverified'})
case={'id':caseid,'stage':'complete-observation','applies_to':['candidate','B','ref'],'steps':[{'op':'sys_probe','probe':'mail','assertions':assertions}]}
c['cases']=[x for x in c['cases'] if x['id']!=caseid]+[case]
for field in ('case_order','current_cases'):
 m[field]=[x for x in m[field] if x!=caseid]+[caseid]
m['contract_scope'][caseid]='current'
for path,value in [('config/cases.json',c),('config/manifest.json',m),('review/assertion-bindings.json',b)]:
 (E/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
print('Mail observations bound; coverage certification unchanged.')
