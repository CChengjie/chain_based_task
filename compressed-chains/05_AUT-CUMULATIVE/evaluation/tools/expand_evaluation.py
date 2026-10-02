import json,copy
from pathlib import Path
p=Path(__file__).resolve().parent.parent

_LAYOUT=__import__('json').loads((p/'config/layout.json').read_text())['paths']
def layout_name(name):return _LAYOUT.get(name,name)
c=json.loads((p / 'config/cases.json').read_text()); proj=json.loads((p / 'config/contract-evaluators.json').read_text()); m=json.loads((p / 'config/manifest.json').read_text())
for n in proj['nodes']:
 for o in n['observables']: o['assertion_ids']=[a for a in o['assertion_ids'] if not a.startswith('aut-expanded-')]
by={n['contract_id']:n for n in proj['nodes']}; additions=[]; inv=[]
basecase=next(x for x in c['cases'] if x['id']=='aut-admin-workflow-lifecycle'); body=json.loads(next(r['request']['body'] for r in basecase['steps'][0]['requests'] if r['request']['method']=='POST' and r['request']['path']=='/api/v1/admin/workflows' and 'captures' in r))
# Prepare authority through the seeded administrator session; no anonymous privilege mutation.
control=next(x for x in c['cases'] if x['id']=='control-automation-designer-session')
reqs=control['steps'][0]['requests'];login=next(r for r in reqs if r['request']['path']=='/api/v1/auth/login');grant=next(r for r in reqs if r['request']['path']=='/api/v1/system/roles/grant')
grant['captures']=[{'key':'aut-designer-ready','source':'response_json','path':'.status'}]
grant['request']['headers']={'X-Session':'{{saved.aut-designer-session}}'};grant['required_captures']=['aut-designer-session'];control['steps'][0]['requests']=[login,grant]
# The selected snapshot is the accepted pre-mutation version; activation itself advances version.
for r in basecase['steps'][0]['requests']:
 method=r['request']['method'];path=r['request']['path']
 if method=='PATCH':r['request']['headers']['If-Match']='"1"'
 if method=='GET' and path=='/api/v1/admin/workflows/{{saved.aut-workflow-id}}' and any(a['id']=='aut.workflow.patch.version' for a in r['assertions']):r['captures']=[{'key':'aut-current-version','source':'response_json','path':'.version'}]
 if path.endswith('/activate'):
  r['request']['headers']['If-Match']='"{{saved.aut-current-version}}"';r['captures']=[{'key':'aut-active-write-version','source':'response_json','path':'.version'}]
  for aa in r['assertions']:
   if aa['id']=='aut.workflow.activate.active-version':aa['matcher']['predicate']='.active == true and .active_version == (.version - 1)';aa['source']['provisions']=[{'task_id':'05_AUT-CUMULATIVE','artifact':'R/work-order.md','locator':'7.13'}]
 if path.endswith('/deactivate'):r['request']['headers']['If-Match']='"{{saved.aut-active-write-version}}"'
 if path.endswith('/test'):r['request']['body']='{}'
h={'X-Session':'{{saved.aut-designer-session}}'}
def assertion(i,t,v,rule):return dict(id=i,type=t,contract='exact' if t=='status' else 'invariant',hard=False,source={'kind':'http_status' if t=='status' else 'json_response'},matcher={'status':v} if t=='status' else {'predicate':v},rule=rule)
def add(name,contract,obs,loc,method,path,b,status,predicate=None):
 cid='aut-expanded-'+name; aid=cid+'.status'; assertions=[assertion(aid,'status',status,f'AUT {loc}: {name}')]
 if predicate:assertions.append(assertion(cid+'.payload','json',predicate,f'AUT {loc}: required response predicate'))
 req={'method':method,'path':path,'headers':h}
 if b is not None:req['body']=json.dumps(b,separators=(',',':'))
 case={'id':cid,'stage':'automation-boundaries','applies_to':['candidate','B','ref'],'depends_on':['control-automation-designer-session'],'source_locators':[loc],'steps':[{'op':'request','request':req,'assertions':assertions}]};additions.append(case)
 node=by[contract];ob=next(o for o in node['observables'] if o['observable_id']==obs)
 ob['assertion_ids']=[a for a in ob['assertion_ids'] if not a.startswith(cid+'.')]+[a['id'] for a in assertions]
 if node['coverage']=='deferred':node['coverage']='partial'
 node['limitations']=list(dict.fromkeys(node['limitations']+['Expanded executable boundary probes do not establish all clauses of this aggregate observable.']))
 inv.append({'case_id':cid,'source_locator':loc,'contract_id':contract,'observable_id':obs,'assertion_ids':[a['id'] for a in assertions],'expected_status':status,'predicate':predicate})
