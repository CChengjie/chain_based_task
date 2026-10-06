"""Reviewed FED/RPT native probes; uncertain public route names remain fixture bindings."""
import json,pathlib,re,hashlib
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[3]
class Build:
 def __init__(self,name,task):self.name=name;self.task=task;self.cases=[];self.links=[];self.scenarios={}
 def case(self,key,refs,kind,**config):
  cid='late-'+self.name+'-'+key;aid=cid+'.outcome'
  refs=refs.split() if isinstance(refs,str) else refs
  a={'id':aid,'type':'json','contract':config.pop('contract','invariant'),'hard':False,'source':{'kind':'json_response'},'matcher':{'predicate':'.assertions["'+aid+'"].status=="PASS"'},'workorder_refs':[{'task_id':self.task,'artifact':'R/work-order.md','provisions':refs}],'rule':config.get('expect',key)}
  if a['contract']=='relational':a['matcher']={'operator':'equal','left':{'kind':'response','path':'.assertions["'+aid+'"].status'},'right':{'kind':'literal','value':'PASS'}}
  self.scenarios[cid]={'kind':kind,'assertion_id':aid,**config}
  self.cases.append({'id':cid,'stage':'late-node-native','applies_to':['candidate','B','ref'],'depends_on':[],'coverage_scope':'Specific executable observed slice; semantic closure not certified. Missing binding is BLOCKED, never PASS.','supplement':'docs/evaluation-supplements/FED-RPT-EVAL-001.md','steps':[{'op':'external_case','adapter':'runtime/late/fed_rpt/probe.py','scenario':cid,'assertions':[a]}]})
  self.links.extend({'source_task':self.task,'locator':x,'case_id':cid,'assertion_id':aid,'scope':'specific_assertion_not_semantic_closure'} for x in refs)
 def reuse(self,refs,aid):
  self.links.extend({'source_task':self.task,'locator':x,'assertion_id':aid,'reuse_assertion_id':aid,'scope':'reviewed_same_observed_slice'} for x in refs.split())
 def save(self):
  text=(ROOT/'specification-first/episodes'/('C311-REF-'+self.name.upper())/'R/work-order.md').read_text(); inv={};current=None
  for no,line in enumerate(text.splitlines(),1):
   m=re.match(r'^\*\*(\d+\.\d+)\*\*',line)
   if m:current=m[1];inv[current]={'line':no,'text':line}
   m=re.match(r'^\*\*\(([a-z])\)\*\*',line)
   if m:inv[current+'('+m[1]+')']={'line':no,'text':line}
   if self.name=='fed' and current=='3.5' and line.startswith('| `'):
    key=line.split('|')[1].strip(' `');inv[current+'['+key+']']={'line':no,'text':line}
  linked={x['locator'] for x in self.links};review={k:{**v,'native_linked':k in linked,'scope':'partial' if k in linked else 'requires common inherited reviewed link or remains uncovered'} for k,v in inv.items()}
  (HERE/(self.name+'-bundle.json')).write_text(json.dumps({'cases':self.cases,'links':self.links},indent=2)+'\n')
  (HERE/(self.name+'-scenarios.json')).write_text(json.dumps(self.scenarios,indent=2)+'\n')
  (HERE/(self.name+'-inventory-review.json')).write_text(json.dumps({'source_sha256':hashlib.sha256(text.encode()).hexdigest(),'source_locator_count':len(inv),'native_linked':len(linked),'locators':review},indent=2)+'\n')
