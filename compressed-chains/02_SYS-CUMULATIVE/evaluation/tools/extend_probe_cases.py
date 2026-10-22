#!/usr/bin/env python3
"""Bind fixed probe checks to their particular normative observable."""
import importlib.util
import json
from collections import defaultdict
from pathlib import Path
E=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((E/p).read_text())
write=lambda p,v:(E/p).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
c=read('config/cases.json');m=read('config/manifest.json');b=read('review/assertion-bindings.json');projection=read('config/contract-evaluators.json')
owners={o['observable_id']:n for n in projection['nodes'] for o in n['observables']}
def append(caseid,probe,groups,first=False):
 existing=next((i for i,x in enumerate(c['cases']) if x['id']==caseid),None)
 b['bindings']=[x for x in b['bindings'] if x['case_id']!=caseid]
 assertions=[]
 for number,(oid,checks) in enumerate(groups.items(),1):
  node=owners[oid];aid=caseid+'.'+str(number)
  predicate=json.dumps(checks)+' as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'
  assertions.append({'id':aid,'type':'json','contract':'invariant','hard':False,'source':{'kind':'json_response'},'matcher':{'predicate':predicate},'rule':'Fixed probe observations: '+', '.join(checks),'workorder_refs':node['requirement_source_refs']})
  b['bindings'].append({'assertion_id':aid,'case_id':caseid,'contract_id':node['contract_id'],'observable_id':oid,'scope':node['scope'],'basis':'Named fixed-probe checks, exact check inventory required; semantic certification remains separately evidence-gated','related_contract_ids':[],'calibration':'unverified'})
 case={'id':caseid,'stage':'complete-observation','applies_to':['candidate','B','ref'],'steps':[{'op':'sys_probe','probe':probe,'assertions':assertions}]}
 if existing is not None:c['cases'][existing]=case
 elif first:c['cases'].insert(0,case);m['case_order'].insert(0,caseid)
 else:c['cases'].append(case);m['case_order'].append(caseid)
 if caseid not in m['current_cases']:m['current_cases'].append(caseid)
 m['contract_scope'][caseid]='current'