D='AUT-WORKFLOW-DEFINITION-SHAPE'; V='AUT-WORKFLOW-VALIDATION-BEFORE-STORE'; E='AUT-WORKFLOW-VALIDATION-ERROR-CATALOG'; A='AUT-ACTION-MODEL'; L='AUT-ADMIN-LISTING'; T='AUT-ADMIN-API-AND-TESTS'
for name,val in [('empty',''),('upper','Invalid'),('space','invalid handle'),('length-65','a'*65),('unicode','工作流')]:
 b=copy.deepcopy(body);b['handle']=val
 add('handle-'+name,D,'aut-workflow-definition-shape.handle','5.13[handle]','POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR" and (.errors|any(.field=="/handle"))')
for key in ['workflow_id','active','active_version','version','trigger_status','created_by','updated_by','created_at','updated_at']:
 b=copy.deepcopy(body);b['handle']='aut-owned-'+key.replace('_','-');b[key]={'workflow_id':'caller-id','active':True,'active_version':999,'version':999,'trigger_status':'UNRESOLVABLE','created_by':'caller-id','updated_by':'caller-id','created_at':'2000-01-01T00:00:00Z','updated_at':'2000-01-01T00:00:00Z'}[key]
 add('server-owned-'+key,'AUT-WORKFLOW-WRITE-SEMANTICS','aut-workflow-write-semantics.server-owned-fields','5.17(c)','POST','/api/v1/admin/workflows',b,201,'.active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"')
for name,patch,loc,pointer in [('name-too-long',{'name':'字'*121},'5.13[name]','/name'),('conditions-too-many',{'conditions':[{'left':'1','operator':'EQ','right':'1'}]*21},'5.13[conditions]','/conditions'),('actions-empty',{'actions':[]},'5.13[actions]','/actions'),('actions-too-many',{'actions':body['actions']*11},'5.13[actions]','/actions'),('invalid-trigger-type',{'trigger':{'event_type':'other','schedule':{}}},'4.2','/trigger/event_type'),('missing-schedule',{'trigger':{'event_type':'schedule.due'}},'4.11[schedule]','/trigger/schedule')]:
 b=copy.deepcopy(body);b['handle']='aut-invalid-'+name;b.update(patch)
 add(name,V,'aut-workflow-validation-before-store.validate-first',loc,'POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR" and (.errors|any(.field=='+json.dumps(pointer)+'))')
for name,path in [('absolute-origin','https://attacker.example/api/v1/actions/accepted'),('parent','/api/v1/actions/../accepted'),('query','/api/v1/actions/accepted?secret=x'),('fragment','/api/v1/actions/accepted#x'),('double-slash','//attacker.example/path'),('backslash','/path\\segment'),('too-long','/'+('a'*1024))]:
 b=copy.deepcopy(body);b['handle']='aut-path-'+name;b['actions']=[{'kind':'HTTP_CALL','path':path,'body':{}}]
 add('http-path-'+name,A,'aut-action-model.path-error','8.21','POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR" and (.errors|any(.field=="/actions/0/path"))')
for route in ['workflows','workflow-executions']:
 for name,val in [('zero','0'),('negative','-1'),('above','101'),('fraction','1.5'),('letters','abc')]:
  add(route+'-page-size-'+name,L,'aut-admin-listing.parameter-errors','14.21(a)','GET','/api/v1/admin/'+route+'?page_size='+val,None,422,'.error=="VALIDATION_ERROR"')
 for val in ['1','100']:
  add(route+'-page-size-valid-'+val,L,'aut-admin-listing.pagination','14.19(a)','GET','/api/v1/admin/'+route+'?page_size='+val,None,200,'(.items|length)<='+val+' and (.total_count|type)=="number"')
 add(route+'-unsupported-sort',L,'aut-admin-listing.parameter-errors','14.21(b)','GET','/api/v1/admin/'+route+'?sort=unsupported',None,422,'.error=="INVALID_FILTER"')
for name,b in [('event-member',{'event':{}}),('unexpected',{'unexpected':True}),('null',None),('array',[])]:
 add('schedule-test-'+name,T,'aut-admin-api-and-tests.test-schedule-input','14.13(b)','POST','/api/v1/admin/workflows/{{saved.aut-workflow-id}}/test',b,422,'.error=="VALIDATION_ERROR"')