def fed():
 b=Build('fed','06_FED-CUMULATIVE')
 b.reuse('3.1 3.4 3.4(a) 3.4(c) 3.8 3.10','cov90-sys-bridge-oidc-city-flow.outcome')
 b.reuse('3.2 3.7 3.7(a) 3.7(b)','cov90-sys-bridge-saml-city-flow.outcome')
 b.reuse('3.3 3.6 3.6(b) 3.5[actor_type]','cov90-sys-bridge-oidc-constituent.outcome')
 b.reuse('3.9','cov90-sys-bridge-oidc-account-link.outcome')
 b.reuse('3.11 3.11(a) 3.4(b)','cov90-sys-bridge-saml-tampered-signature.outcome')
 b.reuse('3.13','cov90-sys-bridge-identity-outage.outcome')
 b.reuse('4.2','cov90-sys-bridge-ops-changed-state-persistence.outcome')
 b.case('browser-refresh','4.1','browser_refresh',contract='relational',expect='Browser saves fixture state then reloads and displays identical server-saved value.')
 b.case('restart-check-index','5.4','assurance_checks',provisions=['5.4'],purpose='restart',expect='Real delivered verification file is bound by delivery-note command index to application-only restart with retained database/volume.')
 b.case('claims-projection','3.5 3.5[sub] 3.5[email] 3.5[email_verified] 3.5[name] 3.5[department_codes] 3.5[district_codes] 3.5[roles] 3.6(a)','fed_claims',expect='OIDC supplied identity sign-in: inspect immutable subject binding, verified email, display name, roles and exact department/district scope fixture expectation; repeat login preserves actor ID.')
 for condition in ['missing-claim','invalid-signature','invalid-audience','expired','disallowed-actor','invalid-issuer','invalid-nonce','invalid-state']:
  b.case('invalid-'+condition,'3.11 3.11(a) 3.11(b) 3.4(b)','fed_invalid',condition=condition,contract='relational',expect='Real supplied IdP variant must reject authentication and leave account identifiers unchanged.')
 for boundary,seconds in [('idle',1801),('absolute',28801),('idp-logout',0)]:
  refs={'idle':'3.12 3.12(a)','absolute':'3.12 3.12(b)','idp-logout':'3.12 3.12(c)'}[boundary]
  b.case('session-'+boundary,refs,'fed_session',boundary=boundary,seconds=seconds,contract='relational',expect='Real federated session loses access after required boundary; absolute expiry receives continued activity.')
 b.case('scope-discovery','4.3 4.4 4.5','scope',expect='Known allowed and denied records: authorized discovery returns allowed but not denied ID; direct denied request403 without protected canary; anonymous discovery401.')
 b.case('attachment-current-permission','4.6','attachment',contract='relational',expect='Read authorized parent attachment, revoke parent access, immediately re-read attachment and require403 with no body canary.')
 b.case('export-current-scope','4.7','scope_export',expect='Export snapshot includes allowed fixture and excludes denied fixture, using actual actor credential.')
 b.case('audit-secrecy','4.8','audit_secrecy',expect='Authenticated audit list contains no known credential/assertion/mail/attachment canary; requires a seeded event to avoid vacuous success.')
 b.case('assurance-federation','5.1','assurance_checks',provisions=['5.1'],purpose='federation',expect='Delivered executable verification code with documented command covers federated success and failure checks.')
 b.case('assurance-indirect','5.2','assurance_checks',provisions=['5.2'],purpose='discovery',expect='Delivered executable verification code and command identify out-of-scope indirect discovery check.')
 b.case('assurance-direct','5.3','assurance_checks',provisions=['5.3'],purpose='direct',expect='Delivered executable verification code and command identify denied direct record check.')
 b.case('assurance-operation-index','5.5','delivery',terms='operation',expect='Delivery notes list actual method plus public path for each assurance check.')
 b.save()