# Enumerate stable public check identities from the compliant alternate-layout HTTP fixture.
spec=importlib.util.spec_from_file_location('matrix_tests',E/'tools/test_semantic_matrix.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.Tests.setUpClass()
try:ids=[r['id'] for r in module.module.Matrix(module.Tests.url,{}).run()['checks']]
finally:module.Tests.tearDownClass()
groups=defaultdict(list)
for check in ids:
 if check.endswith('.request-id'):oid='current-ops-correlation.result-1'
 elif check.startswith('correlation.'):
  oid='current-ops-correlation.result-2' if '.valid.' in check or '.boundary.' in check else 'current-ops-correlation.result-3'
 elif check.startswith('error.'):oid='current-base-api-errors.result-1'
 elif check.startswith('help.unknown'):oid='current-prod-unknown-help.result-1'
 elif check.startswith('help.'):
  oid='sys-help-published-source.initial' if check.endswith(('.content','.initial-version')) else 'sys-help-published-source.representation' if check.endswith('.timestamp') else 'sys-help-published-source.endpoint'
 elif check.startswith('vocab.'):
  oid='current-current-fnd-status-catalogue-labels.result-1' if check.endswith('.label') else 'current-prod-vocabularies.result-3' if check.endswith('.fields') else 'current-prod-vocabularies.result-2' if check.endswith(('.values','.keys')) else 'current-prod-vocabularies.result-1'
 elif check.startswith('preference.anonymous.'):
  oid='current-prod-language-preferences.result-2' if check.endswith('.cookie') else 'current-prod-language-preferences.result-1'
 elif check.startswith('preference.invalid.'):
  oid='sys-invalid-language-atomic.14-8' if 'cookie' in check else 'current-prod-missing-language.result-1' if '.REQUIRED.' in check else 'current-prod-unsupported-language.result-1'
 elif check.startswith('language.account.invalid.'):
  oid='current-prod-missing-language.result-1' if '.REQUIRED.' in check else 'current-prod-unsupported-language.result-1'
 elif check.startswith('language.account.unchanged.'):oid='sys-invalid-language-atomic.14-8'
 elif check.startswith('language.account.'):oid='sys-account-language.14-4'
 elif check.startswith('language.locale-ignored.'):oid='sys-language-selection.unrelated-query'
 elif check.startswith('language.'):oid='sys-language-selection.precedence'
 elif check.startswith('permission.'):oid='sys-publication-admin-authority.13-32'
 else:raise ValueError('unreviewed probe check: '+check)
 groups[oid].append(check)
append('complete-public-language-matrix','semantic-matrix',groups,first=True)
append('complete-database-persistence','database-persistence',{
 'sys-provisioned-persistence.19-12':['restart.identity_content_timestamps_unchanged'],
 'sys-provisioned-persistence.19-13':['recreate.identity_content_timestamps_unchanged','recreate.public_record_retained'],
 'untested-01_fnd-cumulative-11.2.result-1':['restart.schema_unchanged','recreate.schema_unchanged']})
append('complete-database-recovery','database-recovery',{'current-base-database-down.result-2':['outage.503_within_30_seconds'],'current-base-database-up.result-1':['recovery.200_within_120_seconds']})
append('complete-shutdown','shutdown',{'current-ops-shutdown-final.result-1':['graceful.new_connections_refused','blocked.new_connections_refused'],'current-ops-shutdown-final.result-2':['graceful.exit_within_10_seconds','blocked.exit_within_10_seconds'],'untested-01_fnd-cumulative-9.2.result-1':['graceful.inflight_request_completed']})
append('complete-real-time-lifetimes','long-horizon',{
 'sys-reset-token-expiry.10-15':['reset.before'],
 'sys-reset-token-expiry.10-19':['reset.after'],
 'sys-account-link-expiry.11-27':['link.before','link.after'],
 'sys-session-idle-expiry.9-9':['session.idle.before','session.idle.after','session.idle.sliding-before','session.idle.sliding-after'],
 'sys-session-absolute-expiry.9-10':['session.absolute.before','session.absolute.after']+[f'session.absolute.keepalive-{offset}'for offset in range(1200,28800-10,1200)],
 'sys-attachment-token-expiry.17-9':['attachment.'+kind+'.'+boundary for kind in ('anonymous','owner') for boundary in ('before','after')]})
append('complete-attachment-receipts','attachment-receipts',{
 'sys-attachment-token-ownership.17-10':['anonymous.bearer','anonymous.authenticated-bearer','unknown','after-restart.anonymous.bearer','after-restart.anonymous.authenticated-bearer','after-restart.unknown'],
 'sys-attachment-token-ownership.17-11':['owner.same-account','owner.no-session','owner.other-account','after-restart.owner.same-account','after-restart.owner.no-session','after-restart.owner.other-account']})
append('complete-network-observation','network-window',{'sys-outbound-connections.allowed-targets':['network.allowed-attempts']})
# Discover all provisioned classes without naming candidate relations.
foundation=read('review/foundation-probe-calibration-20261014-expanded-final/check-bindings.json')['probes']
groups=defaultdict(list)
for check in foundation['provisioned-persistence']['required_checks']:
 if check.endswith('all_classes_schema_unchanged'):oid='untested-01_fnd-cumulative-11.2.result-1'
 elif check.startswith('recreate.'):oid='sys-provisioned-persistence.19-13'
 elif '.accounts/' in check:oid='sys-provisioned-persistence.19-12'
 else:oid='sys-provisioning-idempotency.19-9'
 groups[oid].append(check)
append('complete-provisioned-persistence','provisioned-persistence',groups)
append('complete-initialization-gate','initialization-gate',{
 'current-current-fnd-startup-database-gate.result-1':['existing_database.not_healthy_before_database_work','empty_database.not_healthy_before_database_work'],
 'current-base-existing-readiness.result-1':['existing_database.healthy_after_unblock'],
 'current-base-initial-health.result-2':['empty_database.healthy_after_unblock'],
 'untested-01_fnd-cumulative-11.3.result-1':['empty_database.created_product_schema','empty_database.created_persisted_account']})
# Observe startup, ordinary public requests and database recovery before any application recreation.
front=['complete-public-language-matrix','complete-database-recovery','complete-network-observation']
c['cases']=[next(x for x in c['cases'] if x['id']==id) for id in front]+[x for x in c['cases'] if x['id'] not in front]
m['case_order']=front+[id for id in m['case_order'] if id not in front]
write('config/cases.json',c);write('config/manifest.json',m);write('review/assertion-bindings.json',b)
print('probe case bindings generated')