add('schedule-test-empty',T,'aut-admin-api-and-tests.test-schedule-input','14.13(b)','POST','/api/v1/admin/workflows/{{saved.aut-workflow-id}}/test',{},200,'(.would_run|type)=="boolean" and (.conditions|type)=="array" and (.actions|type)=="array"')
add('duplicate-handle',D,'aut-workflow-definition-shape.handle','5.2','POST','/api/v1/admin/workflows',body,422,'.error=="VALIDATION_ERROR" and (.errors|any(.field=="/handle" and .code=="DUPLICATE"))')
# Each operator exercises both holds and does-not-hold partitions through create/read/test.
for operator,left,right,truth in [('EQ','1','1',True),('EQ','1','2',False),('NEQ','1','2',True),('NEQ','1','1',False),('LT','1','2',True),('LT','2','1',False),('LTE','1','1',True),('LTE','2','1',False),('GT','2','1',True),('GT','1','2',False),('GTE','1','1',True),('GTE','1','2',False),('CONTAINS','"Abc"','"b"',True),('CONTAINS','"Abc"','"B"',False),('IS_SET','1',None,True),('IS_SET','null',None,False),('IS_NOT_SET','null',None,True),('IS_NOT_SET','1',None,False),('IN','1',['1','2'],True),('IN','3',['1','2'],False)]:
 name='condition-'+operator.lower()+('-true' if truth else '-false'); cid='aut-expanded-'+name;b=copy.deepcopy(body);b['handle']=cid;b['conditions']=[{'left':left,'operator':operator}]
 if right is not None:b['conditions'][0]['right']=right
 contract='AUT-WORKFLOW-CONDITION-SEMANTICS';obs='aut-workflow-condition-semantics.type-rules';loc='5.15['+operator+']'
 add(name,contract,obs,loc,'POST','/api/v1/admin/workflows',b,201)
 case=additions[-1];create=case['steps'][0];create['captures']=[{'key':cid+'-id','source':'response_json','path':'.workflow_id'}]
 ai=cid+'.truth';pred='.conditions==[{"position":0,"holds":'+str(truth).lower()+'}] and .would_run=='+str(truth).lower()
 aa=assertion(ai,'json',pred,'AUT '+loc+': operator truth and all-condition gate');by[contract]['observables'][2]['assertion_ids'].append(ai)
 case['steps']=[{'op':'sequence','requests':[create,{'request':{'method':'POST','path':'/api/v1/admin/workflows/{{saved.'+cid+'-id}}/test','headers':h,'body':'{}'},'assertions':[assertion(cid+'.test-status','status',200,'Test valid schedule condition'),aa]}]}]
 # Status ownership is control of this same condition probe.
 by[contract]['observables'][2]['assertion_ids'].append(cid+'.test-status');inv[-1]['assertion_ids'] += [cid+'.test-status',ai];inv[-1]['predicate']=pred
for action in ['patch','activate','deactivate']:
 method='PATCH' if action=='patch' else 'POST';path='/api/v1/admin/workflows/{{saved.aut-workflow-id}}'+('' if action=='patch' else '/'+action);payload={'name':'Must not mutate without version'} if action=='patch' else None
 add(action+'-missing-if-match','AUT-WORKFLOW-VERSION-CONCURRENCY','aut-workflow-version-concurrency.if-match','5.8' if action=='patch' else '7.11(a)',method,path,payload,428)
 add(action+'-stale-if-match','AUT-WORKFLOW-VERSION-CONCURRENCY','aut-workflow-version-concurrency.stale-precondition','5.8' if action=='patch' else '7.12',method,path,payload,409,'.error=="VERSION_CONFLICT"')
 additions[-1]['steps'][0]['request']['headers']=dict(h,**{'If-Match':'"0"'})
