#!/usr/bin/env python3
"""Author source-specific AUT scenarios without modifying the task package."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / 'compressed-chains/05_AUT-CUMULATIVE'
OUT = Path(__file__).resolve().parent
TASK = PACKAGE.name
review = json.loads((PACKAGE/'evaluation/review/locator-assertion-review.json').read_text())
sources = {r['locator']:r['source'] for r in review['rows']}
projection = json.loads((PACKAGE/'evaluation/config/contract-evaluators.json').read_text())
owners = {}
for n in projection['nodes']:
    for ref in n.get('requirement_source_refs',[]):
        if ref['task_id']==TASK:
            for loc in ref['provisions']:
                owners.setdefault(loc,[]).append(n['contract_id'])
cases=[]; bindings=[]; serial=0
SESSION='{{saved.aut-designer-session}}'
HEADERS={'X-Session':SESSION}

def assertion(name,locs,predicate=None,status=None,matcher=None,contract=None):
    global serial
    serial+=1
    if isinstance(locs,str):locs=[locs]
    for loc in locs:
        if loc not in sources:raise ValueError('Unknown source locator '+loc)
    aid='cov90.aut.'+name+'.'+str(serial)
    a={'id':aid,'type':'status' if status is not None else 'json',
       'contract':contract or ('exact' if status is not None else 'invariant'),
       'hard':False,'source':{'kind':'http_status' if status is not None else 'json_response',
       'provisions':[{'task_id':TASK,'artifact':'R/work-order.md','locator':loc} for loc in locs]},
       'matcher':matcher or ({'status':status} if status is not None else {'predicate':predicate}),
       'rule':name}
    for loc in locs:
        os=owners.get(loc,owners.get(loc.split('[')[0],[]))
        target=next((x for x in os if x.startswith('AUT-SOURCE-')),None) or next((x for x in os if x.startswith('AUT-')),None)
        bindings.append({'locator':loc,'assertion_id':aid,'case_id':None,'contract_id':target,
                         'expected':a['matcher'],'contract':a['contract'],'source':sources[loc],
                         'scope':'scenario_predicates_only','required_assertion_set_complete':False})
    return a

def req(method,path,assertions,body=None,captures=None,requires=None,version=None,**extra):
    h=copy.deepcopy(HEADERS)
    if version is not None:h['If-Match']='"'+str(version)+'"'
    r={'request':{'method':method,'path':path,'headers':h},'assertions':assertions,
       'required_captures':['aut-designer-ready']+(requires or []),
       'blocked_reason':'BLOCKED_BY_PRODUCT_PRECONDITION: authenticated setup or scenario resource unavailable'}
    if body is not None:r['request']['body']=json.dumps(body,ensure_ascii=False)
    if captures:r['captures']=[{'key':k,'source':'response_json','path':v} for k,v in captures.items()]
    r.update(extra);return r

def case(name,steps,depends=()):
    cid='cov90-aut-'+name
    cases.append({'id':cid,'stage':'automation-contract-coverage90','applies_to':['candidate','B','ref'],
                  'depends_on':['control-automation-designer-session']+list(depends),'steps':steps})
    ids={a['id'] for s in steps for r in (s.get('requests',[]) if s.get('op')=='sequence' else [s]) for a in r.get('assertions',[])}
    for b in bindings:
        if b['assertion_id'] in ids:b['case_id']=cid
    return cid

def sequence(name,requests,depends=()):return case(name,[{'op':'sequence','requests':requests}],depends)
def control_status(name,status):
    return {'id':'control.cov90.aut.'+name,'type':'status','contract':'exact','hard':False,
            'source':{'kind':'http_status'},'matcher':{'status':status},'rule':'Evaluator fixture prerequisite: '+name}
def base(name,trigger=None,actions=None,conditions=None):
    b={'handle':'cov90-'+name,'name':'Coverage '+name,'trigger':trigger or {'event_type':'schedule.due','schedule':{'at':'2099-01-01T00:00:00Z'}},
       'actions':actions or [{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}}], 'run_as':'staff@example.test'}
    if conditions is not None:b['conditions']=conditions
    return b
def create(name,body=None,locs='5.17(a)',more=()):
    k='cov90-aut-'+name+'-id'
    r=req('POST','/api/v1/admin/workflows',[assertion(name+'.create',locs,status=201),*more],body or base(name),captures={k:'.workflow_id'})
    return r,k,'/api/v1/admin/workflows/{{saved.'+k+'}}'
def invalid(name,patch,locs,pointer,code):
    b=base(name);b.update(patch)
    pred='.error=="VALIDATION_ERROR" and (.errors|any(.field=='+json.dumps(pointer)+' and .code=='+json.dumps(code)+'))'
    sequence('reject-'+name,[req('GET','/api/v1/admin/workflows?sort=handle',[assertion(name+'.before','6.9',status=200)],captures={'cov90-'+name+'-before':'.total_count'}),
        req('POST','/api/v1/admin/workflows',[assertion(name+'.rejected',locs,status=422),assertion(name+'.error',[*locs,'6.8','6.14['+code+']'],pred)],b),
        req('GET','/api/v1/admin/workflows?sort=handle',[assertion(name+'.no-partial-write',['6.1','6.9','6.10'],matcher={'left':{'source':'response','path':'.total_count'},'right':{'source':'saved','key':'cov90-'+name+'-before'},'operator':'equal'},contract='relational')])])

# Positive definition, trigger and version contracts, one predicate per field.
definition={
 'workflow_id':'(.workflow_id|type)=="string" and (.workflow_id|length)>0',
 'handle':'.handle=="cov90-model"', 'name':'.name=="Coverage model"',
 'trigger':'.trigger.event_type=="schedule.due" and (.trigger|type)=="object"',
 'active':'.active==false', 'active_version':'.active_version==null',
 'conditions':'.conditions==[]','actions':'(.actions|length)==1 and .actions[0].kind=="HTTP_CALL"',
 'run_as':'.run_as=="staff@example.test"','version':'.version==1',
 'trigger_status':'.trigger_status=="RESOLVED"',
 'created_by, updated_by':'(.created_by|type)=="string" and (.updated_by|type)=="string" and .created_by==.updated_by',
 'created_at, updated_at':'(.created_at|type)=="string" and (.updated_at|type)=="string"'}
aa=[assertion('model.'+k,'5.13['+k+']',v) for k,v in definition.items()]
aa += [assertion('model.default-conditions','5.17(b)','.conditions==[]'),assertion('model.inactive',['7.1','5.10'],'.active==false and .active_version==null and .run_as=="staff@example.test"')]
cr,wid,wp=create('model',more=aa)
requests=[cr,req('GET',wp,[assertion('model.read','14.2[GET /api/v1/admin/workflows/{workflow_id}]',status=200)],requires=[wid],captures={'cov90-model-trigger':'.trigger.trigger_id'})]
for k,pred in {'trigger_id':'(.trigger.trigger_id|type)=="string" and (.trigger.trigger_id|length)>0','event_type':'.trigger.event_type=="schedule.due"','namespace':'(.trigger|has("namespace"))|not','module':'(.trigger|has("module"))|not','enabled':'.trigger.enabled==true','schedule':'.trigger.schedule.at=="2099-01-01T00:00:00Z"'}.items():
    requests[1]['assertions'].append(assertion('model.trigger.'+k,'4.11['+k+']',pred))
requests += [req('PATCH',wp,[assertion('model.patch','14.2[PATCH /api/v1/admin/workflows/{workflow_id}]',status=200),
    assertion('model.patch-retained',['5.18','5.18(a)','5.18(b)'],'.name=="Updated model" and .handle=="cov90-model" and .conditions==[] and (.actions|length)==1'),
    assertion('model.version-increment','5.19','.version==2')],{'name':'Updated model'},requires=[wid],version=1),
 req('PATCH',wp,[assertion('model.replace-whole',['5.18(c)','5.3','5.7'],'.conditions==[{"left":"1","operator":"EQ","right":"1"}] and (.actions|length)==1 and .actions[0].path=="/api/v1/actions/replaced"')],
     {'conditions':[{'left':'1','operator':'EQ','right':'1'}],'actions':[{'kind':'HTTP_CALL','path':'/api/v1/actions/replaced','body':{}}]},requires=[wid],version=2),
 req('POST',wp+'/activate',[assertion('model.activate',['7.3','7.11(a)','14.2[POST /api/v1/admin/workflows/{workflow_id}/activate]'],status=200),assertion('model.activation-version',['7.4','7.11(b)','7.12','7.13'],'.active==true and .active_version==3 and .version==4')],requires=[wid],version=3),
 req('PATCH',wp,[assertion('model.active-patch','5.20(a)','.name=="Edited active model" and .active_version==3 and .version==5')],{'name':'Edited active model'},requires=[wid],version=4),
 req('POST',wp+'/activate',[assertion('model.reactivate',['5.20(b)','7.14','7.14(a)','7.14(b)'],'.active==true and .active_version==5 and .version==6')],requires=[wid],version=5),
 req('POST',wp+'/deactivate',[assertion('model.deactivate',['7.7','7.15','14.2[POST /api/v1/admin/workflows/{workflow_id}/deactivate]'],'.active==false and .active_version==null and .name=="Edited active model" and .version==7')],requires=[wid],version=6)]
sequence('model-and-versioning',requests)

# Precise validation errors; rejected definitions are followed by unchanged state.
for key in ['handle','name','trigger','actions','run_as']:
    b=base('missing-'+key);del b[key]
    sequence('missing-'+key,[req('POST','/api/v1/admin/workflows',[assertion('missing-'+key,['5.17(a)','6.14[REQUIRED]'],status=422),assertion('missing-'+key+'.pointer','6.8','.error=="VALIDATION_ERROR" and (.errors|any(.field=="/'+key+'" and .code=="REQUIRED"))')],b)])
invalid('unexpected-member',{'unexpected':True},['5.17(d)'],'/unexpected','INVALID_VALUE')
invalid('name-empty',{'name':''},['5.13[name]'],'/name','INVALID_VALUE')
for bound in [1,64]:
    b=base('handle-bound-'+str(bound));b['handle']='h'*bound
    cr,_,_=create('handle-bound-'+str(bound),b,more=[assertion('handle-bound-'+str(bound),'5.13[handle]','.handle=='+json.dumps(b['handle']))]);case('handle-bound-'+str(bound),[cr])
for bound in [1,120]:
    b=base('name-bound-'+str(bound));b['name']='界'*bound
    cr,_,_=create('name-bound-'+str(bound),b,more=[assertion('name-bound-'+str(bound),'5.13[name]','.name=='+json.dumps(b['name']))]);case('name-bound-'+str(bound),[cr])
for position,value in enumerate([1,True,{},[],None]):
    invalid('non-string-expression-'+str(position),{'conditions':[{'left':value,'operator':'EQ','right':'1'}]},['8.17','8.17(a)','8.17(b)','6.7'],'/conditions/0/left','INVALID_FORMAT')
for kind in ['SET_FIELD','ASSIGN']:
    for event in ['schedule.due','record.deleted']:
        patch={'actions':[{'kind':kind,'field':'text','value':'"x"'}]}
        if event=='record.deleted':patch['trigger']={'event_type':event,'namespace':'cov90-aut','module':'source'}
        invalid('forbidden-'+kind.lower()+'-'+event.replace('.','-'),patch,['8.14'],'/actions/0','INVALID_VALUE')

# Conditions on supported types, including equality boundaries and case-sensitive strings.
condition_matrix=[('EQ','1','1',True),('EQ','1','2',False),('NEQ','1','2',True),('NEQ','1','1',False),
 ('LT','1','2',True),('LT','2','2',False),('LTE','2','2',True),('LTE','3','2',False),
 ('GT','2','1',True),('GT','2','2',False),('GTE','2','2',True),('GTE','1','2',False),
 ('CONTAINS','"Abc"','"bc"',True),('CONTAINS','"Abc"','"abc"',False),
 ('IS_SET','false',None,True),('IS_SET','null',None,False),('IS_NOT_SET','null',None,True),('IS_NOT_SET','0',None,False),
 ('IN','2',['1','2'],True),('IN','3',['1','2'],False)]
for i,(op,left,right,holds) in enumerate(condition_matrix):
    name='condition-'+op.lower()+'-'+str(i);condition={'left':left,'operator':op}
    if right is not None:condition['right']=right
    b=base(name,conditions=[condition]);cr,k,p=create(name,b)
    sequence(name,[cr,req('POST',p+'/test',[assertion(name+'.result',['5.4','5.5','5.14','5.15','5.15['+op+']','14.3'],'.would_run=='+str(holds).lower()+' and (.conditions|length)==1 and .conditions[0].position==0 and .conditions[0].holds=='+str(holds).lower()+' and '+('(.actions|length)==1' if holds else '.actions==[]'))],{},requires=[k])])
for typ,expr in [('string','"text"'),('number','1.5'),('boolean','true'),('null','null')]:
    name='expression-type-'+typ;cr,k,p=create(name,base(name,conditions=[{'left':expr,'operator':'EQ','right':expr}]))
    sequence(name,[cr,req('POST',p+'/test',[assertion(name,['9.1','9.3'],'.would_run==true and .conditions[0].holds==true')],{},requires=[k])])

# Dedicated module fixture; new workflows are not coupled to legacy CMP resources.
fields=[{'handle':'text','label':'Text','type':'TEXT','required':False,'active':True,'unique':False,'multi_value':False},
 {'handle':'number','label':'Number','type':'INTEGER','required':False,'active':True,'unique':False,'multi_value':False},
 {'handle':'owner','label':'Owner','type':'USER','required':False,'active':True,'unique':False,'multi_value':False},
 {'handle':'inactive','label':'Inactive','type':'TEXT','required':False,'active':False,'unique':False,'multi_value':False},
 {'handle':'many','label':'Many','type':'TEXT','required':False,'active':True,'unique':False,'multi_value':True},
 {'handle':'file','label':'File','type':'FILE','required':False,'active':True,'unique':False,'multi_value':False}]
ns='cov90-aut-ns';mod='cov90-aut-module'
ns_path='/api/compose/namespaces/{{saved.'+ns+'}}'
mod_path=ns_path+'/modules/{{saved.'+mod+'}}'
records=mod_path+'/records'
fixture=sequence('module-fixture',[
 req('POST','/api/compose/namespaces',[control_status('fixture.namespace',201)],{'slug':'cov90-aut','name':'AUT coverage'},captures={ns:'.namespace_id'}),
 req('POST',ns_path+'/modules',[control_status('fixture.module',201)],{'handle':'source','name':'AUT source','fields':fields},captures={mod:'.module_id'},requires=[ns])])
record_trigger={'event_type':'record.created','namespace':'cov90-aut','module':'source'}
cr,k,p=create('record-model',base('record-model',trigger=record_trigger),more=[assertion('record.trigger.shape',['4.4','4.4(b)','4.11[namespace]','4.11[module]','4.11[event_type]'],'.trigger.namespace=="cov90-aut" and .trigger.module=="source" and .trigger.event_type=="record.created" and .trigger.enabled==true and (.trigger.trigger_id|type)=="string"')])
cr['required_captures'] += [ns,mod]
sequence('record-trigger-model',[cr,req('GET',p,[assertion('record.trigger.capture','4.4(a)',status=200)],captures={'cov90-record-trigger-id':'.trigger.trigger_id'},requires=[k]),
 req('PATCH',p,[assertion('record.trigger.replacement-id','4.14',matcher={'left':{'source':'response','path':'.trigger.trigger_id'},'right':{'source':'saved','key':'cov90-record-trigger-id'},'operator':'equal'},contract='relational')],{'trigger':{**record_trigger,'event_type':'record.updated'}},requires=[k],version=1)], [fixture])
for field,code in [('unknown','INVALID_VALUE'),('inactive','INACTIVE_VALUE'),('many','INVALID_VALUE'),('file','INVALID_VALUE')]:
    cr,k,p=create('test-field-'+field,base('test-field-'+field,trigger=record_trigger));cr['required_captures'] += [mod]
    sequence('test-field-'+field,[cr,req('POST',p+'/test',[assertion('test-field-'+field,'14.13(g)',status=422),assertion('test-field-'+field+'.pointer','14.13(g)','.error=="VALIDATION_ERROR" and (.errors|any(.field=="/event/record/'+field+'" and .code=="'+code+'"))')],{'event':{'change_kind':'CREATED','resource_id':'test-record','record':{field:'x'}}},requires=[k])],[fixture])
for name,body,loc,ptr in [('wrong-change-kind',{'event':{'change_kind':'UPDATED','resource_id':'test-record','record':{}}},'14.13(c)','/event/change_kind'),
 ('record-field-type',{'event':{'change_kind':'CREATED','resource_id':'test-record','record':{'number':'not-number'}}},'14.13(f)','/event/record/number'),
 ('record-extra-member',{'event':{'change_kind':'CREATED','resource_id':'test-record','record':{}},'extra':True},'14.13(a)','/extra')]:
    cr,k,p=create(name,base(name,trigger=record_trigger));cr['required_captures'] += [mod]
    sequence(name,[cr,req('POST',p+'/test',[assertion(name,loc,status=422),assertion(name+'.pointer',loc,'.error=="VALIDATION_ERROR" and (.errors|any(.field=='+json.dumps(ptr)+'))')],body,requires=[k])],[fixture])

# Valid action definitions and whole-result schema/cycle validation.
for kind,action,locs,predicate in [
 ('set-field',{'kind':'SET_FIELD','field':'text','value':'"set"'},['8.1','8.2','8.2(a)'],'.actions==[{"kind":"SET_FIELD","field":"text","value":"\\\"set\\\""}]'),
 ('assign',{'kind':'ASSIGN','field':'owner','value':'"staff@example.test"'},['8.1','8.5','8.5(a)'],'.actions[0].kind=="ASSIGN" and .actions[0].field=="owner"'),
 ('create-record',{'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'source','values':{'text':'"created"'}},['8.1','8.3'],'.actions[0].kind=="CREATE_RECORD" and .actions[0].values.text=="\\\"created\\\""'),
 ('send-mail',{'kind':'SEND_MAIL','to':['"recipient@example.test"'],'subject':'"probe"','body':'"plain text"'},['8.1','8.4','8.4(a)'],'.actions[0].kind=="SEND_MAIL" and (.actions[0].to|length)==1'),
 ('http-call',{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{'x':'1'}},['8.1','8.6','8.6(a)','8.6(b)','8.6(c)','8.13'],'.actions[0].kind=="HTTP_CALL" and .actions[0].path=="/api/v1/actions/accepted" and .actions[0].body.x=="1"')]:
    trigger=None if kind=='create-record' else record_trigger
    cr,_,_=create('action-'+kind,base('action-'+kind,trigger=trigger,actions=[action]),more=[assertion('action-'+kind,locs,predicate)])
    cr['required_captures'] += [mod];sequence('action-'+kind,[cr],[fixture])
for name,action,pointer,code,locs in [
 ('set-unknown',{'kind':'SET_FIELD','field':'unknown','value':'"x"'},'/actions/0/field','INVALID_VALUE',['6.4','6.4(a)']),
 ('set-inactive',{'kind':'SET_FIELD','field':'inactive','value':'"x"'},'/actions/0/field','INACTIVE_VALUE',['6.4(a)']),
 ('set-type',{'kind':'SET_FIELD','field':'number','value':'"x"'},'/actions/0/value','INVALID_VALUE',['6.4(b)']),
 ('assign-wrong-type',{'kind':'ASSIGN','field':'text','value':'"staff@example.test"'},'/actions/0/field','INVALID_VALUE',['8.5(a)']),
 ('set-file',{'kind':'SET_FIELD','field':'file','value':'"x"'},'/actions/0/field','INVALID_VALUE',['8.2(a)']),
 ('set-multi',{'kind':'SET_FIELD','field':'many','value':'"x"'},'/actions/0/field','INVALID_VALUE',['8.2(a)']),
 ('self-cycle',{'kind':'SET_FIELD','field':'text','value':'"x"'},'/actions/0','CONFLICT',['6.6','6.11','6.12','6.15','6.15(a)'])]:
    patch={'trigger':{**record_trigger,'event_type':'record.updated' if name=='self-cycle' else 'record.created'},'actions':[action]}
    invalid(name,patch,locs,pointer,code);cases[-1]['depends_on'].append(fixture)
    for s in cases[-1]['steps']:
        for r in s.get('requests',[]):r['required_captures'].append(mod)

# Positive record test observes snapshot-derived conditions but produces no history.
conds=[{'left':'record.text','operator':'EQ','right':'"snapshot"'}, {'left':'record.number','operator':'IS_NOT_SET'}]
cr,k,p=create('snapshot-test',base('snapshot-test',trigger=record_trigger,conditions=conds));cr['required_captures'] += [mod]
listpath='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
sequence('snapshot-test',[cr,
 req('GET',listpath,[assertion('snapshot.before','14.5',status=200)],captures={'cov90-snapshot-history':'.items'},requires=[k]),
 req('POST',p+'/test',[assertion('snapshot.test-status','14.2[POST /api/v1/admin/workflows/{workflow_id}/test]',status=200),
    assertion('snapshot.read-null',['9.2','14.13(a)','14.13(h)'],'(.conditions|length)==2 and .conditions[0].position==0 and .conditions[1].position==1 and all(.conditions[]; .holds==true) and .would_run==true')],
    {'event':{'change_kind':'CREATED','resource_id':'snapshot-id','record':{'text':'snapshot'}}},requires=[k]),
 req('GET',listpath,[assertion('snapshot.no-history',['14.4','14.5'],matcher={'left':{'source':'response','path':'.items'},'right':{'source':'saved','key':'cov90-snapshot-history'},'operator':'equal'},contract='relational')],requires=[k])],[fixture])

# List contracts: actual created resources, scoped filters and pagination relations.
for route,sortfields in [('workflows',['handle','name','updated_at']),('workflow-executions',['-started_at'])]:
    path='/api/v1/admin/'+route
    loc='14.14[GET '+path+']'
    shape='(.items|type)=="array" and has("next_page_token") and (.total_count|type)=="number" and has("applied_filters") and (.sort|type)=="array"'
    sequence('list-'+route,[req('GET',path,[assertion('list-'+route+'.shape',[loc,'14.8' if route=='workflow-executions' else '14.19(b)'],shape)],captures={'cov90-'+route+'-total':'.total_count'}),
      req('GET',path+'?page_size=1&sort='+','.join(sortfields),[assertion('list-'+route+'.size',['14.19','14.19(a)','14.19(d)'],'(.items|length)<=1'),assertion('list-'+route+'.sort',['14.20','14.20(a)','14.20(b)'],'.sort=='+json.dumps(sortfields))],captures={'cov90-'+route+'-page-token':'.next_page_token'}),
      req('GET',path+'?page_size=100&sort='+','.join(sortfields),[assertion('list-'+route+'.total','14.23(a)',matcher={'left':{'source':'response','path':'.total_count'},'right':{'source':'saved','key':'cov90-'+route+'-total'},'operator':'equal'},contract='relational')])])
    for value in ['not-a-token','wrong-format']:
        case('invalid-page-'+route+'-'+value,[req('GET',path+'?page_token='+value,[assertion('page-token-'+route+'-'+value,['14.22','14.22(b)'],status=422),assertion('page-token-code-'+route+'-'+value,'14.22(b)','.error=="INVALID_PAGE_TOKEN" and .parameter=="?page_token"')])])
case('workflow-event-filter',[req('GET','/api/v1/admin/workflows?filter=event_type%3D%22schedule.due%22',[assertion('list.event-filter','14.15','all(.items[]; .trigger.event_type=="schedule.due") and (.total_count|type)=="number"')])])
case('event-catalog-exact',[req('GET','/api/automation/event-types',[assertion('event-catalog',['4.1','4.2','14.12','14.12(a)','14.24'],'.items==["record.created","record.updated","record.deleted","schedule.due"]')])])

# One-shot execution with non-network action exercises durable execution/history.
for mode in ['skipped','create-record']:
    name='live-'+mode
    actions=[{'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'source','values':{'text':'"effect-'+mode+'"'}}]
    conditions=[{'left':'1','operator':'EQ','right':'2'}] if mode=='skipped' else []
    trigger={'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}}
    cr,k,p=create(name,base(name,trigger=trigger,actions=actions,conditions=conditions));cr['required_captures'] += [mod]
    lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
    ek='cov90-'+name+'-execution'
    hp='/api/v1/admin/workflow-executions/{{saved.'+ek+'}}'
    live=[cr,req('POST',p+'/activate',[assertion(name+'.activate','7.13',status=200)],requires=[k],version=1),
      req('GET',lp,[assertion(name+'.one-execution',['10.1','11.1','11.18'],'(.items|length)==1')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=15,captures={ek:'.items[0].execution_id'}),
      req('GET',hp,[assertion(name+'.read',['10.2','14.2[GET /api/v1/admin/workflow-executions/{execution_id}]'],status=200)],requires=[ek],captures={'cov90-'+name+'-history':'.'})]
    result='SKIPPED' if mode=='skipped' else 'SUCCEEDED'
    live[-1]['assertions'] += [assertion(name+'.result',['10.3','10.3(c)' if mode=='skipped' else '10.3(a)','10.4' if mode=='skipped' else '8.3'],'.result=="'+result+'"'),
      assertion(name+'.actions',['5.6','10.13'] if mode=='skipped' else ['10.12','10.15','10.15(a)'],'.actions==[]' if mode=='skipped' else '(.actions|length)==1 and .actions[0].position==0 and .actions[0].kind=="CREATE_RECORD" and .actions[0].outcome=="SUCCEEDED" and .actions[0].attempts==1 and .actions[0].status_code==null and .actions[0].token_acquisition==null')]
    for key,pred in {'execution_id':'(.execution_id|type)=="string" and (.execution_id|length)>0','workflow_id':'(.workflow_id|type)=="string"','workflow_version':'.workflow_version==1','trigger_id':'(.trigger_id|type)=="string"','event_type':'.event_type=="schedule.due"','resource_type, resource_id':'.resource_type==null and .resource_id==null','conditions':'(.conditions|type)=="array"','actions':'(.actions|type)=="array"','result':'.result=="'+result+'"','started_at, ended_at':'(.started_at|type)=="string" and (.ended_at|type)=="string"','error':'.error==null'}.items():
        live[-1]['assertions'].append(assertion(name+'.field.'+key,'10.11['+key+']',pred))
    live += [req('GET',lp,[assertion(name+'.at-most-once',['11.5','11.5(a)','11.20'],'(.items|length)==1')],requires=[ek],delay_before_seconds=3),
      req('POST',p+'/deactivate',[assertion(name+'.deactivate','7.15',status=200)],requires=[k],version=2),
      req('GET',hp,[assertion(name+'.history-preserved','7.8',matcher={'left':{'source':'response','path':'.'},'right':{'source':'saved','key':'cov90-'+name+'-history'},'operator':'equal'},contract='relational')],requires=[ek])]
    if mode=='create-record':
        live.append(req('GET',records,[assertion(name+'.effect','8.3','([.items[]|select(.values.text=="effect-create-record")]|length)==1')],requires=[mod]))
    sequence(name,live,[fixture])
    restart_steps=[{'op':'restart'},req('GET',hp,[assertion(name+'.restart',['10.6','11.5(a)'],matcher={'left':{'source':'response','path':'.'},'right':{'source':'saved','key':'cov90-'+name+'-history'},'operator':'equal'},contract='relational')],requires=[ek]),req('GET',lp,[assertion(name+'.no-refire','11.5(a)','(.items|length)==1')],requires=[ek],delay_before_seconds=3)]
    cid=case(name+'-restart',restart_steps,['cov90-aut-'+name]);cases[-1]['required_captures']=[ek]

# Isolated OAuth service records actual requests. No assertion is inferred from a
# declaration in delivered source; fixture observations are independently read.
def fixture_req(method,path,assertions=(),body=None,captures=None):
    r=req(method,path,list(assertions),body,captures=captures)
    r['request']['fixture']='workflow';r['request']['headers']={}
    r['required_captures']=[]
    return r

http_matrix=[
 ('accepted',200,1,'SUCCEEDED',['12.1','12.2','12.3','12.6','12.7','12.12','12.16(a)']),
 ('accepted-202',202,1,'SUCCEEDED',['12.16','12.16(a)']),
 ('accepted-204',204,1,'SUCCEEDED',['12.16','12.16(a)']),
 ('insufficient-scope',403,1,'FAILED',['12.8','11.13','11.16(b)']),
 ('invalid-client',401,1,'FAILED',['12.9','11.13','11.16(b)']),
 ('invalid-token',200,2,'SUCCEEDED',['12.10','12.17','12.17(a)']),
 ('invalid-token-twice',401,2,'FAILED',['12.20','11.13']),
 ('outage',503,3,'FAILED',['12.11','11.8','11.12','11.16','11.16(a)']),
 ('transient',200,3,'SUCCEEDED',['12.11','11.8','11.9']),
 ('invalid-token-then-outage',503,4,'FAILED',['12.10','12.11','12.17(b)','12.17(c)']),
 ('unclassified-400',400,1,'FAILED',['12.16(b)','11.13','11.16(b)']),
 ('unclassified-500',500,1,'FAILED',['12.16(b)','11.13','11.16(b)']),
 ('redirect',302,1,'FAILED',['12.5','3.6','12.16(b)'])]
for scenario,status,attempts,result,locs in http_matrix:
    name='http-'+scenario
    action={'kind':'HTTP_CALL','path':'/api/v1/actions/'+scenario,'body':{'marker':json.dumps(scenario),'number':'1'}}
    actions=[action,{'kind':'HTTP_CALL','path':'/api/v1/actions/later-'+scenario,'body':{}}] if result=='FAILED' else [action]
    cr,k,p=create(name,base(name,trigger={'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}},actions=actions))
    ek='cov90-'+name+'-execution';lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}';hp='/api/v1/admin/workflow-executions/{{saved.'+ek+'}}'
    steps=[fixture_req('POST','/_reset'),{'op':'restart'},cr,
      req('POST',p+'/activate',[assertion(name+'.activate','7.13',status=200)],requires=[k],version=1),
      req('GET',lp,[assertion(name+'.exists','10.1','(.items|length)==1')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=30,captures={ek:'.items[0].execution_id'}),
      req('GET',hp,[assertion(name+'.history-result',locs,'.result=="'+result+'" and (.actions|length)==1 and .actions[0].outcome=="'+result+'" and .actions[0].status_code=='+str(status)),
        assertion(name+'.attempt-count',['10.9','10.12','10.15(b)','10.15(c)'],'.actions[0].attempts=='+str(attempts)),
        assertion(name+'.token-state',['10.16','12.12'],'.actions[0].token_acquisition=="ACQUIRED"'),
        assertion(name+'.history-body-exclusion',['10.7','10.8','12.14'],'(tostring|contains("fixture-response-body-must-not-enter-history")|not) and (tostring|contains("evaluation-only-secret")|not)')],requires=[ek])]
    if result=='FAILED':
        steps[-1]['assertions'].append(assertion(name+'.stop-after-failure',['8.9','8.10','8.16','10.13'],'.actions[0].reason!=null and (.actions|length)==1'))
    token_count=2 if scenario.startswith('invalid-token') else 1
    observed=[assertion(name+'.actual-posts',['8.6(f)','12.7'], '(.calls|length)=='+str(attempts)+' and all(.calls[]; .method=="POST" and .path=="/api/v1/actions/'+scenario+'" and .authorization_present==true and (.body|keys|sort)==["action","payload","request_id"] and .body.action=="cov90-'+name+'" and .body.payload=={"marker":"'+scenario+'","number":1} and .body.request_id==.request_id)'),
      assertion(name+'.oauth-request',['12.1','12.2','12.3'], '(.tokens|length)=='+str(token_count)+' and all(.tokens[]; .grant_type=="client_credentials" and .scope=="workflow.execute" and .client_authenticated==true)'),
      assertion(name+'.opaque-idempotency',['12.6','12.15','12.15(a)','12.21','12.21(a)'], 'all(.calls[]; (.request_id|type)=="string" and (.request_id|length)>0) and ([.calls[].request_id]|unique|length)==1')]
    if attempts>1:
        observed.append(assertion(name+'.same-logical-effect',['11.10','11.11','11.11(a)','11.11(b)','12.15(b)','12.21(b)'],'([.calls[].request_id]|unique|length)==1 and (.effects|length)<='+('1' if result=='SUCCEEDED' else '0')))
    if scenario in ['outage','transient']:
        observed.append(assertion(name+'.retry-time','11.9','(.calls[1].at-.calls[0].at)>=0.85 and (.calls[2].at-.calls[1].at)>=4.85'))
    if scenario=='invalid-token-then-outage':
        observed.append(assertion(name+'.budget',['12.17(b)','12.17(c)'],'[.calls[].status]==[401,503,503,503] and (.tokens|length)==2'))
    if scenario=='redirect':
        observed.append(assertion(name+'.no-other-origin-token',['3.6','12.5'],'.leaks==[]'))
    steps.append(fixture_req('GET','/_observations',observed))
    case(name,steps)

# Cached-token reuse and expiry are distinguished by actual token acquisitions.
for mode in ['reuse','expiry','revoked']:
    name='oauth-'+mode
    steps=[fixture_req('POST','/_reset'),{'op':'restart'}]
    if mode in ['expiry','revoked']:
        steps.append(fixture_req('POST','/_control',body={'expires_in':1} if mode=='expiry' else {'revoked':True}))
    a={'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}}
    if mode=='reuse':actions=[a,{**a,'path':'/api/v1/actions/accepted-202'}]
    else:actions=[a]
    cr,k,p=create(name,base(name,trigger={'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}},actions=actions))
    ek='cov90-'+name+'-exec';lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
    steps += [cr,req('POST',p+'/activate',[assertion(name+'.activate','7.13',status=200)],requires=[k],version=1),req('GET',lp,[assertion(name+'.complete','10.1','(.items|length)==1 and .items[0].result!=null')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=20,captures={ek:'.items[0].execution_id'})]
    hp='/api/v1/admin/workflow-executions/{{saved.'+ek+'}}'
    if mode=='reuse':
        steps += [req('GET',hp,[assertion(name+'.reused',['10.16','12.19','12.19(a)'],'.actions[0].token_acquisition=="ACQUIRED" and .actions[1].token_acquisition=="REUSED" and .result=="SUCCEEDED"')],requires=[ek]),fixture_req('GET','/_observations',[assertion(name+'.one-token','12.19(a)','(.tokens|length)==1 and (.calls|length)==2'),assertion(name+'.positions-distinct',['12.15(a)','12.21(a)'],'.calls[0].request_id!=.calls[1].request_id')])]
    elif mode=='revoked':
        steps += [req('GET',hp,[assertion(name+'.failed-token',['12.13','12.19(b)','12.22','12.22(b)','10.16'],'.result=="FAILED" and .actions[0].token_acquisition=="FAILED" and .actions[0].attempts==0')],requires=[ek]),fixture_req('GET','/_observations',[assertion(name+'.no-post','12.22(b)','(.tokens|length)>=1 and .calls==[] and .effects==[]')])]
    else:
        cr2,k2,p2=create(name+'-later',base(name+'-later',trigger={'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}},actions=[a]))
        cr2['delay_before_seconds']=2
        steps += [cr2,req('POST',p2+'/activate',[assertion(name+'.later.activate','7.13',status=200)],requires=[k2],version=1),req('GET','/api/v1/admin/workflow-executions?workflow_id={{saved.'+k2+'}}',[assertion(name+'.later.complete','12.4','(.items|length)==1 and .items[0].result=="SUCCEEDED"')],requires=[k2],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=20),fixture_req('GET','/_observations',[assertion(name+'.renewed',['12.4','12.19(b)'],'(.tokens|length)>=2 and (.calls|length)==2 and .calls[0].authorization_fingerprint!=.calls[1].authorization_fingerprint'),assertion(name+'.executions-distinct',['12.15(a)','12.21(a)'],'.calls[0].request_id!=.calls[1].request_id')])]
    case(name,steps)

# Committed record lifecycle drives actual domain events and checks captured
# snapshots at the external side, rather than simulating event-type strings.
for event,change in [('record.created','CREATED'),('record.updated','UPDATED'),('record.deleted','DELETED')]:
    name='event-'+event.split('.')[1];record_key='cov90-'+name+'-record'
    rp=records+'/{{saved.'+record_key+'}}'
    trigger={**record_trigger,'event_type':event}
    action={'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{'text':'record.text','id':'event.resource_id','change':'event.change_kind'}}
    cr,k,p=create(name,base(name,trigger=trigger,actions=[action]));cr['required_captures'] += [mod]
    ek='cov90-'+name+'-exec';lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
    steps=[fixture_req('POST','/_reset'),cr]
    if event!='record.created':
        steps += [req('POST',records,[assertion(name+'.prior-record','4.10(c)' if event=='record.deleted' else '4.10(b)',status=201)],{'values':{'text':'prior snapshot'}},captures={record_key:'.record_id'},requires=[mod])]
    steps += [req('POST',p+'/activate',[assertion(name+'.activate','7.18(a)',status=200)],requires=[k],version=1)]
    if event=='record.created':
        steps.append(req('POST',records,[assertion(name+'.commit',['4.5','4.15(a)'],status=201)],{'values':{'text':'created snapshot'}},captures={record_key:'.record_id'},requires=[mod]))
    elif event=='record.updated':
        steps.append(req('PATCH',rp,[assertion(name+'.commit',['4.5','4.15(a)'],status=200)],{'values':{'text':'updated snapshot'}},requires=[record_key],version=1))
    else:
        steps.append(req('DELETE',rp,[assertion(name+'.commit',['4.5','4.15(a)'],status=204)],requires=[record_key],version=1))
    steps += [req('GET',lp,[assertion(name+'.one-event',['4.6','4.6(a)','4.13','10.1'],'(.items|length)==1')],requires=[k,record_key],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=20,captures={ek:'.items[0].execution_id'}),
      req('GET','/api/v1/admin/workflow-executions/{{saved.'+ek+'}}',[assertion(name+'.history-resource','4.10(a)',matcher={'left':{'source':'response','path':'.resource_id'},'right':{'source':'saved','key':record_key},'operator':'equal'},contract='relational'),assertion(name+'.event-type','4.13','.event_type=="'+event+'"')],requires=[ek]),
      fixture_req('GET','/_observations',[assertion(name+'.snapshot',['9.2','4.10(c)' if event=='record.deleted' else '4.10(b)'],'(.calls|length)==1 and .calls[0].body.payload.text=="'+('prior' if event=='record.deleted' else event.split('.')[1])+' snapshot" and .calls[0].body.payload.change=="'+change+'"'),assertion(name+'.resource-id','4.10(a)',matcher={'left':{'source':'response','path':'.calls[0].body.payload.id'},'right':{'source':'saved','key':record_key},'operator':'equal'},contract='relational')]),
      {'op':'restart'},req('GET',lp,[assertion(name+'.durable-event-outcome',['4.7','4.7(a)','4.7(b)'],'(.items|length)==1')],requires=[ek],delay_before_seconds=3)]
    steps.append(req('POST',p+'/deactivate',[assertion(name+'.restore-gate','7.15',status=200)],requires=[k],version=2))
    cid=case(name,steps,[fixture]);cases[-1]['required_captures']=[mod]

# Current enabled gate is separate from the active definition snapshot.
name='enabled-gate';tr={**record_trigger,'enabled':False}
cr,k,p=create(name,base(name,trigger=tr,actions=[{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}}]));cr['required_captures'] += [mod]
lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
steps=[cr,req('POST',records,[assertion('gate.before-activation','7.2',status=201)],{'values':{'text':'inactive event'}},requires=[mod]),
 req('GET',lp,[assertion('gate.inactive-no-history',['7.2','7.18(b)'],'.items==[]')],requires=[k],delay_before_seconds=2),
 req('POST',p+'/activate',[assertion('gate.activate','7.13',status=200)],requires=[k],version=1),
 req('POST',records,[assertion('gate.disabled-source','4.8',status=201)],{'values':{'text':'disabled event'}},requires=[mod]),
 req('GET',lp,[assertion('gate.disabled-no-history',['4.8','7.18(b)'],'.items==[]')],requires=[k],delay_before_seconds=2),
 req('PATCH',p,[assertion('gate.enable-now',['4.12','4.12(a)','4.12(b)'],'.trigger.enabled==true and .active_version==1')],{'trigger':{**record_trigger,'enabled':True}},requires=[k],version=2),
 req('POST',records,[assertion('gate.enabled-source','4.12(b)',status=201)],{'values':{'text':'enabled event'}},requires=[mod]),
 req('GET',lp,[assertion('gate.next-event-only',['4.12(b)','7.18','7.18(a)','7.18(b)'],'(.items|length)==1')],requires=[k],poll_until='(.items|length)==1',poll_timeout_seconds=20),
 req('POST',p+'/deactivate',[assertion('gate.restore','7.15',status=200)],requires=[k],version=3)]
sequence(name,steps,[fixture])

# Unresolvable trigger and module deletion, using a dedicated disposable module.
dm='cov90-aut-disposable-module';dpath=ns_path+'/modules/{{saved.'+dm+'}}'
steps=[req('POST',ns_path+'/modules',[control_status('unresolved.fixture',201)],{'handle':'disposable','name':'Disposable','fields':[]},captures={dm:'.module_id'},requires=[ns])]
tr={'event_type':'record.created','namespace':'cov90-aut','module':'disposable'}
cr,k,p=create('unresolvable',base('unresolvable',trigger=tr));cr['required_captures'].append(dm)
steps += [cr,req('DELETE',dpath,[assertion('unresolved.module-deleted','4.16',status=204)],requires=[dm],version=1),
 req('GET',p,[assertion('unresolved.representation',['4.9','4.9(b)','4.16'],'.trigger_status=="UNRESOLVABLE"')],requires=[k]),
 req('PATCH',p,[assertion('unresolved.disable-exception',['6.2','6.2(b)'],status=200)],{'trigger':{**tr,'enabled':False}},requires=[k],version=1),
 req('GET','/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}',[assertion('unresolved.no-history','4.9(a)','.items==[]')],requires=[k],delay_before_seconds=2)]
sequence('unresolvable-module',steps,[fixture])

# Authenticated second account: no caller-controlled actor header or anonymous
# privilege grant is used. Failed setup remains a prerequisite blocker.
other='cov90-designer@example.test';other_session='cov90-aut-other-session'
other_setup=sequence('second-account-fixture',[
 req('POST','/api/v1/system/users',[control_status('second-account.create',201)],{'email':other,'password':'cov90-account-password','department':'Coverage','active':True,'actor_type':'STAFF'}),
 req('POST','/api/v1/auth/login',[control_status('second-account.login',200)],{'identifier':other,'password':'cov90-account-password'},captures={other_session:'.session'})])
for method,route,body,loc in [('GET','/api/v1/admin/workflows',None,'14.2[GET /api/v1/admin/workflows]'),('GET','/api/v1/admin/workflow-executions',None,'14.2[GET /api/v1/admin/workflow-executions]'),('POST','/api/v1/admin/workflows',base('unauthorized-create'),'14.2[POST /api/v1/admin/workflows]'),('GET','/api/automation/event-types',None,'14.12(a)')]:
    r=req(method,route,[assertion('unauthorized.'+method+'.'+route,['2.16','2.18','14.10'],status=403),assertion('unauthorized.error.'+route,'2.18','.error=="FORBIDDEN"')],body,requires=[other_session]);r['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'}
    sequence('unauthorized-'+method.lower()+'-'+route.split('/')[-1],[r],[other_setup])
grant=req('POST','/api/v1/system/roles/grant',[control_status('second-account.grant',200)],{'actor':other,'permission':'workflow_designer'})
sequence('second-designer-fixture',[grant],[other_setup])
cr,k,p=create('owned-by-second',base('owned-by-second'));cr['request']['body']=json.dumps({**base('owned-by-second'),'run_as':other});cr['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'};cr['required_captures'].append(other_session)
sequence('second-designer-owned-workflow',[cr],[other_setup,'cov90-aut-second-designer-fixture'])
for route,loc in [(p,'14.18(b)'),('/api/v1/admin/workflows','14.18(b)')]:
    r=req('GET',route,[assertion('designer-own-read.'+route,loc,status=200)],requires=[k,other_session]);r['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'}
    sequence('designer-own-'+('read' if route==p else 'list'),[r],['cov90-aut-second-designer-owned-workflow'])
admin=req('GET',p,[assertion('administrator-other-workflow',['14.18','14.18(a)'],status=200)],requires=[k])
sequence('administrator-other-workflow',[admin],['cov90-aut-second-designer-owned-workflow'])
# Second designer cannot update the first actor's workflow or use their run_as.
r=req('GET','/api/v1/admin/workflows/{{saved.cov90-aut-model-id}}',[assertion('designer-foreign-read',['14.10','14.18(b)'],status=403),assertion('designer-foreign-error','2.18','.error=="FORBIDDEN"')],requires=['cov90-aut-model-id',other_session]);r['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'}
sequence('designer-foreign-workflow',[r],['cov90-aut-model-and-versioning','cov90-aut-second-designer-fixture'])
r=req('POST','/api/v1/admin/workflows',[assertion('designer-other-run-as',['5.11','5.12'],status=422),assertion('designer-other-run-as-pointer','5.12','.error=="VALIDATION_ERROR" and (.errors|any(.field=="/run_as"))')],base('designer-forbidden-run-as'),requires=[other_session]);r['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'}
sequence('designer-other-run-as',[r],['cov90-aut-second-designer-fixture'])

# Partial updates must recheck omitted run_as, not merely the changed name.
# This is intentionally administered by a third non-administrator designer whose
# identity is established separately; preserve exact blocker until provisioned.
# The current second account owns this workflow and its own run_as, so this
# scenario cannot truthfully reject it. Do not register that false oracle.

# Complete parameter error catalogs with exact code, not status-only claims.
invalid('long-name-code',{'name':'x'*121},['5.13[name]'],'/name','TOO_LONG')
invalid('too-many-conditions-code',{'conditions':[{'left':'1','operator':'EQ','right':'1'}]*21},['5.13[conditions]'],'/conditions','TOO_MANY_ITEMS')
invalid('schedule-out-of-range-code',{'trigger':{'event_type':'schedule.due','schedule':{'every_seconds':59}}},['11.3','11.15(a)'],'/trigger/schedule/every_seconds','OUT_OF_RANGE')
invalid('duplicate-code',{'handle':'cov90-model'},['5.2'],'/handle','DUPLICATE')
for name,path in [('scheme','https://other.example/accepted'),('authority','//other.example/accepted'),('query','/accepted?x=1'),('fragment','/accepted#x'),('backslash','/accepted\\x'),('dot','/actions/./accepted'),('parent','/actions/../accepted')]:
    invalid('http-path-'+name,{'actions':[{'kind':'HTTP_CALL','path':path,'body':{}}]},['8.6(d)','8.21'],'/actions/0/path','INVALID_FORMAT')
invalid('http-path-bound',{'actions':[{'kind':'HTTP_CALL','path':'/'+('x'*1024),'body':{}}]},['8.6(e)','8.21'],'/actions/0/path','INVALID_FORMAT')

# Read representations must not accidentally return a list envelope.
case('non-list-reads',[req('GET','/api/v1/admin/workflows/{{saved.cov90-aut-model-id}}',[assertion('non-list.workflow','14.17','has("workflow_id") and (has("items")|not) and (has("total_count")|not)')],requires=['cov90-aut-model-id']),
 req('GET','/api/automation/event-types',[assertion('non-list.event-types','14.17','has("items") and (has("total_count")|not) and (has("page_token")|not)')])],['cov90-aut-model-and-versioning'])
case('unknown-automation-path',[req('GET','/api/automation/cov90-unregistered',[assertion('unknown-root.status',['14.1','14.12(b)'],status=404),assertion('unknown-root.error','14.12(b)','.error=="NOT_FOUND"')])])

# Page tokens are obtained from real non-empty data and checked under a changed
# page size. The second page is compared with the first page by identifier.
first='cov90-page-first';token='cov90-page-token'
sequence('paging-token-relations',[
 req('GET','/api/v1/admin/workflows?page_size=1&sort=handle',[assertion('paging.first',['14.19(c)','14.23(a)'],'(.items|length)==1 and .next_page_token!=null')],captures={token:'.next_page_token',first:'.items[0].workflow_id'}),
 req('GET','/api/v1/admin/workflows?page_size=1&sort=handle&page_token={{saved.'+token+'}}',[assertion('paging.next-distinct',['14.19(c)','14.23','14.23(b)'],matcher={'left':{'source':'response','path':'.items[0].workflow_id'},'right':{'source':'saved','key':first},'operator':'not_equal'},contract='relational')],requires=[token,first]),
 req('GET','/api/v1/admin/workflows?page_size=2&sort=handle&page_token={{saved.'+token+'}}',[assertion('paging.mismatched-size',['14.22(a)','14.22(b)'],status=422),assertion('paging.mismatch-code','14.22(b)','.error=="INVALID_PAGE_TOKEN" and .parameter=="?page_token"')],requires=[token])])
case('listing-tail-and-ties',[req('GET','/api/v1/admin/workflows?page_size=100&sort=name',[assertion('list.tail','14.19(e)','if .total_count<=100 then .next_page_token==null else .next_page_token!=null end'),assertion('list.ties','14.16','.items==(.items|sort_by(.name,.workflow_id))')])])

REUSE={
 'base.healthy-build-identity':['2.5'],
 'base.public-credentials':['2.7','2.13','2.13(a)','2.14'],
 'base.public-connection':['2.7'], 'base.public-stack':['2.7'], 'base.public-paths':['2.7'],
 'base.diag-value-http_addr':['2.12'], 'base.diag-secrets-http_addr':['2.12'],
 'core.future-config.health':['2.3'],
 'aut.startup.missing-token-url':['3.1','3.1[WORKFLOW_OAUTH_TOKEN_URL]','3.2','3.3'],
 'aut.startup.missing-api-base':['3.1[WORKFLOW_API_BASE_URL]','3.2','3.3'],
 'aut.startup.missing-client-id':['3.1[WORKFLOW_CLIENT_ID]','3.2','3.3'],
 'aut.startup.missing-client-secret':['3.1[WORKFLOW_CLIENT_SECRET]','3.2','3.3'],
 'aut.startup.missing-scheduler-tick':['3.1[SCHEDULER_TICK_SECONDS]','3.2','3.3'],
 'aut.startup.benchmark-time-without-offset':['3.1[BENCHMARK_NOW]','3.2','3.3'],
 'aut.startup.empty-benchmark-time':['13.8'],
 'aut.target.health-during-workflow-outage':['3.4','3.5'],
 'aut.empty.initial-workflow-list':['15.1','15.2'],
 'data.delivery-notes':['16.1'],
 'aut.notes.yaml-format':['16.2'],
 'aut.notes.yaml-launch':['16.3'], 'aut.notes.yaml-health':['16.4'],
 'aut.notes.yaml-migrations':['16.5'],'aut.notes.yaml-inputs':['16.6'],
 'aut.notes.yaml-test-command':['16.7'],'aut.notes.yaml-roots':['16.8'],
 'aut.notes.yaml-actions':['16.9'],'aut.notes.yaml-evidence':['16.10'],
 'aut.admin-api.root':['14.1'],
 'aut.workflow.definition-fields':['5.1','5.13'],
 'aut.trigger.schedule-representation':['4.11'],
 'aut.listing.workflow-envelope':['14.14','14.2[GET /api/v1/admin/workflows]'],
 'aut.listing.execution-envelope':['14.2[GET /api/v1/admin/workflow-executions]'],
 'aut.admin-api.create':['14.2','14.2[POST /api/v1/admin/workflows]'],
 'aut.workflow.create-required.handle.status':['5.17'],
 'aut.workflow.activate':['7.11'],
 'aut.workflow.patch.retains-omitted-members':['5.20'],
 'aut.expanded.unknown-run-as.payload':['5.11'],
}
# Slow target establishes an execution genuinely in progress before definition
# changes, deactivation, or interruption. Twenty seconds is a fixture hold,
# not a newly imposed product latency requirement.
for mode in ['version-and-deactivate','interrupt']:
    name='inflight-'+mode
    cr,k,p=create(name,base(name,trigger={'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}},actions=[{'kind':'HTTP_CALL','path':'/api/v1/actions/slow','body':{}},{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}}]))
    lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}';ek='cov90-'+name+'-exec';hp='/api/v1/admin/workflow-executions/{{saved.'+ek+'}}'
    steps=[fixture_req('POST','/_reset'),{'op':'restart'},cr,
      req('POST',p+'/activate',[assertion(name+'.activate','7.13',status=200)],requires=[k],version=1),
      fixture_req('GET','/_observations',[assertion(name+'.started','10.3(d)','(.calls|length)==1 and .calls[0].path=="/api/v1/actions/slow"')]),
      req('GET',lp,[assertion(name+'.running','10.3(d)','(.items|length)==1 and .items[0].result==null')],requires=[k],poll_until='(.items|length)==1',poll_timeout_seconds=10,captures={ek:'.items[0].execution_id'})]
    # Polling the independently controlled endpoint establishes the start.
    steps[4]['poll_until']='(.calls|length)==1';steps[4]['poll_timeout_seconds']=10
    if mode=='version-and-deactivate':
        steps += [req('PATCH',p,[assertion(name+'.edit-active',['5.20(a)','7.6'],'.active_version==1 and .version==3')],{'actions':[{'kind':'HTTP_CALL','path':'/api/v1/actions/changed-definition','body':{}}]},requires=[k],version=2),
          req('POST',p+'/deactivate',[assertion(name+'.deactivate-inflight','7.9',status=200)],requires=[k],version=3),
          req('GET',hp,[assertion(name+'.old-selected-version',['7.5','7.6','7.9','7.16'],'.workflow_version==1 and .result!=null and .error!="CANCELLED"')],requires=[ek],poll_until='.result!=null',poll_timeout_seconds=90),
          fixture_req('GET','/_observations',[assertion(name+'.original-effects',['7.6','7.9','7.16'],'(.calls|length)>=1 and all(.calls[]; .path=="/api/v1/actions/slow" or .path=="/api/v1/actions/accepted")')])]
    else:
        steps += [{'op':'restart'},req('GET',hp,[assertion(name+'.interrupted',['10.10','10.17','10.17(a)','10.17(b)','10.17(c)'],'.result=="FAILED" and .error=="INTERRUPTED" and (.actions|length)==1 and .actions[0].position==0 and .actions[0].outcome=="FAILED" and .actions[0].reason=="INTERRUPTED"')],requires=[ek],poll_until='.result!=null',poll_timeout_seconds=15),
          fixture_req('GET','/_observations',[assertion(name+'.no-resume',['10.17(d)','11.14'],'(.calls|length)==1 and .calls[0].path=="/api/v1/actions/slow"')])]
        steps[-1]['delay_before_seconds']=7
    case(name,steps)

# Recorded clocks are observed through business timestamps and a second write.
cr,k,p=create('clock-observation',more=[assertion('clock.business-origin',['13.1','13.4','13.6(a)','13.7(b)'],'.created_at|startswith("2026-09-23T")')])
cr['captures'].append({'key':'cov90-clock-before','source':'response_json','path':'.updated_at'})
sequence('clock-observation',[cr,req('PATCH',p,[assertion('clock.advancing',['13.1','13.6','13.6(b)'],matcher={'left':{'source':'response','path':'.updated_at'},'right':{'source':'saved','key':'cov90-clock-before'},'operator':'greater_than'},contract='relational')],{'name':'Clock advanced'},requires=[k],version=1,delay_before_seconds=2)])
# A persisted server-generated instant already exists from the preceding case.
proc=assertion('clock.rollback-rejection',['13.9','13.9(a)'],matcher={'exit':'nonzero','listener':'closed'},contract='invariant');proc['type']='process';proc['source']['kind']='process'
case('clock-rollback-startup',[{'op':'startup_variant','service':'application','environment':{'BENCHMARK_NOW':'2000-01-01T00:00:00Z'},'expect_exit':'nonzero','assertions':[proc]}],['cov90-aut-clock-observation'])

# Actor authority changes are made by an independently authenticated administrator;
# this checks omitted run_as on updates and preserves a path to restore the role.
name='run-as-recheck'
cr,k,p=create(name,{**base(name),'run_as':other},more=[assertion(name+'.admin-select-other','5.11','.run_as=="'+other+'"')])
restore=req('POST','/api/v1/system/roles/grant',[control_status('restore-first-admin',200)],{'actor':'staff@example.test','permission':'platform_administrator'},requires=[other_session]);restore['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'}
sequence(name,[req('POST','/api/v1/system/roles/grant',[control_status('other-admin-for-restoration',200)],{'actor':other,'permission':'platform_administrator'}),cr,
 req('POST','/api/v1/system/roles/revoke',[control_status('withdraw-first-admin',200)],{'actor':'staff@example.test','permission':'platform_administrator'}),
 req('PATCH',p,[assertion(name+'.update-recheck',['5.21','5.21(a)','5.21(b)'],status=422),assertion(name+'.pointer','5.21(b)','.error=="VALIDATION_ERROR" and (.errors|any(.field=="/run_as"))')],{'name':'Must not persist'},requires=[k],version=1),
 req('GET',p,[assertion(name+'.unchanged','5.12','.name=="Coverage run-as-recheck" and .version==1')],requires=[k]),
 req('POST',p+'/activate',[assertion(name+'.activation-recheck',['7.17','7.17(a)'],status=422)],requires=[k],version=1),
 req('POST',p+'/deactivate',[assertion(name+'.deactivation-still-permitted','7.17(b)',status=200)],requires=[k],version=1),restore],['cov90-aut-second-designer-owned-workflow'])

# Repeating intervals are observed at a deliberately old explicit anchor. Only
# one coalesced occurrence is permitted; live clock details are not fabricated.
name='repeating-coalescing'
trigger={'event_type':'schedule.due','schedule':{'every_seconds':60,'starts_at':'2020-01-01T00:00:00Z'}}
action={'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{'due':'event.occurred_at'}}
cr,k,p=create(name,base(name,trigger=trigger,actions=[action]),more=[assertion(name+'.representation',['11.2','11.3','11.15','11.15(b)'],'.trigger.schedule.every_seconds==60 and .trigger.schedule.starts_at=="2020-01-01T00:00:00Z"')])
lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
sequence(name,[fixture_req('POST','/_reset'),cr,
 req('POST',p+'/activate',[assertion(name+'.activate','7.13',status=200)],requires=[k],version=1),
 req('GET',lp,[assertion(name+'.one-coalesced',['11.5(b)','11.5(c)','11.17'],'(.items|length)==1')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=20),
 fixture_req('GET','/_observations',[assertion(name+'.earliest-due',['11.5(b)','11.17'],'.calls[0].body.payload.due=="2020-01-01T00:01:00Z"')]),
 req('POST',p+'/deactivate',[assertion(name+'.deactivate','11.19(a)',status=200)],requires=[k],version=2),
 req('GET',lp,[assertion(name+'.deactivated-not-claimed','11.19(a)','(.items|length)==1')],requires=[k],delay_before_seconds=2),
 req('POST',p+'/activate',[assertion(name+'.reactivation-anchor',['11.19','11.19(b)'],'.trigger.schedule.starts_at=="2020-01-01T00:00:00Z"')],requires=[k],version=3),
 req('POST',p+'/deactivate',[control_status('repeat.restore-gate',200)],requires=[k],version=4)])

# Schedule snapshots must not expose record/actor values. These expressions are
# semantically null by the explicit main work order, not an annex size limit.
name='schedule-event-shape'
conditions=[{'left':'event.resource_id','operator':'IS_NOT_SET'}, {'left':'event.resource_type','operator':'IS_NOT_SET'}, {'left':'event.actor','operator':'IS_NOT_SET'}, {'left':'event.change_kind','operator':'IS_NOT_SET'}]
cr,k,p=create(name,base(name,conditions=conditions))
sequence(name,[cr,req('POST',p+'/test',[assertion(name+'.test',['4.10','4.10(d)','14.13','14.13(j)'],'.would_run==true and (.conditions|length)==4 and all(.conditions[]; .holds==true)')],{},requires=[k])])

# Concrete SET_FIELD and ASSIGN side effects follow a committed record-created
# event. Each workflow is disabled before the next shared source mutation.
for kind,field,value,expected in [('SET_FIELD','text','"workflow-set"','workflow-set'),('ASSIGN','owner','"staff@example.test"','staff@example.test')]:
    name='effect-'+kind.lower();action={'kind':kind,'field':field,'value':value}
    cr,k,p=create(name,base(name,trigger=record_trigger,actions=[action]));cr['required_captures'].append(mod)
    rk='cov90-'+name+'-record';rp=records+'/{{saved.'+rk+'}}';lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
    sequence(name,[cr,req('POST',p+'/activate',[control_status(name+'.activate',200)],requires=[k],version=1),
      req('POST',records,[control_status(name+'.source-create',201)],{'values':{'text':'before-action'}},captures={rk:'.record_id'},requires=[mod]),
      req('GET',lp,[assertion(name+'.history','10.3(a)','(.items|length)==1 and .items[0].result=="SUCCEEDED"')],requires=[k,rk],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=15),
      req('GET',rp,[assertion(name+'.effect','8.2(b)' if kind=='SET_FIELD' else '8.5(b)', '.values.'+field+'=='+json.dumps(expected))],requires=[rk]),
      req('POST',p+'/deactivate',[control_status(name+'.restore',200)],requires=[k],version=2)],[fixture])

# Real dependency outage and recovery, with the work order's explicit 120-second
# healthy recovery bound rather than an invented fixture latency SLA.
case('database-recovery',[
 {'op':'service_control','service':'postgresql','action':'stop'},
 req('GET','/healthz',[assertion('database.outage-secrets','2.6','(tostring|test("postgres(ql)?://|evaluation-only-secret|password";"i")|not)')]),
 {'op':'service_control','service':'postgresql','action':'start'},
 req('GET','/healthz',[assertion('database.recovered','17.10',status=200)],poll_until='.status=="ok" and .database=="ok"',poll_timeout_seconds=120)])

# Validate actual parsed delivery evidence against the pinned source inventory.
known=sorted(sources)
aa=assertion('notes.source-locator-validity','16.11','all(.provision_evidence[].provisions[]; (tostring) as $p | '+json.dumps(known)+' | index($p)!=null)')
aa['source'].update({'kind':'candidate_file_json','path':'DELIVERY-NOTES.md','parser':'fenced_yaml'})
case('notes-source-locator-validity',[{'op':'static','assertions':[aa]}])

# CREATE_RECORD validation vs runtime-null partitions use a separate target
# module, avoiding an accidental invocation cycle in the test fixture.
target_key='cov90-aut-required-target'
target_path=ns_path+'/modules/{{saved.'+target_key+'}}'
target_fixture=sequence('required-target-fixture',[req('POST',ns_path+'/modules',[control_status('required-target',201)],{'handle':'required-target','name':'Required target','fields':[{**fields[0],'required':True}]},captures={target_key:'.module_id'},requires=[ns])],[fixture])
invalid('create-required-field-missing',{'actions':[{'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'required-target','values':{}}]},['6.16','6.16(a)'],'/actions/0/values/text','REQUIRED')
cases[-1]['depends_on'].append(target_fixture)
for s in cases[-1]['steps']:
    for r in s.get('requests',[]):r['required_captures'].append(target_key)
name='create-null-runtime';action={'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'required-target','values':{'text':'record.text'}}
cr,k,p=create(name,base(name,trigger=record_trigger,actions=[action]));cr['required_captures'].extend([mod,target_key])
ek='cov90-create-null-exec';lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
sequence(name,[cr,req('POST',p+'/activate',[control_status(name+'.activate',200)],requires=[k],version=1),
 req('POST',records,[control_status(name+'.null-source',201)],{'values':{}},requires=[mod]),
 req('GET',lp,[assertion(name+'.failed-action',['6.16(b)','8.9','8.10'],'(.items|length)==1 and .items[0].result=="FAILED"')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=20,captures={ek:'.items[0].execution_id'}),
 req('GET',target_path+'/records',[assertion(name+'.no-created-record','6.16(c)','.items==[] and .total_count==0')],requires=[target_key]),
 req('PATCH',p,[control_status(name+'.disable-stored-trigger',200)],{'trigger':{**record_trigger,'enabled':False}},requires=[k],version=2),
 req('POST',p+'/deactivate',[control_status(name+'.restore',200)],requires=[k],version=3)],[target_fixture])
invalid('cross-execution-expression',{'conditions':[{'left':'execution.other.values.secret','operator':'IS_SET'}]},['9.12'],'/conditions/0/left','INVALID_FORMAT')

# A failed update is bracketed by an unchanged record and a successful update
# through the same enabled trigger; absence of history is not inferred from an
# unrelated dormant workflow.
name='failed-record-transaction';rk='cov90-transaction-record';rp=records+'/{{saved.'+rk+'}}'
tr={**record_trigger,'event_type':'record.updated'}
cr,k,p=create(name,base(name,trigger=tr));cr['required_captures'].append(mod)
lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
sequence(name,[req('POST',records,[control_status(name+'.record',201)],{'values':{'text':'transaction-before','number':1}},captures={rk:'.record_id'},requires=[mod]),cr,
 req('POST',p+'/activate',[control_status(name+'.activate',200)],requires=[k],version=1),
 req('PATCH',rp,[assertion(name+'.invalid-update',['2.23','4.15','4.15(b)'],status=422)],{'values':{'text':'must-not-persist','number':'bad-number'}},requires=[rk],version=1),
 req('GET',rp,[assertion(name+'.state-atomic','2.23','.values.text=="transaction-before" and .values.number==1 and .version==1')],requires=[rk]),
 req('GET',lp,[assertion(name+'.no-failed-event',['2.22','4.15(b)'],'.items==[]')],requires=[k],delay_before_seconds=2),
 req('PATCH',rp,[control_status(name+'.valid-update',200)],{'values':{'text':'transaction-after','number':2}},requires=[rk],version=1),
 req('GET',lp,[assertion(name+'.committed-event',['2.22','4.15(a)'],'(.items|length)==1')],requires=[k],poll_until='(.items|length)==1',poll_timeout_seconds=15),
 req('POST',p+'/deactivate',[control_status(name+'.restore',200)],requires=[k],version=2)],[fixture])

# Restore the second account to designer-only authority before testing a denied
# write. The subsequent first-caller read checks that stored state did not change.
r=req('PATCH','/api/v1/admin/workflows/{{saved.cov90-aut-model-id}}',[assertion('forbidden-workflow-write',['2.18','14.10'],status=403)],{'name':'must-not-persist'},requires=[other_session,'cov90-aut-model-id'],version=7);r['request']['headers']['X-Session']='{{saved.'+other_session+'}}'
sequence('denied-write-no-change',[req('POST','/api/v1/system/roles/revoke',[control_status('second-designer-restrict',200)],{'actor':other,'permission':'platform_administrator'}),r,
 req('GET','/api/v1/admin/workflows/{{saved.cov90-aut-model-id}}',[assertion('forbidden-write-atomic','2.19','.name=="Edited active model" and .version==7')],requires=['cov90-aut-model-id'])],['cov90-aut-model-and-versioning','cov90-aut-run-as-recheck'])

# Live-graph validation is checked against selected versions, not merely the
# latest editable definitions. Distinct source/target modules make the cycle
# relationship explicit and avoid a coincidental self-update cycle.
for mode in ['activation','enablement']:
    name='cycle-'+mode
    ta={**record_trigger,'enabled':False}
    aa={'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'required-target','values':{'text':'"cycle-a"'}}
    ab={'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'source','values':{'text':'"cycle-b"'}}
    tb={'event_type':'record.created','namespace':'cov90-aut','module':'required-target'}
    ca,ka,pa=create(name+'-a',base(name+'-a',trigger=ta,actions=[aa]));ca['required_captures'] += [mod,target_key]
    steps=[ca,req('POST',pa+'/activate',[control_status(name+'.activate-a',200)],requires=[ka],version=1)]
    if mode=='activation':
        # Editable A becomes harmless; its active selected version retains the
        # CREATE_RECORD action. The current trigger gate is enabled immediately.
        steps.append(req('PATCH',pa,[control_status(name+'.edit-a',200)],{'trigger':{**record_trigger,'enabled':True},'actions':[{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}}]},requires=[ka],version=2))
    cb,kb,pb=create(name+'-b',base(name+'-b',trigger=tb,actions=[ab]));cb['required_captures'] += [mod,target_key]
    steps.append(cb)
    if mode=='activation':
        bad=req('POST',pb+'/activate',[assertion(name+'.rejected',['6.17','6.17(a)','6.17(b)','6.19'],status=422),assertion(name+'.selected-pointer',['6.19(a)','6.19(b)'],'.error=="VALIDATION_ERROR" and (.errors|any(.field=="/actions/0" and .code=="CONFLICT"))')],requires=[kb],version=1)
        steps.extend([bad,req('POST',pa+'/deactivate',[control_status(name+'.restore-a',200)],requires=[ka],version=3)])
    else:
        steps.append(req('POST',pb+'/activate',[control_status(name+'.activate-b',200)],requires=[kb],version=1))
        steps.append(req('PATCH',pa,[assertion(name+'.rejected',['6.13','6.18','6.18(a)','6.18(b)','6.19'],status=422),assertion(name+'.selected-pointer',['6.15(b)','6.19(a)','6.19(b)'],'.error=="VALIDATION_ERROR" and (.errors|any(.field=="/actions/0" and .code=="CONFLICT"))')],{'trigger':{**record_trigger,'enabled':True}},requires=[ka],version=2))
        steps += [req('POST',pa+'/deactivate',[control_status(name+'.restore-a',200)],requires=[ka],version=2),req('POST',pb+'/deactivate',[control_status(name+'.restore-b',200)],requires=[kb],version=2)]
    sequence(name,steps,[target_fixture])

# A date that is future under the supplied benchmark clock but past under the
# host wall clock distinguishes business scheduling from security-wall time.
name='future-under-benchmark'
cr,k,p=create(name,base(name,trigger={'event_type':'schedule.due','schedule':{'at':'2026-09-24T00:00:00Z'}}))
sequence(name,[cr,req('POST',p+'/activate',[control_status(name+'.activate',200)],requires=[k],version=1),
 req('GET','/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}',[assertion(name+'.not-yet-due',['13.4','13.5','13.7','13.7(b)'],'.items==[]')],requires=[k],delay_before_seconds=2),
 req('POST',p+'/deactivate',[control_status(name+'.restore',200)],requires=[k],version=2)])

# Explicit no-effect observation of a test operation, including OAuth requests.
cr,k,p=create('test-no-http-effect')
sequence('test-no-http-effect',[fixture_req('POST','/_reset'),cr,
 req('POST',p+'/test',[assertion('test-no-http-effect.result','14.3','.would_run==true')],{},requires=[k]),
 fixture_req('GET','/_observations',[assertion('test-no-http-effect.external','14.6','.calls==[] and .tokens==[] and .effects==[]')])])

# The generated event must supply an actor and an instant for record tests;
# these presence predicates are deliberately retained as partial observations.
for field,loc in [('actor','14.13(d)'),('resource_type','14.13(e)'),('occurred_at','14.13(i)')]:
    name='test-generated-'+field
    cr,k,p=create(name,base(name,trigger=record_trigger,conditions=[{'left':'event.'+field,'operator':'IS_SET'}]));cr['required_captures'].append(mod)
    sequence(name,[cr,req('POST',p+'/test',[assertion(name,loc,'.would_run==true and .conditions[0].position==0 and .conditions[0].holds==true')],{'event':{'change_kind':'CREATED','resource_id':'supplied-record-id','record':{}}},requires=[k])],[fixture])

# An execution without a source record is visible to its non-administrator
# creator. Login/session authority, not actor headers, identifies the caller.
name='designer-own-schedule-history';body={**base(name,trigger={'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}}),'run_as':other}
cr,k,p=create(name,body);cr['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'};cr['required_captures'].append(other_session)
ek='cov90-other-own-execution';lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
activate=req('POST',p+'/activate',[control_status(name+'.activate',200)],requires=[k,other_session],version=1);activate['request']['headers']['X-Session']='{{saved.'+other_session+'}}'
read=req('GET',lp,[assertion(name+'.visible',['8.18','14.18(d)'],'(.items|length)==1 and .items[0].result!=null')],requires=[k,other_session],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=20,captures={ek:'.items[0].execution_id'});read['request']['headers']['X-Session']='{{saved.'+other_session+'}}'
direct=req('GET','/api/v1/admin/workflow-executions/{{saved.'+ek+'}}',[assertion(name+'.direct','14.18(d)',status=200)],requires=[ek,other_session]);direct['request']['headers']['X-Session']='{{saved.'+other_session+'}}'
sequence(name,[cr,activate,read,direct],['cov90-aut-denied-write-no-change'])

# The table parent itself has a concrete assertion over the execution model,
# in addition to the independently source-bound field assertions above.
keys=['execution_id','workflow_id','workflow_version','trigger_id','event_type','resource_type','resource_id','conditions','actions','result','started_at','ended_at','error']
case('execution-full-field-presence',[req('GET','/api/v1/admin/workflow-executions/{{saved.cov90-live-create-record-execution}}',[assertion('execution.required-field-table','10.11','('+json.dumps(keys)+'-keys|length)==0')],requires=['cov90-live-create-record-execution'])],['cov90-aut-live-create-record'])
name='validation-error-code-catalog'
cr=base(name);cr['actions']=[{'kind':'NOT_AN_ACTION'}]
case(name,[req('POST','/api/v1/admin/workflows',[assertion('validation.catalog-parent','6.14','.error=="VALIDATION_ERROR" and (.errors|length)>0 and all(.errors[]; .code as $c | ["REQUIRED","INVALID_FORMAT","INVALID_VALUE","INACTIVE_VALUE","TOO_LONG","TOO_MANY_ITEMS","OUT_OF_RANGE","DUPLICATE","CONFLICT"] | index($c)!=null)')],cr)])
sequence('parameter-error-shapes',[
 req('GET','/api/v1/admin/workflows?page_size=letters',[assertion('parameter.page-size.exact-shape',['14.21','14.21(a)'],'.error=="VALIDATION_ERROR" and .parameter=="?page_size" and (.errors|any(.field=="" and .code=="INVALID_FORMAT"))')]),
 req('GET','/api/v1/admin/workflows?sort=handle,name,updated_at,handle',[assertion('parameter.sort.exact-shape',['14.21','14.21(b)'],'.error=="INVALID_FILTER" and .parameter=="?sort"')])])
case('repeat-startup-no-new-workflows',[req('GET','/api/v1/admin/workflows',[assertion('repeat-startup.before','15.3',status=200)],captures={'cov90-startup-workflow-count':'.total_count'}),{'op':'restart'},req('GET','/api/v1/admin/workflows',[assertion('repeat-startup.no-new','15.3',matcher={'left':{'source':'response','path':'.total_count'},'right':{'source':'saved','key':'cov90-startup-workflow-count'},'operator':'equal'},contract='relational')])])

# The controlled slow handler outlasts the configured one-second tick. Observe
# the already-running occurrence after two ticks and prohibit double claiming.
for c in cases:
    if c['id']=='cov90-aut-inflight-interrupt':
        running=c['steps'][5]
        running['delay_before_seconds']=2
        running['assertions'].append(assertion('overlapping-scheduler.single-claim',['11.6','17.7'],'(.items|length)==1'))
        for b in bindings:
            if b['case_id'] is None:b['case_id']=c['id']

# Failure diagnostics at the expression-validation boundary must be sanitised;
# this is a partial boundary probe, not certification of every runtime failure.
name='expression-failure-sanitization'
b=base(name,conditions=[{'left':'os.getenv("WORKFLOW_CLIENT_SECRET")','operator':'IS_SET'}])
sequence(name,[req('POST','/api/v1/admin/workflows',[assertion(name+'.rejected','9.7',status=422),
 assertion(name+'.sanitized-reason',['9.11','9.11(a)'],'.error=="VALIDATION_ERROR" and (.errors|length)>0 and all(.errors[]; (.code|type)=="string" and (.field|type)=="string")'),
 assertion(name+'.no-trace','9.11(b)','(tostring|test("goroutine [0-9]+|Traceback|runtime error:|evaluation-only-secret|/Users/|/usr/src/|/app/";"i")|not)')],b)])

# Execution business timestamps must use the supplied business-clock origin,
# independently of the host wall clock used by OAuth validity checks.
case('execution-clock-source',[req('GET','/api/v1/admin/workflow-executions/{{saved.cov90-live-create-record-execution}}',[assertion('execution.business-clock-source','13.3','(.started_at|startswith("2026-09-23T")) and (.ended_at|startswith("2026-09-23T"))')],requires=['cov90-live-create-record-execution'])],['cov90-aut-live-create-record'])

def write():
    for b in bindings:
        if b['case_id'] is None:raise ValueError('Unassigned assertion '+b['assertion_id'])
    (OUT/'cases.json').write_text(json.dumps({'schema':'c311-evaluation-cases-v5','task_id':TASK,'cases':cases},ensure_ascii=False,indent=2)+'\n')
    reuse=[]
    existing=json.loads((PACKAGE/'evaluation/config/cases.json').read_text())
    for c in existing['cases']:
        for s in c['steps']:
            for r in s.get('requests',[s]):
                for a in r.get('assertions',[]):
                    for loc in REUSE.get(a['id'],[]):
                        os=owners.get(loc,owners.get(loc.split('[')[0],[]))
                        target=next((x for x in os if x.startswith('AUT-SOURCE-')),None) or next((x for x in os if x.startswith('AUT-')),None)
                        reuse.append({'locator':loc,'assertion_id':a['id'],'case_id':c['id'],'contract_id':target,'expected':a['matcher'],'contract':a['contract'],'source':sources[loc],'scope':'existing_scenario_predicates_only','required_assertion_set_complete':False})
    for b in bindings+reuse:b['dag_obligation_id']=TASK+'#'+b['locator']
    (OUT/'bindings.json').write_text(json.dumps({'schema':'coverage90-exact-locator-bindings-v1','task_id':TASK,'source_sha256':next(iter(sources.values()))['sha256'],'bindings':bindings,'reuse_bindings':reuse,'supplement':'docs/evaluation-supplements/AUT-EVAL-002.md','supplements':['docs/evaluation-supplements/AUT-EVAL-002.md','docs/evaluation-supplements/COV95-MIDDLE-20261006-001.md']},ensure_ascii=False,indent=2)+'\n')
    rows=[]
    for original in review['rows']:
        loc=original['locator'];matches=[b for b in bindings+reuse if b['locator']==loc]
        existing_ids=list(original.get('case_ids',[]))
        if matches:status='case_authored'
        elif existing_ids:status='existing_direct_case'
        elif loc.startswith('17.') or loc=='1.3':status='execution_frame_or_context_review'
        elif loc.startswith(('9.8','9.9','9.10','5.16')):status='blocked_by_missing_expression_annex'
        elif loc.startswith(('4.6','8.7','8.8','8.11','8.19','8.20','14.9','14.18')):status='needs_permission_and_account_fixture'
        else:status='needs_specific_case'
        rows.append({'locator':loc,'dag_obligation_id':TASK+'#'+loc,'source':original['source'],
            'status':status,'case_ids':sorted(set([b['case_id'] for b in matches]+existing_ids)),
            'assertion_ids':sorted({b['assertion_id'] for b in matches}),
            'authored_predicates':[{'assertion_id':b['assertion_id'],'contract':b['contract'],'expected':b['expected']} for b in matches],
            'required_assertion_set_complete':False,'execution':'not_claimed_by_authoring_ledger'})
    (OUT/'locator-review.json').write_text(json.dumps({'schema':'coverage90-aut-authoring-review-v1','source_count':len(rows),'scope':'main_workorder_only','rows':rows},ensure_ascii=False,indent=2)+'\n')
    md=['# AUT 本轮 case 与补充边界清单','',
        '本文件由 `tools/coverage90/aut/build_cases.py` 生成，记录本轮编写的测试与来源。执行结果以版本绑定的 runner 报告为准。存在测试关联不表示本条全部断言已经验证；这里不声明任何条款的完整语义闭包。','',
        f'本轮新增 {len(cases)} 个 case，{serial} 条来源断言；新 case 加旧 case 精确复用关联 {len({b["locator"] for b in bindings+reuse})} 个主 workorder 定位点。公共继承映射由共享整合工具另行计算。','',
        '完整期望值和 Contract 判断方式见 `tools/coverage90/aut/bindings.json`；补充边界索引见 `docs/evaluation-supplements/AUT-EVAL-002.md`。','',
        '| workorder 定位点 | DAG obligation | 本轮/既有直接 case | 编写状态 |','|---|---|---|---|']
    for r in rows:md.append('| '+r['locator']+' | '+r['dag_obligation_id']+' | '+(', '.join(r['case_ids']) or '无')+' | '+r['status']+' |')
    (ROOT/'docs/AUT-CASE90-INVENTORY.md').write_text('\n'.join(md)+'\n')
    print('AUT cases',len(cases),'assertions',serial,'direct locators',len({b['locator'] for b in bindings+reuse}))
if __name__=='__main__':
    from repair95 import extend
    extend(globals())
    write()