def rpt():
 b=Build('rpt','07_RPT-CUMULATIVE')
 b.case('audit-shape','3.1 3.2 3.2(a) 3.2(b) 3.2(c) 3.2(d) 3.2(e) 3.2(f) 3.2(g) 3.2(h)','audit',expect='Generate an accepted profile update, then locate matching immutable audit event with typed entity/actor/channel/timestamp/before-after fields.')
 b.case('audit-manager','3.3','role_audit',role='manager',expect='Manager authenticated list/export includes own-department event and excludes seeded foreign event.')
 b.case('audit-admin','3.4','role_audit',role='admin',expect='Administrator list/export includes both department canary events.')
 for field in ['entity','event','actor','source_channel','utc_range']:
  b.case('audit-filter-'+field,'3.5','audit_filter',field=field,contract='relational' if field=='source_channel' else 'invariant',expect=('One real event: its actual source-channel query retains the ID and the complementary legal channel omits it; ignored filtering fails.' if field=='source_channel' else 'Known matching and nonmatching audit rows: filter must retain match and omit nonmatch.'))
 b.case('audit-immutable','3.6','audit_immutable',contract='relational',expect='PATCH and DELETE audit event cannot mutate/delete event, then normalized GET equals pre-state.')
 for event in ['create','update','status_transition','assignment','collaborator_change','note','attachment','reminder','category_change','custom_field_definition','workflow_activation','workflow_execution','identity_link','identifier_change','password_reset','origin_class_override','email_send','report_export','data_export']:
  b.case('audit-family-'+event,'3.7','audit_family',event=event,expect='Trigger accepted public event and find corresponding newly-created audit event; inapplicable event requires explicit source-defined applicability binding.')
 b.case('definition-roundtrip','4.1 4.2 4.2(a) 4.2(b) 4.2(c) 4.2(d) 4.2(e) 4.9','report_definition',contract='relational',expect='Create saved report with entity, columns, filters, one grouping and ordered sort; GET retains exact definition and creator ownership.')
 for field,limit,refs in [('columns',20,'4.3'),('grouping',1,'4.4'),('sort',3,'4.5')]:
  for n in [limit,limit+1]:b.case('definition-'+field+'-'+str(n),refs,'report_limit',field=field,n=n,limit=limit,expect='Boundary report definition accepts maximum and rejects maximum+1 without persisted partial definition.')
 b.case('report-scope','4.6 4.11','report_scope',expect='Report run with narrower viewer includes allowed canary but excludes foreign record, despite creator wider scope.')
 b.case('report-filter','4.7','report_filter',expect='Run matching/nonmatching date and controlled-vocabulary filters over known seeded rows.')
 b.case('report-deterministic','4.8','report_order',contract='relational',expect='Two runs without state mutation have identical row order after removing generated timestamp.')
 b.case('report-sharing','4.10','report_share',expect='Creator can share with narrower role; wider role share denied without persisted grant.')
 b.case('report-revocation','4.12','report_revoke',contract='relational',expect='Successful viewer run, revoke role/record authority, next run loses grant/foreign rows immediately.')
 b.case('csv-encoding','5.1 5.2 5.2(a) 5.2(b) 5.2(c) 5.2(d) 5.2(e) 5.2(f)','csv',expect='Actual nonempty CSV export UTF8, header, comma delimiter, RFC4180 escaping quote/comma/newline fixture, CRLF, ISO8601 timestamps.')
 b.case('contact-export','5.3 5.4 5.5','contact',expect='Seed verified opted-in, unverified, opted-out, foreign contacts; export only eligible current-manager scoped rows with required five columns.')
 b.case('export-audit-snapshot','5.6','export_audit',contract='relational',expect='Record snapshot membership then verify export audit event and no event-induced membership drift.')
 for entity in ['accounts','audit-events']:
  b.case('integration-'+entity,'6.1 6.2 6.6 6.7','integration',entity=entity,expect='Actual crm.export token returns ordered stable IDs, scoped records, items,next_page_token or null, UTC generated_at.')
  for n in [None,1,100,0,101]:b.case('integration-size-'+entity+'-'+str(n),'6.3','integration_size',entity=entity,n=n,expect='Absent size bounded by50;1 and100 accepted;0 and101 rejected.')
 b.case('integration-cursor','6.4','integration_cursor',contract='relational',expect='Follow opaque actual token across at least2 nonempty pages without duplicated IDs.')
 b.case('integration-filters','6.5','integration_filter',expect='updated_since and relevant filter retain matching record and exclude older/nonmatching fixture.')
 b.case('integration-invalid-filter','6.8','integration_error',suffix='?filter=undefined:eq:canary',status=422,error='INVALID_FILTER',contract='exact',expect='HTTP422 error INVALID_FILTER.')
 b.case('integration-invalid-token','6.9','integration_error',suffix='?page_token=not-a-cursor',status=400,error='INVALID_PAGE_TOKEN',contract='exact',expect='HTTP400 error INVALID_PAGE_TOKEN.')
 b.case('integration-rate','6.10 6.11','integration_rate',contract='exact',expect='Isolated fresh token: first60 requests succeed,61st returns429 RATE_LIMITED and Retry-After.')
 b.case('retention','7.1','retention',expect='Closed fixture record plus audit/history expose seven-calendar-year closure-relative retention metadata.')
 b.case('account-delete','7.2 7.3 7.4 7.5 8.4','delete',contract='relational',expect='Authorized confirmed deletion removes usable login, anonymizes profile, preserves non-identifying record/audit tombstone and atomic terminal outcome; unconfirmed denied.')
 b.case('report-catalogue','8.1','catalogue',expect='Current role catalogue contains every seeded allowed report definition and no unauthorized definition.')
 b.case('report-builder','8.2','builder',expect='Builder entity metadata offers required fields filters grouping sorting; rendered browser behavior separately required.')
 b.case('report-states','8.3','ui_states',expect='Browser drives loading empty validation denied failed completed using isolated mocked public response transitions; DOM states must distinguish all6.')
 b.case('server-authority','8.5','authority',expect='Anonymous and denied-role direct report/export/audit/delete requests fail without protected canaries irrespective of visible controls.')
 b.save()
if __name__=='__main__':
 fed();rpt()
 packs=[json.loads((HERE/(name+'-bundle.json')).read_text()) for name in ['fed','rpt']]
 (HERE/'bundle.json').write_text(json.dumps({'cases':[c for x in packs for c in x['cases']],'links':[l for x in packs for l in x['links']]},indent=2)+'\n')
