"""Executable past-due firing/history probes; failed firing blocks dependent history checks."""
import json,copy,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent.parent;task=p.parent.name

_LAYOUT=__import__('json').loads((p/'config/layout.json').read_text())['paths']
def layout_name(name):return _LAYOUT.get(name,name)
c=json.loads((p / 'config/cases.json').read_text());m=json.loads((p / 'config/manifest.json').read_text());pr=json.loads((p / 'config/contract-evaluators.json').read_text());dag=json.loads(subprocess.check_output(['ruby','-ryaml','-rjson','-e','puts JSON.generate(YAML.load_file(ARGV[0]))',str(p.parent/'R/contract-dag.yaml')]))
for n in pr['nodes']:
 for ob in n['observables']:ob['assertion_ids']=[a for a in ob['assertion_ids'] if not a.startswith('aut.engine.')]
nodes={n['contract_id']:n for n in pr['nodes']};owners={o['source']['locator']:o['target_ids'] for o in dag['source_obligations'] if o['source']['task_id']==task};added=[];index=[];headers={'X-Session':'{{saved.aut-designer-session}}'}
def a(name,loc,kind,predicate,contract='invariant'):
 aid='aut.engine.'+name
 source={'kind':'http_status' if kind=='status' else 'json_response','provisions':[{'task_id':task,'artifact':'R/work-order.md','locator':loc}]}
 aa={'id':aid,'type':kind,'contract':'exact' if kind=='status' else contract,'hard':False,'source':source,'matcher':{'status':predicate} if kind=='status' else {'predicate':predicate},'rule':'AUT '+loc+': '+name}
 targets=owners.get(loc,owners.get(loc.split('[')[0],[]));target=next((x for x in targets if x.startswith('AUT-SOURCE-')),None) or next((x for x in targets if x.startswith('AUT-')),targets[0]);n=nodes[target];n['observables'][0]['assertion_ids'].append(aid)
 if n['coverage']=='deferred':n['coverage']='partial'
 n['limitations']=list(dict.fromkeys(n.get('limitations',[])+['Engine probes cover the documented scenario only; no complete observable assertion-set certification.']))
 index.append({'assertion_id':aid,'source_locator':loc,'contract_id':target,'observable_id':n['observables'][0]['observable_id'],'matcher':aa['matcher'],'contract':aa['contract']});return aa

def req(method,path,asserts,body=None,**kw):
 r={'request':{'method':method,'path':path,'headers':copy.deepcopy(headers)},'assertions':asserts,'required_captures':['aut-designer-ready']}
 if body is not None:r['request']['body']=json.dumps(body)
 r.update(kw);return r

def case(name,steps,depends=()):
 cid='aut-engine-'+name;added.append({'id':cid,'stage':'automation-engine','applies_to':['candidate','B','ref'],'depends_on':['control-automation-designer-session']+list(depends),'steps':steps})