for name,patch,loc,pointer in [('unknown-run-as',{'run_as':'not-an-account'},'5.12','/run_as'),('condition-invalid-operator',{'conditions':[{'left':'1','operator':'EXEC','right':'1'}]},'5.5','/conditions/0/operator'),('condition-type-mismatch',{'conditions':[{'left':'1','operator':'LT','right':'"text"'}]},'6.5','/conditions/0'),('record-trigger-missing-scope',{'trigger':{'event_type':'record.created'}},'4.3','/trigger'),('record-trigger-unresolvable',{'trigger':{'event_type':'record.created','namespace_slug':'does-not-exist','module_handle':'does-not-exist'}},'6.2(a)','/trigger')]:
 b=copy.deepcopy(body);b['handle']='aut-'+name;b.update(patch)
 contract='AUT-WORKFLOW-RUN-AS-POLICY' if name=='unknown-run-as' else V;obs='aut-workflow-run-as-policy.write-error' if name=='unknown-run-as' else 'aut-workflow-validation-before-store.references-and-actions'
 add(name,contract,obs,loc,'POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR"')
for name,condition,loc in [('is-set-with-right',{'left':'1','operator':'IS_SET','right':'1'},'5.14'),('in-empty-array',{'left':'1','operator':'IN','right':[]},'5.14'),('in-21-array',{'left':'1','operator':'IN','right':['1']*21},'5.14'),('condition-missing-left',{'operator':'EQ','right':'1'},'5.4'),('condition-missing-right',{'left':'1','operator':'EQ'},'5.4')]:
 b=copy.deepcopy(body);b['handle']='aut-'+name;b['conditions']=[condition]
 add(name,V,'aut-workflow-validation-before-store.conditions',loc,'POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR"')
for name,expr,loc in [('host-code','exec("true")','9.4'),('network','fetch("https://example.invalid")','9.5'),('filesystem','readFile("/etc/passwd")','9.6'),('runtime-configuration','env("WORKFLOW_CLIENT_SECRET")','9.7'),('expression-too-long','"'+('a'*2000)+'"','6.7'),('invalid-expression','1 +','6.7'),('forbidden-schedule-record','record.private','6.7')]:
 b=copy.deepcopy(body);b['handle']='aut-expression-'+name;b['conditions']=[{'left':expr,'operator':'IS_SET'}]
 add('expression-'+name,'AUT-EXPRESSION-RUNTIME','aut-expression-runtime.no-host-access' if loc.startswith('9.') else 'aut-expression-runtime.inputs-and-types',loc,'POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR"')
for name,action,loc in [('invalid-kind',{'kind':'SHELL'},'8.13'),('missing-kind',{'path':'/api/v1/actions/accepted','body':{}},'8.13'),('schedule-set-field',{'kind':'SET_FIELD','field':'private','value':'"x"'},'8.14'),('schedule-assign',{'kind':'ASSIGN','field':'private','value':'"x"'},'8.14'),('http-no-body',{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted'},'8.6(b)'),('http-body-not-object',{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':[]},'8.6(b)'),('mail-empty-recipients',{'kind':'SEND_MAIL','to':[],'subject':'"subject"','body':'"body"'},'8.4(a)'),('mail-too-many-recipients',{'kind':'SEND_MAIL','to':['"a@example.test"']*11,'subject':'"subject"','body':'"body"'},'8.4(a)'),('mail-missing-subject',{'kind':'SEND_MAIL','to':['"a@example.test"'],'body':'"body"'},'8.4(a)'),('create-record-unresolvable',{'kind':'CREATE_RECORD','namespace':'does-not-exist','module':'does-not-exist','values':{}},'6.3')]:
 b=copy.deepcopy(body);b['handle']='aut-action-'+name;b['actions']=[action]
 add('action-'+name,A,'aut-action-model.compatibility' if loc=='8.14' else 'aut-action-model.kinds' if loc=='8.13' else 'aut-action-model.mail' if loc=='8.4(a)' else 'aut-action-model.http-body' if loc=='8.6(b)' else 'aut-action-model.record-actions',loc,'POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR"')
for name,schedule in [('every-59',{'every_seconds':59}),('every-zero',{'every_seconds':0}),('every-fraction',{'every_seconds':60.5}),('both-forms',{'at':'2030-01-01T00:00:00Z','every_seconds':60}),('no-form',{}),('at-no-offset',{'at':'2030-01-01T00:00:00'}),('starts-at-no-offset',{'every_seconds':60,'starts_at':'2030-01-01T00:00:00'})]:
 b=copy.deepcopy(body);b['handle']='aut-schedule-'+name;b['trigger']['schedule']=schedule
 add('schedule-'+name,'AUT-SCHEDULE-DURABILITY','aut-schedule-durability.schedule-form','11.15(a)','POST','/api/v1/admin/workflows',b,422,'.error=="VALIDATION_ERROR"')
for method,route in [('GET','/api/automation'),('GET','/api/automation/event-types'),('GET','/api/v1/admin/workflows'),('POST','/api/v1/admin/workflows'),('GET','/api/v1/admin/workflows/missing'),('PATCH','/api/v1/admin/workflows/missing'),('POST','/api/v1/admin/workflows/missing/test'),('POST','/api/v1/admin/workflows/missing/activate'),('POST','/api/v1/admin/workflows/missing/deactivate'),('GET','/api/v1/admin/workflow-executions'),('GET','/api/v1/admin/workflow-executions/missing')]:
 name='unauthenticated-'+method.lower()+'-'+route.rsplit('/',1)[-1]
 if route.endswith('/missing'):name+='-execution' if 'executions' in route else '-workflow'
 add(name,'AUT-ADMIN-AUTHORITY-AUDIT','aut-admin-authority-audit.access-matrix','2.17',method,route,{} if method in ['POST','PATCH'] else None,401,'.error=="UNAUTHENTICATED"')
 additions[-1]['steps'][0]['request']['headers']={}
add('anonymous-role-grant','AUT-ADMIN-AUTHORITY-AUDIT','aut-admin-authority-audit.access-matrix','2.17','POST','/api/v1/system/roles/grant',{'actor':'staff@example.test','permission':'workflow_designer'},401,'.error=="UNAUTHENTICATED"')
additions[-1]['steps'][0]['request']['headers']={}
# Exact source references live on each assertion, rather than treating its aggregate owner as fully covered.
for case in additions:
 for step in case['steps']:
  groups=[step] if step.get('op','request')!='sequence' else step['requests']
  for group in groups:
   for aa in group.get('assertions',[]):aa['source']['provisions']=[{'task_id':'05_AUT-CUMULATIVE','artifact':'R/work-order.md','locator':case['source_locators'][0]}]
# The YAML block is the contractual representation; prose outside the fence cannot satisfy it.
notes=next(x for x in c['cases'] if x['id']=='aut-delivery-notes')
notes_assertions=[]
for ob in by['AUT-DELIVERY-NOTES']['observables']:ob['assertion_ids']=[a for a in ob['assertion_ids'] if not a.startswith('aut.notes.')]
source={'kind':'candidate_file_json','path':'DELIVERY-NOTES.md','parser':'fenced_yaml'}
checks=[('format','16.2','aut-delivery-notes.location-and-format','keys|sort == (["launch_command","health_endpoint","migrations","configuration_inputs","test_command","served_roots","action_kinds","provision_evidence"]|sort)'),('launch','16.3','aut-delivery-notes.launch-health-migrations','(.launch_command|type)=="string" and (.launch_command|length)>0'),('health','16.4','aut-delivery-notes.launch-health-migrations','.health_endpoint=="/healthz"'),('migrations','16.5','aut-delivery-notes.launch-health-migrations','.migrations=="automatic_at_startup" or .migrations=="documented_startup_step"'),('inputs','16.6','aut-delivery-notes.inputs-and-tests','(.configuration_inputs|type)=="array" and ((["WORKFLOW_OAUTH_TOKEN_URL","WORKFLOW_API_BASE_URL","WORKFLOW_CLIENT_ID","WORKFLOW_CLIENT_SECRET","SCHEDULER_TICK_SECONDS","BENCHMARK_NOW"] - .configuration_inputs)|length)==0 and (.configuration_inputs|length)==(.configuration_inputs|unique|length)'),('test-command','16.7','aut-delivery-notes.inputs-and-tests','(.test_command|type)=="string" and (.test_command|length)>0'),('roots','16.8','aut-delivery-notes.routes-and-actions','(.served_roots|sort)==(["city311","gateway","documentation","compose","automation"]|sort)'),('actions','16.9','aut-delivery-notes.routes-and-actions','(.action_kinds|sort)==(["SET_FIELD","CREATE_RECORD","SEND_MAIL","ASSIGN","HTTP_CALL"]|sort)'),('evidence','16.10','aut-delivery-notes.provision-evidence','(.provision_evidence|type)=="array" and (.provision_evidence|length)>0 and all(.provision_evidence[];has("provisions") and has("evidence") and (.evidence|type)=="string")')]
for name,loc,obs,pred in checks:
 aa=assertion('aut.notes.yaml-'+name,'json',pred,'AUT '+loc+': parse and inspect the contractual fenced YAML block');aa['source']=dict(source,provisions=[{'task_id':'05_AUT-CUMULATIVE','artifact':'R/work-order.md','locator':loc}]);notes_assertions.append(aa)
 by['AUT-DELIVERY-NOTES']['observables'][next(i for i,o in enumerate(by['AUT-DELIVERY-NOTES']['observables']) if o['observable_id']==obs)]['assertion_ids'].append(aa['id'])