base={'name':'Engine contract probe','trigger':{'event_type':'schedule.due','schedule':{'at':'2020-01-01T00:00:00Z'}},'actions':[{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}},{'kind':'HTTP_CALL','path':'/api/v1/actions/never-after-failure','body':{}}],'run_as':'staff@example.test'}
for mode in ['skipped','refused']:
 body=copy.deepcopy(base);body['handle']='aut-engine-'+mode
 if mode=='skipped':body['conditions']=[{'left':'1','operator':'EQ','right':'2'}]
 wid='engine-'+mode+'-workflow';eid='engine-'+mode+'-execution';listpath='/api/v1/admin/workflow-executions?workflow_id={{saved.'+wid+'}}';wfpath='/api/v1/admin/workflows/{{saved.'+wid+'}}'
 create=req('POST','/api/v1/admin/workflows',[a(mode+'.create','5.17(a)','status',201)],body,captures=[{'key':wid,'source':'response_json','path':'.workflow_id'}])
 activate=req('POST',wfpath+'/activate',[a(mode+'.activate','7.13','status',200)],blocked_reason='BLOCKED_BY_PRODUCT_PRECONDITION: workflow creation failed; upstream aut.engine.'+mode+'.create');activate['request']['headers']['If-Match']='"1"'
 observe=req('GET',listpath,[a(mode+'.observe-status','14.7','status',200),a(mode+'.exists','10.1','json','(.items|length)==1')],delay_before_seconds=3,poll_until='(.items|length)>0',poll_timeout_seconds=3,captures=[{'key':eid,'source':'response_json','path':'.items[0].execution_id'}],blocked_reason='BLOCKED_BY_PRODUCT_PRECONDITION: workflow creation failed; upstream aut.engine.'+mode+'.create')
 case(mode+'-firing',[{'op':'sequence','requests':[create,activate,observe]}])
 hp='/api/v1/admin/workflow-executions/{{saved.'+eid+'}}';blocked='BLOCKED_BY_PRODUCT_PRECONDITION: no execution record observed; upstream aut.engine.'+mode+'.exists'
 shape=[a(mode+'.read-status','14.2[GET /api/v1/admin/workflow-executions/{execution_id}]','status',200)]
 for key,pred in [('execution_id','has("execution_id") and .execution_id!=null'),('workflow_id','has("workflow_id") and .workflow_id!=null'),('workflow_version','.workflow_version==1'),('trigger_id','has("trigger_id") and .trigger_id!=null'),('event_type','.event_type=="schedule.due"'),('resource_type, resource_id','.resource_type==null and .resource_id==null'),('conditions','(.conditions|type)=="array"'),('actions','(.actions|type)=="array"'),('result','(.result=="SUCCEEDED" or .result=="FAILED" or .result=="SKIPPED" or .result==null)'),('started_at, ended_at','(.started_at|type)=="string" and ((.ended_at|type)=="string" or .ended_at==null)'),('error','(.error==null or (.error|type)=="string")')]:shape.append(a(mode+'.field.'+key.replace(', ','-'),'10.11['+key+']','json',pred))
 if mode=='skipped':shape += [a(mode+'.condition-skip','10.4','json','.result=="SKIPPED" and .conditions==[{"position":0,"holds":false,"reason":null}]'),a(mode+'.no-actions','5.6','json','.actions==[]')]
 else:
  shape += [a(mode+'.terminal','10.3(b)','json','.result=="FAILED"'),a(mode+'.action-entry','10.12','json','(.actions|length)==1 and .actions[0].position==0 and .actions[0].kind=="HTTP_CALL" and .actions[0].outcome=="FAILED" and (.actions[0].reason|type)=="string" and .actions[0].status_code==null'),a(mode+'.no-later-action','10.13','json','(.actions|length)==1'),a(mode+'.token-requests-excluded','10.15(c)','json','.actions[0].attempts==0'),a(mode+'.token-acquisition','10.16','json','.actions[0].token_acquisition=="FAILED"'),a(mode+'.secret-exclusion','10.7','json','(tostring|contains("evaluation-only-secret"))|not')]
 read=req('GET',hp,shape,blocked_reason=blocked,poll_until='.result!=null',poll_timeout_seconds=15,required_state_predicate='.result!=null')
 case(mode+'-history',[read],['aut-engine-'+mode+'-firing'])
 repeat=req('GET',listpath,[a(mode+'.single-occurrence','11.5(a)','json','(.items|length)==1')],delay_before_seconds=3,blocked_reason=blocked,required_captures=['aut-designer-ready',eid])
 case(mode+'-single-occurrence',[repeat],['aut-engine-'+mode+'-history'])
 # Immutable history is compared across attempted writes, without inventing mutation status codes.
 before=req('GET',hp,[a(mode+'.before-write-status','10.5','status',200)],captures=[{'key':'engine-'+mode+'-history-before','source':'response_json','path':'.'}],blocked_reason=blocked)
 mut=[]
 for method in ['PATCH','DELETE']:
  aa={'id':'aut.engine.'+mode+'.mutation-'+method.lower(),'type':'status','contract':'invariant','hard':False,'source':{'kind':'http_status','provisions':[{'task_id':task,'artifact':'R/work-order.md','locator':'10.5'}]},'matcher':{'status_range':{'min':100,'max':599}},'rule':'No mutation status is prescribed; verify subsequent unchanged representation.'}
  n=nodes[owners['10.5'][0]];n['observables'][0]['assertion_ids'].append(aa['id']);mut.append(req(method,hp,[aa],{'result':'SUCCEEDED'} if method=='PATCH' else None,blocked_reason=blocked))
 rel=a(mode+'.immutable','10.5','json','true','relational');rel['matcher']={'left':{'source':'response','path':'.'},'right':{'source':'saved','key':'engine-'+mode+'-history-before'},'operator':'equal'}
 after=req('GET',hp,[a(mode+'.after-write-status','10.5','status',200),rel],blocked_reason=blocked)
 case(mode+'-history-immutable',[{'op':'sequence','requests':[before,*mut,after]}],['aut-engine-'+mode+'-history'])
 # Restart must retain the record and may not refire the past one-shot schedule.
 rel=a(mode+'.restart-history','10.6','json','true','relational');rel['matcher']={'left':{'source':'response','path':'.'},'right':{'source':'saved','key':'engine-'+mode+'-history-before'},'operator':'equal'}
 restart_before=copy.deepcopy(before);restart_before['assertions']=[a(mode+'.restart-before-status','10.6','status',200)]
 restart_repeat=copy.deepcopy(repeat);restart_repeat['assertions']=[a(mode+'.restart-single-occurrence','11.5(a)','json','(.items|length)==1')]
 case(mode+'-restart-persistence',[restart_before,{'op':'restart'},req('GET',hp,[a(mode+'.restart-read-status','10.6','status',200),rel],blocked_reason=blocked),restart_repeat],['aut-engine-'+mode+'-history'])
for x in added:
 if any(step.get('op')=='restart' for step in x['steps']):
  mode=x['id'].split('-')[2];x['required_captures']=['engine-'+mode+'-execution'];x['blocked_reason']='BLOCKED_BY_PRODUCT_PRECONDITION: no execution record observed; upstream aut.engine.'+mode+'.exists'
# Keep the supplied legal benchmark clock for the main deployment;13.8 is probed independently.
m['runtime']['env_defaults']['BENCHMARK_NOW']='2026-09-23T00:00:00Z';m['runtime']['env_defaults']['SCHEDULER_TICK_SECONDS']='1'
c['cases']=[x for x in c['cases'] if not x['id'].startswith('aut-engine-')]+added
for key in ['case_order','current_cases']:m[key]=[x for x in m[key] if not x.startswith('aut-engine-')]+[x['id'] for x in added]
m['contract_scope']={k:v for k,v in m['contract_scope'].items() if not k.startswith('aut-engine-')}
for x in added:m['contract_scope'][x['id']]='current'
for f,x in [('cases.json',c),('manifest.json',m),('contract-evaluators.json',pr),('engine-case-inventory.json',index)]: (p/layout_name(f)).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
print('engine cases',len(added),'assertions',len(index))