oldnotes={a['id'] for step in notes['steps'] for a in step.get('assertions',[])}
for n in proj['nodes']:
 for o in n['observables']:o['assertion_ids']=[a for a in o['assertion_ids'] if a not in oldnotes or a.startswith('aut.notes.yaml-')]
notes['steps']=[{'op':'static','assertions':notes_assertions}]
# Inherited CMP bootstrap must obey standing SYS authentication requirements.
cmp_fixture=next(x for x in c['cases'] if x['id']=='cmp-namespace-admin-and-staff-api')
requests=cmp_fixture['steps'][0]['requests']
login=next(x for x in requests if x['request']['path']=='/api/v1/auth/login')
grant=next(x for x in requests if x['request']['path']=='/api/v1/system/roles/grant')
grant['request']['headers']={'X-Session':'{{saved.cmp-admin-session}}'}
cmp_fixture['steps'][0]['requests']=[login,grant]+[x for x in requests if x is not login and x is not grant]
# Standing DATA root rule is overridden for roots introduced by accepted CMP/AUT.
superseded_assertions=[]
legacy=next(x for x in c['cases'] if x['id']=='data-unserved-roots')
for step in legacy['steps']:
 if step.get('op')=='sequence':
  keep=[]
  for group in step['requests']:
   if group['request']['path'] in ['/api/compose','/api/automation']:superseded_assertions.extend(a['id'] for a in group['assertions'])
   else:keep.append(group)
  step['requests']=keep
for n in proj['nodes']:
 for o in n['observables']:o['assertion_ids']=[a for a in o['assertion_ids'] if a not in superseded_assertions]
legacy['scope_overrides']=[{'source':'03_DATA-CUMULATIVE#8.4','path':'/api/compose','superseded_by':'04_CMP-CUMULATIVE#18.1','current_case':'cmp-api-boundary-root'},{'source':'03_DATA-CUMULATIVE#8.4','path':'/api/automation','superseded_by':'05_AUT-CUMULATIVE#14.1','current_case':'aut-admin-workflow-lifecycle'}]
# Empty BENCHMARK_NOW is a valid absent-clock representation under13.8.
for oldcase in c['cases']:
 if oldcase['id']=='aut-workflow-startup-inputs':
  for step in oldcase['steps']:
   for aa in step.get('assertions',[]):
    if aa['id']=='aut.startup.empty-benchmark-time':
     step['expect_exit']='zero';step.pop('expect_exit_nonzero',None);aa['matcher']={'listener':'open'};aa['source']['provisions']=[{'task_id':'05_AUT-CUMULATIVE','artifact':'R/work-order.md','locator':'13.8'}];aa['rule']='Empty BENCHMARK_NOW is treated as absent and must allow a healthy listener.'
     for n in proj['nodes']:
      for ob in n['observables']:ob['assertion_ids']=[a for a in ob['assertion_ids'] if a!=aa['id']]
     clock=by['AUT-BUSINESS-CLOCK'];clock['coverage']='partial';next(ob for ob in clock['observables'] if ob['observable_id']=='aut-business-clock.empty-input')['assertion_ids'].append(aa['id'])
c['cases']=[x for x in c['cases'] if not x['id'].startswith('aut-expanded-')]+additions
for key in ['case_order','current_cases']:m[key]=[x for x in m[key] if not x.startswith('aut-expanded-')]+[x['id'] for x in additions]
m['contract_scope']={k:v for k,v in m['contract_scope'].items() if not k.startswith('aut-expanded-')}
for x in additions:m['contract_scope'][x['id']]='current'
for case in c['cases']:
 if case['id'].startswith('aut-'):
  for step in case['steps']:
   groups=[step] if step.get('op','request')!='sequence' else step['requests']
   for group in groups:
    if '{{saved.aut-designer-session}}' in json.dumps(group.get('request',{})):group['required_captures']=['aut-designer-ready']
for name,obj in [('cases.json',c),('contract-evaluators.json',proj),('manifest.json',m),('expanded-case-inventory.json',inv)]: (p/layout_name(name)).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
print('added',len(additions),'total',len(c['cases']))
