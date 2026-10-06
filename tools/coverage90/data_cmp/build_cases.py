"""Source-linked black-box DATA/CMP additions. No candidate product edits.
Run from any directory. Emits native case registry fragments and locator maps.
"""
import json, pathlib, copy, urllib.parse, re
OUT=pathlib.Path(__file__).resolve().parent
ROOT=OUT.parents[2]
class Builder:
 def __init__(self,name,task):
  self.name=name; self.task=task;self.cases=[];self.links=[];self.serial=0
  ev=ROOT/'compressed-chains'/task/'evaluation'
  self.proj=json.loads((ev/'config/contract-evaluators.json').read_text())['nodes']
 def a(self,key,refs,pred=None,status=None,rule=None):
  self.serial+=1;id=f'cov90.{self.name}.{key}.{self.serial}'
  refs=refs.split() if isinstance(refs,str) else refs
  cs=[n['contract_id'] for n in self.proj if any(r['task_id']==self.task and set(r['provisions'])&set(refs) for r in n.get('requirement_source_refs',[]))]
  x={'id':id,'type':'status' if status is not None else 'json','contract':'exact' if status is not None else 'invariant','hard':False,'source':{'kind':'http_status' if status is not None else 'json_response'},'matcher':{'status':status} if status is not None else {'predicate':pred},'rule':rule or key,'workorder_refs':[{'task_id':self.task,'artifact':'R/work-order.md','provisions':refs}]}
  for p in refs:self.links.append({'source_task':self.task,'locator':p,'assertion_id':id,'contract_ids':cs,'case_id':None,'scope':'specific_assertion_not_semantic_closure'})
  return x
 def req(self,method,path,aa,body=None,capture=None,headers=None,**extra):
  r={'method':method,'path':path,'headers':headers if headers is not None else {'X-Session':f'{{{{saved.cov90-{self.name}-session}}}}','X-CSRF-Token':f'{{{{saved.cov90-{self.name}-csrf}}}}'}}
  if body is not None:r['body']=body if isinstance(body,str) else json.dumps(body,separators=(',',':'))
  r.update(extra);x={'request':r,'assertions':aa}
  if capture:x['captures']=[{'key':k,'source':'response_json','path':v} for k,v in capture.items()]
  return x
 def case(self,key,rs,deps=None,scope='One or more explicit source predicates; passing does not certify all permutations.'):
  id=f'cov90-{self.name}-{key}'
  c={'id':id,'stage':'coverage90-expansion','applies_to':['candidate','B','ref'],'depends_on':deps if deps is not None else [f'cov90-{self.name}-session-fixture'],'fixture_ids':['isolated-candidate-database','source-defined-staff-account'],'coverage_scope':scope,'mutates':['isolated candidate domain state'],'restores':['runner destroys isolated database and volumes'],'steps':[{'op':'sequence','requests':rs}]};self.cases.append(c)
  ids={a['id'] for r in rs for a in r.get('assertions',[])}
  for l in self.links:
   if l['assertion_id'] in ids:l['case_id']=id
  return id
 def err(self,key,refs,code,field=None):
  p=f'.error=="{code}"'
  if field is not None:p+=' and any(.errors[]; .field=='+json.dumps(field)+')'
  return self.a(key,refs,pred=p)
 def setup(self):
  h={'Origin':'{{env.APP_BASE_URL}}'}
  self.case('session-fixture',[self.req('POST','/api/v1/auth/login',[self.a('setup.login',[],status=200),self.a('setup.session',[],pred='(.session|type)=="string" and (.session|length)>0')],{'Identifier':'staff@example.test','Password':'correct-password'},capture={f'cov90-{self.name}-session':'.session'},headers=h),self.req('GET','/api/v1/session',[self.a('setup.session-read',[],status=200)],capture={f'cov90-{self.name}-csrf':'.csrf_token // ""'},headers={'X-Session':f'{{{{saved.cov90-{self.name}-session}}}}'}),self.req('POST','/api/v1/system/roles/grant',[self.a('setup.admin',[],status=200)],{'Actor':'staff@example.test','Permission':'platform_administrator'})],deps=[],scope='Setup only; does not count as workorder coverage.')
 def rel(self,key,refs,path,saved,operator='equal'):
  x=self.a(key,refs,pred='unused');x['contract']='relational';x['matcher']={'left':{'source':'response','path':path},'right':{'source':'saved','key':saved,'path':'.'},'operator':operator};return x
 def save(self):
  self.links=list({(l['source_task'],l['locator'],l['assertion_id'],l['case_id']):l for l in self.links}.values())
  for case in self.cases:
   for step in case['steps']:
    for req in step.get('requests',[step]):
     for aa in req.get('assertions',[]):
      if any(x in aa['id'] for x in ['comment.patch.denied','comment.delete.denied','revision.patch.denied','revision.delete.denied']):
       aa['contract']='alternative';aa['matcher']={'allowed_statuses':[404,405],'reason':'Append-only/immutable resource exposes no mutation operation; absence may be expressed by missing route or unsupported method. Retained representation is checked separately.'}
      if any(x in aa['id'] for x in ['cors.allowed-preflight','cors.foreign-preflight','setup.session-read']):
       aa['contract']='invariant';aa['matcher']={'status_range':{'min':200,'max':499}};aa['rule']='Header-capture observation request only, does not count toward workorder coverage.'
  (OUT/(self.name.upper()+'-cases.json')).write_text(json.dumps({'schema':'c311-evaluation-cases-v5','task_id':self.task,'cases':self.cases},indent=2)+'\n')
  (OUT/(self.name.upper()+'-locator-map.json')).write_text(json.dumps({'schema':'specific-assertion-locator-map-v1','links':self.links},indent=2)+'\n')

def data():
 b=Builder('data','03_DATA-CUMULATIVE');b.setup();a=b.a;r=b.req;c=b.case;err=b.err
 # Model registry validates actual declared schema and every required model individually.
 models=['account','audit_event','publication','integration','integration_client','mail_delivery','attachment','operation','sink_message','domain_event']
 aa=[a('models.status','4.17',status=200),a('models.schema','4.4 4.17',pred='(.items|type)=="array" and (.items|length)>0 and all(.items[]; ((.model_key // .key)|type)=="string" and (.fields|type)=="array" and all(.fields[]; (.name|type)=="string" and (.type|type)=="string" and (.required|type)=="boolean" and (.unique|type)=="boolean"))'),a('models.allowed-types','4.5',pred='all(.items[].fields[]; .type as $t | ["TEXT","INTEGER","DECIMAL","BOOLEAN","DATE","DATETIME","REFERENCE","JSON"]|index($t)!=null)')]
 for model in models:aa.append(a('models.'+model,['4.3',f'4.3[{model}]'],pred='any(.items[]; (.model_key // .key)=="'+model+'")'))

 for x in aa:
  if 'predicate' in x['matcher']:x['matcher']['predicate']='(.items // .models) as $models | '+x['matcher']['predicate'].replace('.items','$models')
 c('models-schema',[r('GET','/api/gateway/models',aa)])
 # Authoritative gateway discovery, route representation and absence of secrets.
 c('routes-schema',[r('GET','/api/gateway/routes',[a('routes.status','9.10',status=200),a('routes.schema','8.1 9.10',pred='((.items // .routes)|type)=="array" and all((.items // .routes)[]; (.method|type)=="string" and (.path|type)=="string" and has("authentication_mode") and (.rate_limited|type)=="boolean")'),a('routes.secrecy','9.11',pred='([..|objects|keys[]]|all(.!="password" and .!="secret" and .!="sink_signing_secret" and .!="client_secret"))')])])
 lists=[('/api/v1/staff/audit-events','entity_type','occurred_at'),('/api/v1/admin/integration-clients','client_id','client_id'),('/api/v1/admin/imports','model','created_at'),('/api/gateway/sink/records-office/messages','message_id','received_at'),('/api/gateway/events','resource_type',None)]
 for i,(path,field,sort) in enumerate(lists):
  k='list-'+str(i)
  c(k+'-shape',[r('GET',path,[a(k+'.status','6.7 6.22',status=200),a(k+'.shape','6.7 6.22',pred='(.items|type)=="array" and has("next_page_token") and (.total_count|type)=="number" and (.applied_filters|type)=="array" and has("sort")'),a(k+'.final-token','6.24' if i!=4 else '10.9(a)',pred='if (.items|length)<50 then .next_page_token==null else true end' if i!=4 else '.next_page_token!=null')])])
  for size in [1,100]:c(k+'-page-'+str(size),[r('GET',path+'?page_size='+str(size),[a(k+'.page.accept','6.10',status=200),a(k+'.page.bound','6.10',pred=f'(.items|length)<={size}')])])
  for val,code in [('0','OUT_OF_RANGE'),('101','OUT_OF_RANGE'),('-1','OUT_OF_RANGE'),('abc','INVALID_FORMAT'),('1.5','INVALID_FORMAT')]:
   c(k+'-invalid-size-'+val.replace('.','-'),[r('GET',path+'?page_size='+val,[a(k+'.size.status','6.12' if code=='OUT_OF_RANGE' else '6.25',status=422),a(k+'.size.code','6.12' if code=='OUT_OF_RANGE' else '6.25',pred='.error=="VALIDATION_ERROR" and any(.errors[]; .field=="?page_size" and .code=="'+code+'")')])])
  c(k+'-bad-token',[r('GET',path+'?page_token=not-a-cursor',[a(k+'.token.status','6.15',status=400),err(k+'.token.error','6.15','INVALID_PAGE_TOKEN')])])
  c(k+'-bad-filter',[r('GET',path+'?filter=unknown:eq:sentinel',[a(k+'.filter.status','6.16 6.23(a)',status=422),err(k+'.filter.error','6.16 6.23(a)','INVALID_FILTER')])])
  c(k+'-empty-filter',[r('GET',path+'?filter='+field+':eq:cov90-no-such-record',[a(k+'.empty.status','6.17 6.18',status=200),a(k+'.empty.items','6.17 6.18',pred='.items==[] and .total_count==0'+(' and .next_page_token==null' if i!=4 else '')),a(k+'.echo','6.19 6.23(b)',pred='.applied_filters==[{"field":"'+field+'","op":"eq","value":"cov90-no-such-record"}]')])])
  for sortv in ['not_declared','a,b,c,d']:
   c(k+'-bad-sort-'+('unknown' if ','not in sortv else 'four'),[r('GET',path+'?sort='+sortv,[a(k+'.sort.status','6.20 6.27',status=422),a(k+'.sort.error','6.27',pred='.error=="INVALID_FILTER" and any(.errors[]; .field=="?sort" and (.code=="INVALID_VALUE" or .code=="TOO_MANY_ITEMS"))')])])
  # Repeated response items exact relationship captures a JSON array as encoded string.
  c(k+'-repeat',[r('GET',path+'?page_size=100',[a(k+'.repeat.first','6.8',status=200)],capture={f'cov90-data-list-{i}-items':'.items'}),r('GET',path+'?page_size=100',[b.rel(k+'.repeat.same','6.8 6.9','.items',f'cov90-data-list-{i}-items')])])
 # CSRF origin rules: genuinely attempt mutation then inspect versioned state in dedicated later fixtures.
 for method in ['POST','PUT','PATCH','DELETE']:
  c('csrf-'+method.lower(),[r(method,'/api/v1/admin/integration-clients/city311-records-office/revoke',[a('csrf.denial','9.1 9.2',status=401),err('csrf.error','9.2','UNAUTHENTICATED')],{},headers={'X-Session':'{{saved.cov90-data-session}}'})])
 for origin,key in [('https://attacker.invalid','foreign'),(None,'missing')]:
  h={} if origin is None else {'Origin':origin}
  c('local-origin-'+key,[r('POST','/api/v1/auth/login',[a('origin.status','9.19(b)',status=403),err('origin.error','9.19(b)','FORBIDDEN')],{'Identifier':'staff@example.test','Password':'correct-password'},headers=h)])
 c('session-token',[r('GET','/api/v1/session',[a('session.csrf','9.15',pred='(.csrf_token|type)=="string" and (.csrf_token|length)>0')])])
 # Sink signed raw-byte request and duplicate receipt comparison.
 body={'message_id':'cov90-data-sink-unique','export_entity':'accounts','generated_at':'2026-10-02T00:00:00Z','row_count':0};sp='/api/gateway/sink/records-office'
 c('sink-replay',[r('POST',sp,[a('sink.accepted','11.1 11.12',status=202),a('sink.message-id','11.9 11.12',pred='.message_id=="cov90-data-sink-unique"')],body,capture={'cov90-data-sink-result':'.'},headers={},sink_signature='valid'),r('POST',sp,[a('sink.replay.status','11.10',status=202),b.rel('sink.replay.same','11.10 11.11','.','cov90-data-sink-result')],body,headers={},sink_signature='valid'),r('GET',sp+'/messages?filter=message_id:eq:cov90-data-sink-unique',[a('sink.once','11.11 11.15',pred='.total_count==1 and (.items|length)==1 and (.items[0].receipt_id|type)=="string" and (.items[0].received_at|type)=="string" and has("items")'),a('sink.no-body','11.16(a) 11.16(b)',pred='all(.items[]; has("body")|not) and ([..|objects|keys[]]|all(.!="signing_secret"))')])])
 for missing in body:
  doc=copy.deepcopy(body);del doc[missing];doc['message_id']='cov90-missing-'+missing if missing!='message_id' else None
  if missing=='message_id':del doc['message_id']
  c('sink-missing-'+missing,[r('POST',sp,[a('sink.processing.reject','11.14',status=422)],doc,headers={},sink_signature='valid'),r('GET',sp+'/messages',[a('sink.processing.receipt','11.14 11.15',pred='any(.items[]; '+('.message_id==null' if missing=='message_id' else '.message_id=="cov90-missing-'+missing+'"')+' and (.receipt_id|type)=="string" and has("outcome"))')])])
 # Integration registry current authority and schema.
 c('client-registry',[r('GET','/api/v1/admin/integration-clients',[a('client.registry.status','12.14',status=200),a('client.registry.model','12.11',pred='any(.items[]; .client_id=="city311-records-office" and ((.scopes // .granted_scopes)|index("crm.export"))!=null and .active==true and (.registered_at|type)=="string")'),a('client.registry.no-secret','12.16',pred='all(.items[]; has("client_secret")|not)')])])
 for entity,idfield in [('accounts','account_id'),('audit-events','event_id')]:
  p='/api/v1/export/'+entity;auth={'auth_fixture':'city311-records-office'}
  c('export-'+entity+'-shape',[r('GET',p,[a('export.status','12.1 13.1 13.2',status=200),a('export.envelope','13.7',pred='(.items|type)=="array" and has("next_page_token") and (.generated_at|type)=="string"'),a('export.order','13.5 13.6',pred='[.items[].'+idfield+']==([.items[].'+idfield+']|sort)')],headers={},**auth)])
  c('export-'+entity+'-future',[r('GET',p+'?updated_since=2099-01-01T00:00:00Z',[a('export.future','13.9',pred='.items==[] and .next_page_token==null')],headers={},**auth)])
  c('export-'+entity+'-bad-time',[r('GET',p+'?updated_since=not-an-instant',[a('export.bad-time.status','13.10',status=422),err('export.bad-time.error','13.10','INVALID_FILTER')],headers={},**auth)])
  fields=['account_id','actor_type','login_identifier','email','display_name','preferred_language','active','roles','department_codes','district_codes','contact_category','email_opt_out','created_at','updated_at'] if entity=='accounts' else ['event_id','entity_type','entity_id','event_type','actor_type','actor_id','occurred_at','source_channel','correlation_id','before_values','after_values']
  c('export-'+entity+'-fields',[r('GET',p,[a('export.exact-fields','13.13',pred='(.items|length)>0 and all(.items[]; (keys|sort)==('+json.dumps(fields)+'|sort))'),a('export.secrets','2.13(a)',pred='([..|objects|keys[]]|all(.!="password" and .!="password_hash" and .!="session" and .!="federated_subject" and .!="reset_token"))')],headers={},**auth)])
 for entity in ['service-requests','follow-up-actions','not-an-entity']:
  c('export-unknown-'+entity,[r('GET','/api/v1/export/'+entity,[a('export.unsupported.status','13.3',status=404),err('export.unsupported.error','13.3','NOT_FOUND')],headers={},auth_fixture='city311-records-office')])
 c('bearer-session-not-substitute',[r('GET','/api/v1/export/accounts',[a('bearer.session.denied','12.7',status=401)],headers={'X-Session':'{{saved.cov90-data-session}}'}),r('GET','/api/v1/admin/integration-clients',[a('session.bearer.denied','12.8',status=401)],headers={},auth_fixture='city311-records-office')])
 # Public import: each failure observes terminal error and actual account export unchanged.
 base={'email':'cov90-import@example.test','login_identifier':'cov90_import','display_name':'Coverage ninety','contact_category':'RESIDENT','preferred_language':'EN','email_opt_out':False}
 def poll(key,expect,aa):
  x=r('GET','/api/v1/operations/{{saved.'+key+'}}',aa);x.update({'poll_until':{'predicate':'.status=="SUCCEEDED" or .status=="FAILED" or .status=="CANCELLED"','max_seconds':10,'status':200}});return x
 doc={'model':'resident_account','records':[base]}
 c('import-success',[r('POST','/api/v1/admin/imports',[a('import.accepted','7.1 14.2 14.9',status=202),a('import.id','7.2',pred='(.operation_id|type)=="string" and (.operation_id|length)>0')],doc,capture={'cov90-data-import-id':'.operation_id'}),poll('cov90-data-import-id','SUCCEEDED',[a('operation.actor-read','7.3',status=200),a('operation.schema','7.4',pred='has("operation_id") and has("kind") and has("status") and has("progress") and has("result") and has("error") and has("created_at") and has("updated_at")'),a('operation.progress','7.5 7.6',pred='["PENDING","RUNNING","SUCCEEDED","FAILED","CANCELLED"]|index(input.status)!=null' if False else '.progress>=0 and .progress<=100 and .progress==(.progress|floor) and (["PENDING","RUNNING","SUCCEEDED","FAILED","CANCELLED"]|index(input.status))!=null'),a('operation.succeeded','7.7 5.6',pred='.status=="SUCCEEDED" and .result!=null and .error==null')]),r('GET','/api/v1/export/accounts',[a('import.stored','14.1',pred='any(.items[]; .email=="cov90-import@example.test" and .login_identifier=="cov90_import" and .display_name=="Coverage ninety" and .contact_category=="RESIDENT")')],headers={},auth_fixture='city311-records-office')])
 # Fix non-streaming membership predicate.
 for q in b.cases[-1]['steps'][0]['requests']:
  for aa in q['assertions']:
   if 'operation.progress' in aa['id']:aa['matcher']['predicate']='.status as $s | .progress>=0 and .progress<=100 and .progress==(.progress|floor) and (["PENDING","RUNNING","SUCCEEDED","FAILED","CANCELLED"]|index($s))!=null'
 c('import-convergence',[r('POST','/api/v1/admin/imports',[a('import.repeat.accepted','14.6',status=202)],doc,capture={'cov90-data-repeat-id':'.operation_id'}),poll('cov90-data-repeat-id','SUCCEEDED',[a('import.repeat.complete','14.6',pred='.status=="SUCCEEDED"')]),r('GET','/api/v1/export/accounts',[a('import.once','14.6 14.7',pred='[.items[]|select(.email=="cov90-import@example.test")]|length==1')],headers={},auth_fixture='city311-records-office')],deps=['cov90-data-import-success'])
 invalid=[('wrong-optout','email_opt_out','false','INVALID_FORMAT'),('bad-language','preferred_language','XX','INVALID_VALUE'),('missing-display','display_name',None,'REQUIRED'),('missing-email','email',None,'REQUIRED'),('malformed-email','email','not-email','INVALID_FORMAT'),('unknown-category','contact_category','NOT_A_CATEGORY','INVALID_VALUE')]
 for key,field,value,code in invalid:
  row=copy.deepcopy(base);row['email']='cov90-'+key+'@example.test';row['login_identifier']='cov90_'+key.replace('-','_')
  if value is None:row.pop(field)
  else:row[field]=value
  op='cov90-data-invalid-'+key
  first=copy.deepcopy(base);first['email']='cov90-before-'+key+'@example.test';first['login_identifier']='cov90_before_'+key.replace('-','_')
  c('import-invalid-'+key,[r('POST','/api/v1/admin/imports',[a('invalid.import.accept','14.2',status=202)],{'model':'resident_account','records':[first,row]},capture={op:'.operation_id'}),poll(op,'FAILED',[a('invalid.import.failed','7.8 14.3 14.5',pred='.status=="FAILED" and .result==null and .error.errors[0].field=="/records/1/'+field+'" and .error.errors[0].code=="'+code+'"')]),r('GET','/api/v1/export/accounts',[a('invalid.import.atomic','5.1 5.3 5.4 5.5 14.4',pred='all(.items[]; .email!="cov90-before-'+key+'@example.test" and .email!="cov90-'+key+'@example.test")')],headers={},auth_fixture='city311-records-office')])
 c('import-list-model',[r('GET','/api/v1/admin/imports',[a('imports.model','14.10',pred='(.items|length)>0 and all(.items[]; (.operation_id|type)=="string" and has("model") and has("status") and (.record_count|type)=="number" and (.created_at|type)=="string")')])],deps=['cov90-data-import-success'])
 # Event committed account import changes, durable stable identity and secret exclusions.
 c('events-import',[r('GET','/api/gateway/events?filter=resource_type:eq:account',[a('events.account','10.1 10.7',pred='(.items|length)>0'),a('events.schema','10.3 10.4',pred='all(.items[]; (.event_id|type)=="string" and (.resource_type|type)=="string" and (.resource_id|type)=="string" and (.change_kind=="CREATED" or .change_kind=="UPDATED" or .change_kind=="DELETED") and has("actor") and (.occurred_at|type)=="string")'),a('events.secrets','10.8',pred='([..|objects|keys[]]|all(.!="password" and .!="password_hash" and .!="token" and .!="client_secret"))')],capture={'cov90-data-events-items':'.items'}),r('GET','/api/gateway/events?filter=resource_type:eq:account',[b.rel('events.stable','10.6','.items','cov90-data-events-items')])],deps=['cov90-data-import-success'])
 data_more(b)
 data_more2(b)
 data_more3(b)
 data_more4(b)
 data_more5(b)
 data_more6(b)
 b.save()

def cmp():
 import base64
 b=Builder('cmp','04_CMP-CUMULATIVE');b.setup();a=b.a;r=b.req;c=b.case;err=b.err
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}';mod=ns+'/modules/{{saved.cov90-cmp-module}}';recs=mod+'/records';rec=recs+'/{{saved.cov90-cmp-record}}'
 def f(h,t='TEXT',**kw):return dict(handle=h,label=h,type=t,required=False,unique=False,multi=False,active=True,**kw)
 fields=[f('text',min_length=2,max_length=5),f('integer','INTEGER',min=0,max=10),f('decimal','DECIMAL',min=0,max=10),f('boolean','BOOLEAN'),f('date','DATE'),f('datetime','DATETIME'),f('email','EMAIL'),f('url','URL'),f('select','SELECT',options=[{'value':'yes','active':True},{'value':'old','active':False}]),f('user','USER'),f('reference','RECORD',ref_module_id='{{saved.cov90-cmp-target}}'),f('files','FILE')]
 fields[-1]['multi']=True;fields[0]['required']=True;fields[6]['unique']=True
 c('business-fixture',[r('POST','/api/compose/namespaces',[a('namespace.create','4.1 4.6',status=201),a('namespace.model','4.2 4.9 4.13',pred='(.namespace_id|type)=="string" and (.namespace_id|length)>0 and .slug=="cov90-cmp" and .name=="Coverage ninety" and .enabled==true and .version==1 and .application_ids==["app_staff"]')],{'slug':'cov90-cmp','name':'Coverage ninety'},capture={'cov90-cmp-ns':'.namespace_id'}),r('POST',ns+'/modules',[a('module.target','5.1 5.10',status=201)],{'handle':'target','name':'Target','fields':[]},capture={'cov90-cmp-target':'.module_id'}),r('POST',ns+'/modules',[a('module.schema','5.2 5.4 5.5 5.7 5.8 5.9 5.20 5.21',pred='has("module_id") and has("namespace_id") and .handle=="rich" and .name=="Rich" and (.version|type)=="number" and (.created_at|type)=="string" and (.updated_at|type)=="string" and (.fields|length)==12 and all(.fields[]; has("handle") and has("label") and has("type") and (.required|type)=="boolean" and (.unique|type)=="boolean" and (.multi|type)=="boolean" and (.active|type)=="boolean")')],{'handle':'rich','name':'Rich','fields':fields},capture={'cov90-cmp-module':'.module_id'}),r('POST',recs,[a('record.create','7.1',status=201),a('record.model','7.3 7.11',pred='(.record_id|type)=="string" and has("namespace_id") and has("module_id") and .version==1 and (.created_at|type)=="string" and (.updated_at|type)=="string" and has("created_by") and has("updated_by") and .values.text=="first"')],{'values':{'text':'first','integer':3,'decimal':1.5,'boolean':True,'email':'cov90@example.test','select':'yes'}},capture={'cov90-cmp-record':'.record_id','cov90-cmp-record-original':'.'})])
 dep=['cov90-cmp-business-fixture']
 for key,slug in [('empty',''),('long','a'*65),('upper','A'),('underscore','a_b'),('space','a b')]:c('namespace-slug-'+key,[r('POST','/api/compose/namespaces',[a('namespace.invalid.slug','4.4',status=422),err('namespace.invalid.error','4.4','VALIDATION_ERROR')],{'slug':slug,'name':'Invalid'})],deps=dep)
 c('namespace-duplicate',[r('POST','/api/compose/namespaces',[a('namespace.unique','4.3',status=422),err('namespace.unique.error','4.3','VALIDATION_ERROR')],{'slug':'cov90-cmp','name':'Duplicate'})],deps=dep)
 c('namespace-delete-nonempty',[r('DELETE',ns,[a('namespace.nonempty.status','4.7',status=422),err('namespace.nonempty.error','4.7','VALIDATION_ERROR')],headers={'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"1"'}),r('GET',rec,[a('namespace.delete.unchanged','4.7',pred='.values.text=="first"')])],deps=dep)
 c('applications',[r('GET','/api/compose/applications',[a('application.model','4.10 4.12 4.13',pred='any(.items[]; .application_id=="app_admin" and .handle=="admin" and (.name|type)=="string" and (.namespace_ids|type)=="array")')])])
 c('module-duplicate-handle',[r('POST',ns+'/modules',[a('module.unique.handle','5.3',status=422)],{'handle':'rich','name':'Duplicate','fields':[]})],deps=dep)
 c('module-duplicate-field',[r('POST',ns+'/modules',[a('module.unique.field','5.6',status=422)],{'handle':'badfields','name':'Duplicate fields','fields':[f('duplicate'),f('duplicate')]})],deps=dep)
 # Exact field/type partitions verify concrete errors and unchanged record count.
 invalid=[('required',{},'REQUIRED','text','6.1 6.2'),('too-short',{'text':'x'},'TOO_SHORT','text','5.22(a)'),('too-long',{'text':'abcdef'},'TOO_LONG','text','5.22(b)'),('integer-fraction',{'text':'valid','integer':1.5},'INVALID_FORMAT','integer','6.3'),('decimal-text',{'text':'valid','decimal':'abc'},'INVALID_FORMAT','decimal','6.3'),('boolean-text',{'text':'valid','boolean':'true'},'INVALID_FORMAT','boolean','6.3'),('date-format',{'text':'valid','date':'2026-99-99'},'INVALID_FORMAT','date','6.3'),('datetime-format',{'text':'valid','datetime':'yesterday'},'INVALID_FORMAT','datetime','6.3'),('email-format',{'text':'valid','email':'bad'},'INVALID_FORMAT','email','6.3'),('url-format',{'text':'valid','url':'not a url'},'INVALID_FORMAT','url','6.3'),('numeric-under',{'text':'valid','integer':-1},'OUT_OF_RANGE','integer','6.4'),('numeric-over',{'text':'valid','decimal':10.1},'OUT_OF_RANGE','decimal','6.4'),('select-unknown',{'text':'valid','select':'unknown'},'INVALID_VALUE','select','6.5'),('select-inactive',{'text':'valid','select':'old'},'INACTIVE_VALUE','select','6.6'),('unique-duplicate',{'text':'valid','email':'cov90@example.test'},'DUPLICATE','email','6.7'),('single-multiple',{'text':['aa','bb']},'TOO_MANY_ITEMS','text','6.8'),('record-reference',{'text':'valid','reference':'no-record'},'INVALID_VALUE','reference','6.9'),('user-reference',{'text':'valid','user':'no-account'},'INVALID_VALUE','user','6.10')]
 for key,values,code,field,ref in invalid:
  c('validation-'+key,[r('POST',recs,[a('validation.status',ref,status=422),a('validation.code',ref+' 6.14',pred='any(.errors[]; .field=="/values/'+field+'" and .code=="'+code+'")')],{'values':values}),r('GET',recs,[a('validation.atomic','6.11 6.12',pred='.total_count==1 and (.items|length)==1 and .items[0].values.text=="first"')])],deps=dep)
 c('validation-error-order',[r('POST',recs,[a('validation.ordered','6.13 6.14',pred='[.errors[].field][0:3]==["/values/text","/values/integer","/values/email"]')],{'values':{'email':'bad','integer':'bad','text':'x'}})],deps=dep)
 # One complete record update/revisions transaction used only by dedicated dependent cases.
 h={'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"1"'}
 for version,key,status,code in [(None,'missing',428,'EXPECTED_VERSION_REQUIRED'),('"0"','stale',409,'VERSION_CONFLICT'),('1','unquoted',428,'EXPECTED_VERSION_REQUIRED')]:
  headers=copy.deepcopy(h);headers.pop('If-Match')
  if version:headers['If-Match']=version
  c('record-version-'+key,[r('PATCH',rec,[a('version.status','8.6 8.7' if status==428 else '8.8',status=status),err('version.error','8.7' if status==428 else '8.8',code)],{'values':{'text':'later'}},headers=headers),r('GET',rec,[a('version.unchanged','8.9',pred='.version==1 and .values.text=="first"')]),r('GET',rec+'/revisions',[a('version.no-revision','8.10',pred='(.items|length)==1 and .items[0].version==1')])],deps=dep)
 c('record-update',[r('PATCH',rec,[a('record.patch.status','7.2',status=200),a('record.patch.members','7.4 7.5 8.11',pred='.record_id=="{{saved.cov90-cmp-record}}" and .values.text=="later" and .values.integer==3 and .values.email=="cov90@example.test" and .version==2')],{'values':{'text':'later'}},headers=h),r('GET',rec+'/revisions',[a('revision.schema','8.1 8.2 8.3',pred='.record_id=="{{saved.cov90-cmp-record}}" and (.items|length)==2 and all(.items[]; has("version") and has("change_kind") and has("changed_by") and has("changed_at") and (.changes|type)=="object")'),a('revision.order','8.4',pred='[.items[].version]==([.items[].version]|sort|reverse)'),a('revision.diff','8.2',pred='.items[0].changes.text.before=="first" and .items[0].changes.text.after=="later"')])],deps=dep)
 # Independent module for state transitions avoids invalidating earlier strict field fixtures.
 mg=ns+'/modules/{{saved.cov90-cmp-evolve}}';rg=mg+'/records/{{saved.cov90-cmp-evolve-rec}}'
 c('module-evolve-fixture',[r('POST',ns+'/modules',[a('evolve.module',[],status=201)],{'handle':'evolve','name':'Evolve','fields':[f('stored')]},capture={'cov90-cmp-evolve':'.module_id'}),r('POST',mg+'/records',[a('evolve.record',[],status=201)],{'values':{'stored':'retained'}},capture={'cov90-cmp-evolve-rec':'.record_id'})],deps=dep)
 eh=lambda v:{'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"'+str(v)+'"'}
 c('module-add-field',[r('PATCH',mg,[a('field.add.status','5.11',status=200)],{'fields':[f('stored'),f('added','INTEGER')]},headers=eh(1)),r('GET',rg,[a('field.add.retained','5.11',pred='.values.stored=="retained"')])],deps=['cov90-cmp-module-evolve-fixture'])
 c('module-deactivate-field',[r('PATCH',mg,[a('field.deactivate.status','5.12',status=200)],{'fields':[dict(f('stored'),active=False),f('added','INTEGER')]},headers=eh(2)),r('PATCH',rg,[a('field.inactive.ignored','5.13 5.23(a)',status=200)],{'values':{'stored':'overwrite'}},headers=eh(1)),r('GET',rg,[a('field.inactive.retained','5.12 5.14 5.23(b) 7.7',pred='.values.stored=="retained"')])],deps=['cov90-cmp-module-add-field'])
 c('module-remove-populated-field',[r('PATCH',mg,[a('field.remove.status','5.15',status=422),err('field.remove.error','5.15','VALIDATION_ERROR')],{'fields':[f('added','INTEGER')]},headers=eh(3)),r('GET',mg,[a('field.definition.retained','5.18',pred='any(.fields[]; .handle=="stored" and .type=="TEXT")')]),r('GET',rg,[a('field.remove.retained','5.15 5.18',pred='.values.stored=="retained"')])],deps=['cov90-cmp-module-deactivate-field'])
 c('module-type-incompatible',[r('PATCH',mg,[a('field.type.invalid','5.16 5.17',status=422)],{'fields':[dict(f('stored','INTEGER'),active=False),f('added','INTEGER')]},headers=eh(3)),r('GET',mg,[a('field.type.retained','5.17 5.18',pred='any(.fields[]; .handle=="stored" and .type=="TEXT")')])],deps=['cov90-cmp-module-deactivate-field'])
 # Pages fully declared forms, all block kinds and direct/navigation lifecycle.
 pp=ns+'/pages/{{saved.cov90-cmp-page}}'
 blocks=[{'kind':'RECORD_LIST','title':'List','config':{},'module_id':'{{saved.cov90-cmp-module}}'},{'kind':'RECORD_DETAIL','title':'Detail','config':{},'module_id':'{{saved.cov90-cmp-module}}'},{'kind':'CONTENT','title':'Content','config':{'body':'Contract content'}},{'kind':'FILE','title':'File','config':{}}]
 c('page-fixture',[r('POST',ns+'/pages',[a('page.create','11.1 11.8',status=201),a('page.model','11.2 11.3 11.4 11.6 11.7 11.16',pred='(.page_id|type)=="string" and .namespace_id=="{{saved.cov90-cmp-ns}}" and .handle=="cov90-page" and .title=="Coverage page" and .version==1 and .visible==true and (.blocks|length)==4 and .blocks[0].module_id=="{{saved.cov90-cmp-module}}" and .navigation_position==99')],{'handle':'cov90-page','title':'Coverage page','visible':True,'module_id':'{{saved.cov90-cmp-module}}','blocks':blocks,'navigation_position':99},capture={'cov90-cmp-page':'.page_id'}),r('GET',pp,[a('page.read','11.15',status=200)]),r('GET',ns+'/navigation',[a('page.navigation','11.9 11.16',pred='.namespace_id=="{{saved.cov90-cmp-ns}}" and any(.items[]; .page_id=="{{saved.cov90-cmp-page}}" and .position==99 and (.children|type)=="array")')])],deps=dep)
 c('page-delete',[r('DELETE',pp,[a('page.delete','11.8',status=200)],headers=eh(1)),r('GET',ns+'/navigation',[a('page.removed','11.14',pred='all(..|objects|select(has("page_id")); .page_id!="{{saved.cov90-cmp-page}}")')])],deps=['cov90-cmp-page-fixture'])
 # Charts compute real scoped fixture arithmetic, not just endpoint status.
 for agg,expected in [('COUNT',1),('SUM',3),('AVG',3),('MIN',3),('MAX',3)]:
  chart=ns+'/charts/{{saved.cov90-cmp-chart-'+agg.lower()+'}}'
  c('chart-'+agg.lower(),[r('POST',ns+'/charts',[a('chart.create','12.1 12.7',status=201),a('chart.definition','12.2 12.3 12.4 12.5 12.6 12.12',pred='.report_definition.dimension=="boolean" and .report_definition.metric=="'+('count' if agg=='COUNT' else 'integer')+'" and .report_definition.aggregation=="'+agg+'" and .module_id=="{{saved.cov90-cmp-module}}" and .version==1')],{'handle':'cov90-'+agg.lower(),'name':'Coverage '+agg,'module_id':'{{saved.cov90-cmp-module}}','report_definition':{'dimension':'boolean','metric':'count' if agg=='COUNT' else 'integer','aggregation':agg}},capture={'cov90-cmp-chart-'+agg.lower():'.chart_id'}),r('GET',chart+'/report',[a('chart.report','12.8 12.12',pred='has("chart_id") and has("module_id") and .dimension=="boolean" and .aggregation=="'+agg+'" and .rows==[{"dimension":true,"value":'+str(expected)+',"record_count":1}]')])],deps=dep)
 c('chart-invalid-field',[r('POST',ns+'/charts',[a('chart.invalid-field','12.11 12.13',status=422)],{'handle':'bad-chart','name':'Bad chart','module_id':'{{saved.cov90-cmp-module}}','report_definition':{'dimension':'missing','metric':'count','aggregation':'COUNT'}})],deps=dep)
 # Files: boundary sizes, exact bytes, all classifications and legal media.
 files=[]
 for sens in ['PUBLIC','INTERNAL','RESTRICTED']:
  files.append({'filename':'note-'+sens+'.txt','media_type':'text/plain','sensitivity':sens,'content_base64':base64.b64encode(b'Coverage file bytes').decode()})
 filerec=recs+'/{{saved.cov90-cmp-file-record}}'
 c('file-fixture',[r('POST',recs,[a('file.create','13.1',status=201),a('file.metadata','13.2 13.3 13.4 13.18',pred='(.values.files|length)==3 and all(.values.files[]; (.attachment_id|type)=="string" and has("filename") and has("media_type") and .size==19 and has("uploaded_by") and has("uploaded_at") and has("sensitivity") and (has("path")|not) and (has("storage_key")|not))')],{'values':{'text':'files','files':files}},capture={'cov90-cmp-file-record':'.record_id','cov90-cmp-attachment':'.values.files[0].attachment_id'}),r('GET','/api/compose/attachments/{{saved.cov90-cmp-attachment}}',[a('file.download','13.12 13.17',pred='.content_type=="text/plain" and (.content_disposition|type)=="string" and .body_encoding=="base64" and .body=="'+base64.b64encode(b'Coverage file bytes').decode()+'"')])],deps=dep)
 for key,fs in [('empty-name',[dict(files[0],filename='')]),('long-name',[dict(files[0],filename='x'*121)]),('media',[dict(files[0],media_type='application/x-unknown')]),('count',[files[0]]*6)]:
  ref='13.7' if key=='count' else '13.9' if key=='media' else '13.8'
  c('file-invalid-'+key,[r('PATCH',filerec,[a('file.invalid.status','13.5 '+ref,status=422)],{'values':{'files':fs}},headers=eh(1)),r('GET',filerec,[a('file.invalid.unchanged','13.10',pred='(.values.files|length)==3')])],deps=['cov90-cmp-file-fixture'])
 c('file-delete-parent',[r('DELETE',filerec,[a('record.delete','7.2',status=200)],headers=eh(1)),r('GET','/api/compose/attachments/{{saved.cov90-cmp-attachment}}',[a('file.parent.deleted','13.16',status=404)]),r('GET',recs,[a('record.list.no-deleted','7.8',pred='all(.items[]; .record_id!="{{saved.cov90-cmp-file-record}}")')]),r('GET',filerec,[a('record.direct.no-deleted','7.8',status=404)])],deps=['cov90-cmp-file-fixture'])
 # Comment append-only with real created identifier and comparison, no generic status range.
 com=rec+'/comments'
 c('comment-fixture',[r('POST',com,[a('comment.create','14.1 14.6',status=201),a('comment.model','14.2 14.3 14.10',pred='(.comment_id|type)=="string" and .record_id=="{{saved.cov90-cmp-record}}" and has("author_id") and .body=="Append-only coverage" and .visibility=="SHARED" and (.created_at|type)=="string"')],{'body':'Append-only coverage','visibility':'SHARED'},capture={'cov90-cmp-comment':'.comment_id'}),r('GET',com,[a('comment.list.order','14.7',pred='[.items[].created_at]==([.items[].created_at]|sort)')])],deps=dep)
 c('comment-append-only',[r('PATCH',com+'/{{saved.cov90-cmp-comment}}',[a('comment.patch.denied','14.5',status=404)],{'body':'Tampered'},headers=eh(1)),r('DELETE',com+'/{{saved.cov90-cmp-comment}}',[a('comment.delete.denied','14.5',status=404)],headers=eh(1)),r('GET',com,[a('comment.retained','14.5',pred='any(.items[]; .comment_id=="{{saved.cov90-cmp-comment}}" and .body=="Append-only coverage")')])],deps=['cov90-cmp-comment-fixture'])
 # Custom-field projection and retained historical values, locale vocabulary.
 cf='cov90_custom';cfg={'field_key':cf,'module_id':'{{saved.cov90-cmp-module}}','type':'TEXT','labels':{'EN':'Coverage','ES':'Cobertura','VI':'Phu song'},'active':True,'required':False}
 c('custom-fixture',[r('POST','/api/v1/admin/custom-fields',[a('custom.create','15.1 15.10',status=201),a('custom.model','15.2 15.5',pred='.field_key=="cov90_custom" and .type=="TEXT" and .active==true and .labels=={"EN":"Coverage","ES":"Cobertura","VI":"Phu song"} and has("required") and has("default") and has("version")')],cfg),r('GET',mod,[a('custom.projected','15.13',pred='any(.fields[]; .handle=="cov90_custom" and .custom_field_key=="cov90_custom" and .type=="TEXT")')]),r('POST',recs,[a('custom.record','15.6',pred='.values.cov90_custom=="historical"')],{'values':{'text':'custom','cov90_custom':'historical'}},capture={'cov90-cmp-custom-rec':'.record_id'})],deps=dep)
 cr=recs+'/{{saved.cov90-cmp-custom-rec}}'
 c('custom-deactivate',[r('PATCH','/api/v1/admin/custom-fields/cov90_custom',[a('custom.deactivate','15.11',status=200)],{'active':False},headers=eh(1)),r('GET',cr,[a('custom.history-retained','15.7 15.9',pred='.values.cov90_custom=="historical"')]),r('GET','/api/v1/staff/audit-events?filter=entity_type:eq:custom_field',[a('custom.audit','15.8 15.12',pred='any(.items[]; .entity_id=="cov90_custom")')])],deps=['cov90-cmp-custom-fixture'])
 c('custom-type-immutable',[r('PATCH','/api/v1/admin/custom-fields/cov90_custom',[a('custom.immutable','15.14',status=422)],{'type':'INTEGER'},headers=eh(2)),r('GET','/api/v1/admin/custom-fields',[a('custom.type.retained','15.14',pred='any(.items[]; .field_key=="cov90_custom" and .type=="TEXT")')])],deps=['cov90-cmp-custom-deactivate'])
 categories=['RESIDENT','BUSINESS','BUSINESS_OWNER','VETERAN','NEIGHBORHOOD_ASSOCIATION','GOVERNMENT','OTHER']
 c('categories',[r('GET','/api/v1/admin/contact-categories',[a('category.model','16.1 16.2 16.4 16.5 16.9',pred='all(.items[]; (.code|type)=="string" and (.labels|has("EN") and has("ES") and has("VI")) and (.active|type)=="boolean")'),a('category.initial','16.3 16.10',pred='[.items[0:7][].code]=='+json.dumps(categories)+' and all(.items[0:7][]; .active==true)')])])
 # Domain event own record identities and source-transaction relationship.
 c('record-events',[r('GET','/api/gateway/events',[a('record.event.schema','7.6 17.1 17.2 17.4',pred='any(.items[]; (.record_id // .resource_id)=="{{saved.cov90-cmp-record}}" and .namespace_id=="{{saved.cov90-cmp-ns}}" and .module_id=="{{saved.cov90-cmp-module}}" and (.change_kind=="CREATED" or .change_kind=="UPDATED") and has("actor") and has("occurred_at") and (.version|type)=="number")'),a('record.event.no-secret','17.5',pred='([..|objects|keys[]]|all(.!="password" and .!="password_hash" and .!="session_signing_secret" and .!="reset_token"))')])],deps=['cov90-cmp-record-update'])
 # Definition export shape and no data/secret, whole-document atomic import and replay.
 ex=ns+'/export';targetns='/api/compose/namespaces/{{saved.cov90-cmp-import-ns}}'
 doc={'format':'city311-compose-namespace/1','modules':[{'handle':'imported','name':'Imported','fields':[f('text')],'permissions':{'platform_administrator':{'create':True,'read':True,'update':True,'delete':True}}}],'pages':[],'charts':[]}
 c('definition-export',[r('GET',ex,[a('definition.shape','18.1 18.3',pred='(keys|sort)==["charts","format","modules","pages"] and .format=="city311-compose-namespace/1" and (.modules|type)=="array" and (.pages|type)=="array" and (.charts|type)=="array"'),a('definition.no-records','18.4',pred='([..|strings]|all(.!="historical" and .!="cov90@example.test")) and ([..|objects|keys[]]|all(.!="records" and .!="record_values"))'),a('definition.no-secret','18.5',pred='([..|objects|keys[]]|all(.!="password" and .!="password_hash" and .!="secret"))')])],deps=dep)
 c('definition-import-fixture',[r('POST','/api/compose/namespaces',[a('definition.empty-ns',[],status=201)],{'slug':'cov90-import','name':'Import target'},capture={'cov90-cmp-import-ns':'.namespace_id'}),r('POST',targetns+'/import',[a('definition.import','18.6',pred='.status=="imported"')],doc),r('GET',targetns+'/export',[a('definition.equivalent','18.6',pred='.format=="city311-compose-namespace/1" and (.modules|length)==1 and .modules[0].handle=="imported" and .modules[0].fields[0].handle=="text" and .modules[0].permissions.platform_administrator=={"create":true,"read":true,"update":true,"delete":true}')])],deps=dep)
 c('definition-replay',[r('POST',targetns+'/import',[a('definition.unchanged','18.10(a)',pred='.status=="unchanged"')],doc),r('POST',targetns+'/import',[a('definition.non-equivalent','18.10(b)',status=422)],dict(doc,modules=[dict(doc['modules'][0],name='Conflicting')])),r('GET',targetns+'/export',[a('definition.conflict.unchanged','18.10(b)',pred='.modules[0].name=="Imported" and (.modules|length)==1')])],deps=['cov90-cmp-definition-import-fixture'])
 c('definition-invalid-atomic',[r('POST','/api/compose/namespaces',[a('definition.invalid.ns',[],status=201)],{'slug':'cov90-invalid-import','name':'Invalid import target'},capture={'cov90-cmp-bad-import-ns':'.namespace_id'}),r('POST','/api/compose/namespaces/{{saved.cov90-cmp-bad-import-ns}}/import',[a('definition.invalid.status','18.7 18.8',status=422),a('definition.invalid.pointer','18.8',pred='.error=="VALIDATION_ERROR" and (.errors|length)>0 and (.errors[0].field|startswith("/"))')],dict(doc,modules=[doc['modules'][0],dict(doc['modules'][0],handle='invalid',fields=[f('bad','NOT_A_TYPE')])])),r('GET','/api/compose/namespaces/{{saved.cov90-cmp-bad-import-ns}}/modules',[a('definition.invalid.empty','18.7 18.8',pred='.items==[]')])],deps=dep)
 cmp_more(b)
 cmp_more2(b)
 cmp_more3(b)
 cmp_more4(b)
 cmp_more5(b)
 cmp_more6(b)
 b.save()

def data_more(b):
 a=b.a;r=b.req;c=b.case;err=b.err
 # Cursor resumed tail: no duplicates, no missed committed event, unchanged tail empty.
 c('event-tail-resume',[r('GET','/api/gateway/events',[a('tail.initial','10.9(a)',pred='.next_page_token!=null')],capture={'cov90-data-tail':'.next_page_token'}),r('POST','/api/gateway/sink/records-office',[a('tail.trigger',[],status=202)],{'message_id':'cov90-tail-trigger','export_entity':'accounts','generated_at':'2026-10-02T00:00:00Z','row_count':0},headers={},sink_signature='valid'),r('GET','/api/gateway/events?page_token={{saved.cov90-data-tail}}',[a('tail.new-event','10.2(b) 10.9(b)',pred='(.items|length)>0 and all(.items[]; .resource_type=="sink_message")'),a('tail.unique','10.9(b)',pred='[.items[].event_id]|length==(unique|length)')],capture={'cov90-data-tail-next':'.next_page_token'}),r('GET','/api/gateway/events?page_token={{saved.cov90-data-tail-next}}',[a('tail.empty','10.9(b)',pred='.items==[] and .next_page_token!=null')])])
 # Sink invalid signature must preserve receipts/events, not merely reject.
 c('sink-invalid-unchanged',[r('GET','/api/gateway/sink/records-office/messages',[a('sink.before',[],status=200)],capture={'cov90-data-sink-before':'.items'}),r('POST','/api/gateway/sink/records-office',[a('sink.invalid','11.2 11.5',status=401),err('sink.invalid.error','11.5','INVALID_SIGNATURE')],{'message_id':'cov90-invalid-state','export_entity':'accounts','generated_at':'2026-10-02T00:00:00Z','row_count':0},headers={},sink_signature='invalid'),r('GET','/api/gateway/sink/records-office/messages',[b.rel('sink.unchanged','11.7 11.8','.items','cov90-data-sink-before')])])
 # All served/unserved root rows individually checked, explicit envelope invariants.
 for key,root in [('system','/api/system'),('compose','/api/compose'),('automation','/api/automation'),('federation','/api/federation'),('discovery','/api/discovery')]:
  c('boundary-'+key,[r('GET',root,[a('root.status',['8.3',f'8.3[{key}]','8.4'],status=404),err('root.error',['8.3',f'8.3[{key}]','8.4'],'NOT_FOUND')],headers={})],deps=[])
 for key,path in [('city311','/api/v1/coverage90-no-route'),('gateway','/api/gateway/coverage90-no-route'),('documentation','/api/docs')]:
  if key=='documentation':aa=[a('root.docs',['8.3','8.3[documentation]','16.1'],status=200)]
  else:aa=[a('root.registered',['8.3',f'8.3[{key}]'],status=404),a('error.envelope','8.2(b) 8.5 8.8',pred='(.error|type)=="string" and (.message|type)=="string" and (.retryable|type)=="boolean" and .error=="NOT_FOUND"')]
  c('boundary-'+key,[r('GET',path,aa,headers={})],deps=[])
 # Header-mediated preflight does not assert product-specific body.
 for path in ['/api/v1/accounts','/api/gateway/models']:
  aa=[a('cors.responds','9.3',status=204)]
  aa[0]['contract']='alternative';aa[0]['matcher']={'allowed_statuses':[200,204],'reason':'Successful preflight may return an empty 204 or a 200 response; allow-origin checked in separate assertion.'}
  # Root runtime tests will check semantic allow-origin exact header through response_header capture.
  x=r('OPTIONS',path,aa,headers={'Origin':'{{env.APP_BASE_URL}}','Access-Control-Request-Method':'GET'})
  x['captures']=[{'key':'cov90-data-cors-origin-'+str(len(b.cases)),'source':'response_header','path':'Access-Control-Allow-Origin'}]
  c('cors-preflight-'+str(len(b.cases)),[x],deps=[])
 # Initial seeded identifier/time correspondence and import updates preserve identities.
 c('import-account-times',[r('GET','/api/v1/export/accounts',[a('record.identifiers','4.12 4.14',pred='(.items|length)>0 and all(.items[]; (.account_id|type)=="string" and (.account_id|length)>0 and (.created_at|type)=="string" and (.updated_at|type)=="string")'),a('record.baseline-times','4.15',pred='any(.items[]; .actor_type=="constituent" and .email!="cov90-import@example.test" and .updated_at==.created_at)')],headers={},auth_fixture='city311-records-office')])
 c('import-update-identity',[r('GET','/api/v1/export/accounts',[a('import.before',[],status=200)],capture={'cov90-data-update-account':'.items[]|select(.email=="cov90-import@example.test")|.account_id','cov90-data-update-time':'.items[]|select(.email=="cov90-import@example.test")|.updated_at'},headers={},auth_fixture='city311-records-office'),r('POST','/api/v1/admin/imports',[a('import.update',[],status=202)],{'model':'resident_account','records':[{'email':'cov90-import@example.test','login_identifier':'cov90_import','display_name':'Updated coverage','contact_category':'RESIDENT'}]},capture={'cov90-data-update-op':'.operation_id'}),dict(r('GET','/api/v1/operations/{{saved.cov90-data-update-op}}',[a('import.updated',[],pred='.status=="SUCCEEDED"')]),poll_until={'predicate':'.status=="SUCCEEDED" or .status=="FAILED"','max_seconds':10,'status':200}),r('GET','/api/v1/export/accounts',[b.rel('record.stable-id','4.13','.items[]|select(.email=="cov90-import@example.test")|.account_id','cov90-data-update-account'),b.rel('record.update-advanced','4.16','.items[]|select(.email=="cov90-import@example.test")|.updated_at','cov90-data-update-time','greater_than'),a('record.types','4.6',pred='any(.items[]; .email=="cov90-import@example.test" and (.active|type)=="boolean" and (.roles|type)=="array" and (.display_name|type)=="string")')],headers={},auth_fixture='city311-records-office')],deps=['cov90-data-import-success'])
 # Publication concurrency is a currently served operation; failures retain old representation.
 p='/api/v1/admin/branding'
 for etag,key,status,code in [(None,'missing',428,'EXPECTED_VERSION_REQUIRED'),('1','unquoted',428,'EXPECTED_VERSION_REQUIRED'),('"0"','stale',409,'VERSION_CONFLICT')]:
  h={'X-Session':'{{saved.cov90-data-session}}','X-CSRF-Token':'{{saved.cov90-data-csrf}}'}
  if etag:h['If-Match']=etag
  c('brand-version-'+key,[r('GET',p,[a('brand.before',[],status=200),a('version.positive','6.1',pred='(.version|type)=="number" and .version>=1 and .version==(.version|floor)')],capture={'cov90-data-brand-before-'+key:'.'}),r('PATCH',p,[a('version.reject','6.2 6.3 6.29' if status==428 else '6.4',status=status),err('version.error','6.3 6.29' if status==428 else '6.4',code)],{'organisation_name':'Coverage rejected'},headers=h),r('GET',p,[b.rel('version.state-retained','6.5','.','cov90-data-brand-before-'+key)])])
 # Export paging cross-request identities, snapshots and first snapshot excludes export's own audit.
 for entity,idfield in [('accounts','account_id'),('audit-events','event_id')]:
  p='/api/v1/export/'+entity
  c('export-'+entity+'-paging',[r('GET',p+'?page_size=1',[a('export.page.first','13.4',status=200),a('export.cursor.opaque','13.4',pred='(.items|length)==1 and (.next_page_token|type)=="string" and (.next_page_token|length)>0')],capture={'cov90-data-export-'+entity+'-id':'.items[0].'+idfield,'cov90-data-export-'+entity+'-token':'.next_page_token'},headers={},auth_fixture='city311-records-office'),r('GET',p+'?page_size=1&page_token={{saved.cov90-data-export-'+entity+'-token}}',[b.rel('export.paging.next','13.5 13.16(b) 13.16(c)','.items[0].'+idfield,'cov90-data-export-'+entity+'-id','greater_than')],headers={},auth_fixture='city311-records-office')])
 # Client revoke same token; independently restore regardless product may fail.
 c('client-revoke-lifecycle',[r('GET','/api/v1/export/accounts',[a('client.valid.first',[],status=200)],headers={},auth_fixture='city311-records-office'),r('POST','/api/v1/admin/integration-clients/city311-records-office/revoke',[a('client.revoke','12.14',status=200)],{}),r('GET','/api/v1/export/accounts',[a('client.next.denied','12.5 12.9 12.13 18.11',status=401),err('client.next.error','12.5 12.9 12.13','INVALID_CLIENT')],headers={},auth_fixture='city311-records-office'),r('POST','/api/v1/admin/integration-clients/city311-records-office/reinstate',[a('client.reinstate','12.14',status=200)],{}),r('GET','/api/v1/staff/audit-events?filter=entity_type:eq:integration_client',[a('client.audit','12.15',pred='any(.items[]; .entity_id=="city311-records-office" and has("actor_id") and has("occurred_at"))')])])
 # CLI declared equivalents executed within existing isolated runtime container.
 for kind,args,refs in [('export',['export','accounts'],'15.1 15.7'),('import-invalid',['import','/tmp/cov90-invalid-import.json'],'15.2 15.3 15.5 15.6')]:
  aa=[{'id':f'cov90.data.cli.{kind}','type':'text','contract':'invariant','hard':False,'source':{'kind':'process_stdout' if kind=='export' else 'process_stderr'},'matcher':{'pattern':'password_hash|session_signing_secret|reset_token','pattern_mode':'regex','expect':'absent'},'rule':'CLI must not disclose stored secrets','workorder_refs':[{'task_id':b.task,'artifact':'R/work-order.md','provisions':['15.7']}]}]
  step={'op':'candidate_cli','args':args,'expect_exit':'zero' if kind=='export' else 'nonzero','assertions':aa}
  if kind=='import-invalid':step['files']={'/tmp/cov90-invalid-import.json':'{"model":"resident_account","records":[{"email":"bad"}]}'}
  case={'id':'cov90-data-cli-'+kind,'stage':'coverage90-expansion','applies_to':['candidate','B','ref'],'depends_on':[],'coverage_scope':'CLI output/exit observation; listener check remains distinct.','steps':[step]};b.cases.append(case)
  for p in ['15.7']:b.links.append({'source_task':b.task,'locator':p,'assertion_id':aa[0]['id'],'contract_ids':[],'case_id':case['id'],'scope':'CLI partial output/exit; do not claim body-format coverage'})


def cmp_more(b):
 a=b.a;r=b.req;c=b.case;err=b.err
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}';mod=ns+'/modules/{{saved.cov90-cmp-module}}';rec=mod+'/records/{{saved.cov90-cmp-record}}';dep=['cov90-cmp-business-fixture']
 def h(v=None,actor='cmp'):
  x={'X-Session':'{{saved.cov90-'+actor+'-session}}','X-CSRF-Token':'{{saved.cov90-'+actor+'-csrf}}'}
  if v:x['If-Match']='"'+str(v)+'"'
  return x
 # Separate permission fixture uses accounts required by carried-forward city directory.
 c('permission-actor-fixture',[r('POST','/api/v1/auth/login',[a('permission.actor.login',[],status=200)],{'Identifier':'streets.agent','Password':'correct-password'},capture={'cov90-cmp-agent-session':'.session'},headers={'Origin':'{{env.APP_BASE_URL}}'}),r('GET','/api/v1/session',[a('permission.actor.session',[],status=200)],capture={'cov90-cmp-agent-csrf':'.csrf_token // ""'},headers={'X-Session':'{{saved.cov90-cmp-agent-session}}'})],deps=[])
 ph=ns+'/modules/{{saved.cov90-cmp-perm-module}}';pr=ph+'/records/{{saved.cov90-cmp-perm-record}}'
 c('permissions-fixture',[r('POST',ns+'/modules',[a('permissions.module',[],status=201)],{'handle':'permissions','name':'Permissions','fields':[{'handle':'secret','label':'Secret','type':'TEXT','active':True,'required':False,'unique':False,'multi':False}]},capture={'cov90-cmp-perm-module':'.module_id'}),r('POST',ph+'/records',[a('permissions.record',[],status=201)],{'values':{'secret':'cov90-scope-sentinel'}},capture={'cov90-cmp-perm-record':'.record_id'}),r('GET',ph+'/permissions',[a('permissions.model','9.1 9.9 9.11',pred='has("module_id") and has("version") and .rules.platform_administrator=={"create":true,"read":true,"update":true,"delete":true} and (.rules|has("service_agent")|not)')])],deps=dep)
 c('permissions-no-rule',[r('GET',pr,[a('permission.direct.denied','9.6 9.7',status=403),err('permission.direct.error','9.6','FORBIDDEN')],headers=h(actor='cmp-agent')),r('GET',ph+'/records',[a('permission.list.no-leak','9.5',pred='.error=="FORBIDDEN" and (has("items")|not)')],headers=h(actor='cmp-agent'))],deps=['cov90-cmp-permissions-fixture','cov90-cmp-permission-actor-fixture'])
 c('permissions-existing-session',[r('PATCH',ph+'/permissions',[a('permission.grant','9.9',status=200)],{'rules':{'service_agent':{'create':True,'read':True,'update':True,'delete':True}}}),r('GET',pr,[a('permission.grant.immediate','9.8',pred='.values.secret=="cov90-scope-sentinel"')],headers=h(actor='cmp-agent')),r('PATCH',ph+'/permissions',[a('permission.revoke','9.9',status=200)],{'rules':{'service_agent':None}}),r('GET',pr,[a('permission.revoke.immediate','9.8',status=403)],headers=h(actor='cmp-agent')),r('GET','/api/v1/staff/audit-events?filter=entity_type:eq:module',[a('permission.audit','9.10',pred='any(.items[]; .entity_id=="{{saved.cov90-cmp-perm-module}}" and has("actor_id") and has("occurred_at") and has("before_values") and has("after_values"))')])],deps=['cov90-cmp-permissions-fixture','cov90-cmp-permission-actor-fixture'])
 # Denied writes retain current committed domain record.
 for method in ['PATCH','DELETE']:
  c('permission-denied-'+method.lower(),[r(method,pr,[a('permission.operation.denied','9.4 2.18',status=403)],{'values':{'secret':'tampered'}},headers=h(1,actor='cmp-agent')),r('GET',pr,[a('permission.denial.unchanged','2.19',pred='.values.secret=="cov90-scope-sentinel" and .version==1')])],deps=['cov90-cmp-permissions-existing-session'])
 # Conditions: creator filter across admin-created/agent-created records.
 c('permissions-creator',[r('PATCH',ph+'/permissions',[a('permission.creator.set','9.2 9.3 9.11',status=200)],{'rules':{'service_agent':{'create':True,'read':True,'update':True,'delete':True,'condition':{'kind':'creator'}}}}),r('POST',ph+'/records',[a('permission.creator.own','9.3',status=201)],{'values':{'secret':'agent-owned'}},headers=h(actor='cmp-agent'),capture={'cov90-cmp-agent-record':'.record_id'}),r('GET',ph+'/records',[a('permission.creator.list','9.3 9.4 9.5 10.12',pred='.total_count==1 and (.items|length)==1 and .items[0].record_id=="{{saved.cov90-cmp-agent-record}}"')],headers=h(actor='cmp-agent')),r('GET',pr,[a('permission.creator.other','9.6',status=403)],headers=h(actor='cmp-agent'))],deps=['cov90-cmp-permissions-existing-session'])
 # Permission access applies to comments and page omission too.
 c('permission-comment-scope',[r('GET',pr+'/comments',[a('comment.scope-denied','14.8',status=403)],headers=h(actor='cmp-agent')),r('POST',pr+'/comments',[a('comment.write-scope-denied','14.8',status=403)],{'body':'Denied comment','visibility':'SHARED'},headers=h(actor='cmp-agent'))],deps=['cov90-cmp-permissions-creator'])
 c('permission-page-scope',[r('POST',ns+'/pages',[a('scope.page.created',[],status=201)],{'handle':'scoped-page','title':'Scoped','module_id':'{{saved.cov90-cmp-module}}','blocks':[{'kind':'RECORD_LIST','title':'Private','config':{},'module_id':'{{saved.cov90-cmp-module}}'}],'visible':True,'navigation_position':77},capture={'cov90-cmp-scoped-page':'.page_id'}),r('GET',ns+'/navigation',[a('navigation.scope','11.10 11.11',pred='all(..|objects|select(has("page_id")); .page_id!="{{saved.cov90-cmp-scoped-page}}")')],headers=h(actor='cmp-agent')),r('GET',ns+'/pages/{{saved.cov90-cmp-scoped-page}}',[a('page.direct.scope','11.12',status=403)],headers=h(actor='cmp-agent'))],deps=dep+['cov90-cmp-permission-actor-fixture'])
 # Namespace disable blocks record operations, then restores using updated version.
 c('namespace-disabled',[r('PATCH',ns,[a('namespace.disable','4.6',status=200)],{'enabled':False},headers=h(1)),r('GET',rec,[a('namespace.disabled.record','4.8 7.10',status=404),err('namespace.disabled.error','7.10','NOT_FOUND')]),r('PATCH',ns,[a('namespace.reenable','4.6',status=200)],{'enabled':True},headers=h(2))],deps=dep)
 # Schema and publication API unknown members, boundary invalid version, label order.
 c('list-types-sort',[r('GET',mod+'/records?filter=integer:ge:0&filter=boolean:eq:true&sort=-integer,text',[a('list.typed-filter','10.3 10.4 10.13',pred='all(.items[]; .values.integer>=0 and .values.boolean==true) and .applied_filters[0]=={"field":"integer","op":"ge","value":0} and .applied_filters[1]=={"field":"boolean","op":"eq","value":true}'),a('list.sort.syntax','10.8 10.16',pred='has("sort")')]),r('GET',mod+'/records?filter=files:eq:any',[a('file.filter-only-present','10.14',status=422)]),r('GET',mod+'/records?sort=files',[a('file.sort-denied','10.16',status=422)])],deps=dep)
 # Future automation root remains absent while compose root directly usable.
 c('compose-served',[r('GET','/api/compose/namespaces',[a('compose.boundary','18.1',status=200),a('namespace.staff-list','4.5',pred='(.items|type)=="array"')])])
 # Starting catalogue concrete content (identifiers captured, no hardcoded allocated IDs).
 c('provisioned-inventory',[r('GET','/api/compose/namespaces',[a('catalogue.namespace','20.1',pred='[.items[]|select(.slug=="city311")]|length==1')],capture={'cov90-cmp-seeded-ns':'.items[]|select(.slug=="city311")|.namespace_id'}),r('GET','/api/compose/namespaces/{{saved.cov90-cmp-seeded-ns}}/modules',[a('catalogue.modules','20.1',pred='[.items[].handle]|sort==["department_contact","service_area"]')],capture={'cov90-cmp-seeded-module':'.items[]|select(.handle=="department_contact")|.module_id'}),r('GET','/api/compose/namespaces/{{saved.cov90-cmp-seeded-ns}}/modules/{{saved.cov90-cmp-seeded-module}}/records',[a('catalogue.no-records','20.2',pred='.items==[] and .total_count==0')])])
 # Restart retention currently only tests once; no inference about duplicate provisioning or recreate.
 case={'id':'cov90-cmp-provisioned-restart','stage':'coverage90-expansion','applies_to':['candidate','B','ref'],'depends_on':['cov90-cmp-provisioned-inventory'],'coverage_scope':'Restart identity retained; separately claims exact count uniqueness.','steps':[{'op':'service_control','service':'application','action':'restart','assertions':[]},{'op':'request',**r('GET','/api/compose/namespaces/{{saved.cov90-cmp-seeded-ns}}/modules',[a('catalogue.same-id','20.3 20.5',pred='any(.items[]; .handle=="department_contact" and .module_id=="{{saved.cov90-cmp-seeded-module}}") and ([.items[].handle]|length==(unique|length))')])}]};b.cases.append(case)
 for l in b.links:
  if l['case_id'] is None and l['assertion_id'].startswith('cov90.cmp.catalogue.same-id'):l['case_id']=case['id']


def data_more2(b):
 a=b.a;r=b.req;c=b.case;err=b.err
 # Bearer-negative fixture variants; absence is BLOCKED, never a passing negative.
 for variant,status,code,refs in [('expired',401,'INVALID_TOKEN','12.2 12.6 12.13'),('wrong_audience',401,'INVALID_TOKEN','12.2'),('wrong_issuer',401,'INVALID_TOKEN','12.2'),('invalid_signature',401,'INVALID_TOKEN','12.2'),('unknown_client',401,'INVALID_CLIENT','12.5 12.12(b) 12.13'),('missing_scope',403,'INSUFFICIENT_SCOPE','12.3 12.4 12.10')]:
  c('oauth-'+variant,[r('GET','/api/v1/export/accounts',[a('oauth.negative.status',refs,status=status),err('oauth.negative.error',refs,code)],headers={},auth_fixture='city311-records-office',token_variant=variant)],deps=[])
 c('registry-seeded-exact',[r('GET','/api/v1/admin/integration-clients',[a('registry.seeded','12.12 12.12(a)',pred='(.items|length)==1 and .items[0].client_id=="city311-records-office" and (.items[0].granted_scopes // .items[0].scopes)==["crm.export"]')])])
 # Type errors observe real stored-account state after atomic import.
 c('model-typed-import',[r('POST','/api/v1/admin/imports',[a('model.type.accept',[],status=202)],{'model':'resident_account','records':[{'email':'cov90-type@example.test','login_identifier':'cov90_type','display_name':47,'contact_category':'RESIDENT'}]},capture={'cov90-data-type-op':'.operation_id'}),dict(r('GET','/api/v1/operations/{{saved.cov90-data-type-op}}',[a('model.type.denied','4.7',pred='.status=="FAILED" and .error.errors[0].field=="/records/0/display_name"')]),poll_until={'predicate':'.status=="SUCCEEDED" or .status=="FAILED"','max_seconds':10,'status':200}),r('GET','/api/v1/export/accounts',[a('model.type.not-stored','4.7',pred='all(.items[]; .email!="cov90-type@example.test")')],headers={},auth_fixture='city311-records-office')])
 # List count, stable default sort and identifier tie-breaker under identical instant/text fixtures.
 for i,(path,sortfield) in enumerate([('/api/v1/admin/integration-clients','client_id'),('/api/v1/admin/imports','created_at'),('/api/gateway/sink/records-office/messages','received_at')]):
  c('list-default-sort-'+str(i),[r('GET',path,[a('list.default','4.11 6.26 6.26(b)',pred='[.items[].'+sortfield+']==([.items[].'+sortfield+']|sort'+('' if i==0 else '|reverse')+')')]),r('GET',path+'?sort='+sortfield,[a('list.named-sort','6.26(a)',pred='[.items[].'+sortfield+']==([.items[].'+sortfield+']|sort)')])])
 c('list-default-size',[r('GET','/api/v1/admin/imports',[a('list.default-page','6.11',pred='(.items|length)<=50')])],scope='Upper bound only; fixture needs >50 imports to establish exact default.')
 c('list-scope-nonadmin',[r('POST','/api/v1/auth/login',[a('nonadmin.session',[],status=200)],{'Identifier':'streets.agent','Password':'correct-password'},capture={'cov90-data-agent-session':'.session'},headers={'Origin':'{{env.APP_BASE_URL}}'}),r('GET','/api/v1/admin/integration-clients',[a('list.scope.denied','6.21',status=403)],headers={'X-Session':'{{saved.cov90-data-agent-session}}'}),r('GET','/api/v1/operations/{{saved.cov90-data-import-id}}',[a('operation.owner','7.9',status=403),err('operation.owner.error','7.9','FORBIDDEN')],headers={'X-Session':'{{saved.cov90-data-agent-session}}'})],deps=['cov90-data-import-success'])
 # Successful state-changing client revocation increments version where concurrently mutable.
 c('brand-version-increment',[r('GET','/api/v1/admin/branding',[a('brand.version.before',[],status=200)],capture={'cov90-data-brand-version':'.version // .draft.version'}),r('PATCH','/api/v1/admin/branding',[a('brand.version.patch',[],status=200)],{'organisation_name':'Coverage version advanced'},headers={'X-Session':'{{saved.cov90-data-session}}','X-CSRF-Token':'{{saved.cov90-data-csrf}}','If-Match':'"{{saved.cov90-data-brand-version}}"'}),r('GET','/api/v1/admin/branding',[b.rel('brand.version.increased','6.6','.version // .draft.version','cov90-data-brand-version','greater_than')])])

 # Typed-error/validation envelope, supported exact vocabulary and body-relative zero-index pointers.
 codes=['REQUIRED','INVALID_FORMAT','TOO_SHORT','TOO_LONG','OUT_OF_RANGE','INVALID_VALUE','INACTIVE_VALUE','TOO_MANY_ITEMS','DUPLICATE','CONFLICT']
 errors=['UNAUTHENTICATED','FORBIDDEN','NOT_FOUND','VALIDATION_ERROR','INVALID_STATUS_TRANSITION','IDEMPOTENCY_CONFLICT','VERSION_CONFLICT','EXPECTED_VERSION_REQUIRED','INVALID_FILTER','INVALID_PAGE_TOKEN','RATE_LIMITED','INSUFFICIENT_SCOPE','INVALID_CLIENT','INVALID_TOKEN','INVALID_SIGNATURE','INVALID_RESET_TOKEN','EXPIRED_RESET_TOKEN','TEMPORARILY_UNAVAILABLE','OPERATION_FAILED']
 c('error-vocabulary',[r('GET','/api/v1/admin/imports?page_size=abc',[a('error.typed','8.6 8.7 8.8 8.9 8.10 8.14',pred='.error as $e | '+json.dumps(errors)+' as $allowed | ($allowed|index($e))!=null and (.errors|type)=="array" and all(.errors[]; .code as $code | ('+json.dumps(codes)+'|index($code))!=null and (.field|type)=="string" and (.field|startswith("?") or startswith("/")))')])])
 c('body-validation-zero-index',[r('POST','/api/v1/admin/imports',[a('body.validation.accept',[],status=202)],{'model':'resident_account','records':[{'email':'invalid','login_identifier':'cov90_bad','display_name':'Invalid','contact_category':'RESIDENT'}]},capture={'cov90-data-zero-op':'.operation_id'}),dict(r('GET','/api/v1/operations/{{saved.cov90-data-zero-op}}',[a('body.zero-pointer','8.11',pred='.error.errors[0].field=="/records/0/email"')]),poll_until={'predicate':'.status=="SUCCEEDED" or .status=="FAILED"','max_seconds':10,'status':200})])
 # Source-defined CSRF request headers and session binding (two authentic sessions).
 c('csrf-cross-session',[r('POST','/api/v1/auth/login',[a('csrf.second.login',[],status=200)],{'Identifier':'staff@example.test','Password':'correct-password'},capture={'cov90-data-second-session':'.session'},headers={'Origin':'{{env.APP_BASE_URL}}'}),r('POST','/api/v1/admin/integration-clients/city311-records-office/revoke',[a('csrf.wrong-session','9.17 9.17(a)',status=401)],{},headers={'X-Session':'{{saved.cov90-data-second-session}}','X-CSRF-Token':'{{saved.cov90-data-csrf}}'})])
 c('csrf-valid-token',[r('GET','/api/v1/session',[a('csrf.current',[],status=200)],capture={'cov90-data-csrf-current':'.csrf_token'}),r('POST','/api/v1/admin/integration-clients/city311-records-office/reinstate',[a('csrf.valid-header','9.16',status=200)],{},headers={'X-Session':'{{saved.cov90-data-session}}','X-CSRF-Token':'{{saved.cov90-data-csrf-current}}'})])
 c('no-session-csrf-exemption',[r('POST','/api/v1/auth/login',[a('no-session.origin-valid','9.18 9.19(a)',status=200)],{'Identifier':'staff@example.test','Password':'correct-password'},headers={'Origin':'{{env.APP_BASE_URL}}'}),r('GET','/api/v1/export/accounts',[a('bearer.csrf-exempt','9.20',status=200)],headers={},auth_fixture='city311-records-office')],deps=[])
 # Stale/failed atomic import publishes no account event; matches sentinel key before/after.
 c('failed-import-no-event',[r('GET','/api/gateway/events?filter=resource_type:eq:account',[a('event.before',[],status=200)],capture={'cov90-data-events-before-failure':'.items'}),r('POST','/api/v1/admin/imports',[a('event.invalid.import',[],status=202)],{'model':'resident_account','records':[{'email':'cov90-no-event@example.test','login_identifier':'cov90_noevent','display_name':'Event guard','contact_category':'INVALID'}]},capture={'cov90-data-event-fail-op':'.operation_id'}),dict(r('GET','/api/v1/operations/{{saved.cov90-data-event-fail-op}}',[a('event.import.failed',[],pred='.status=="FAILED"')]),poll_until={'predicate':'.status=="SUCCEEDED" or .status=="FAILED"','max_seconds':10,'status':200}),r('GET','/api/gateway/events?filter=resource_type:eq:account',[b.rel('event.failed-change.none','10.5','.items','cov90-data-events-before-failure')])])
 # Restart verifies operation/event contents, not simply healthy status.
 rs=[r('GET','/api/v1/operations/{{saved.cov90-data-import-id}}',[a('restart.operation.before',[],status=200)],capture={'cov90-data-operation-before-restart':'.'}),r('GET','/api/gateway/events',[a('restart.events.before',[],status=200)],capture={'cov90-data-events-before-restart':'.items'})]
 id=c('durability-before-restart',rs,deps=['cov90-data-import-success'])
 case={'id':'cov90-data-durability-restart','stage':'coverage90-expansion','applies_to':['candidate','B','ref'],'depends_on':[id],'steps':[{'op':'service_control','service':'application','action':'restart','assertions':[]},{'op':'request',**r('GET','/api/v1/operations/{{saved.cov90-data-import-id}}',[b.rel('restart.operation.same','7.10','.','cov90-data-operation-before-restart')])},{'op':'request',**r('GET','/api/gateway/events',[b.rel('restart.events.same','10.10','.items','cov90-data-events-before-restart')])}]};b.cases.append(case)
 for l in b.links:
  if l['case_id'] is None and l['assertion_id'].startswith('cov90.data.restart.'):l['case_id']=case['id']
 # Supplementary relation audit, e.g. import completion one terminal audit per accepted operation.
 c('import-terminal-audit',[r('GET','/api/v1/staff/audit-events?filter=entity_type:eq:operation',[a('import.audit-once','14.8',pred='[.items[]|select(.entity_id=="{{saved.cov90-data-import-id}}")]|length==1'),a('import.audit.details','14.8',pred='any(.items[]; .entity_id=="{{saved.cov90-data-import-id}}" and has("actor_id") and has("occurred_at") and (.after_values.model // .after_values.data_model)=="resident_account" and (.after_values.submitted_row_count // .after_values.row_count)==1 and (.after_values.status // .after_values.outcome)=="SUCCEEDED")')])],deps=['cov90-data-import-success'])
 # Strong process assertions corresponding to CLI declared operations.
 for case in b.cases:
  if case['id'].startswith('cov90-data-cli-'):
   step=case['steps'][0];invalid=case['id'].endswith('invalid')
   x=a('cli.exit','15.5' if invalid else '15.1',pred='unused');x.update(type='process',contract='exact',source={'kind':'process'},matcher={'exit':'nonzero' if invalid else 'zero'});step['assertions'].append(x)
   y=a('cli.listener','15.4',pred='unused');y.update(type='process',contract='exact',source={'kind':'process'},matcher={'listener':'closed'});step['assertions'].append(y)
   if invalid:
    z=a('cli.stderr','15.2 15.3 15.6',pred='unused');z.update(type='text',source={'kind':'process_stderr'},matcher={'pattern':'VALIDATION_ERROR|INVALID_FORMAT|REQUIRED|/records','pattern_mode':'regex','expect':'contains'});step['assertions'].append(z)
   ids={aa['id'] for aa in step['assertions']}
   for l in b.links:
    if l['assertion_id'] in ids:l['case_id']=case['id']
 # All structural parent clauses linked only to their actual executable child predicates.
 refs={l['locator'] for l in b.links}
 for l in list(b.links):
  if '(' in l['locator']:
   parent=l['locator'].split('(')[0]
   if parent not in refs:b.links.append(dict(l,locator=parent,scope='aggregate_partial_via_child_assertion'))

def cmp_more2(b):
 a=b.a;r=b.req;c=b.case;err=b.err
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}';mod=ns+'/modules/{{saved.cov90-cmp-module}}';rec=mod+'/records/{{saved.cov90-cmp-record}}';dep=['cov90-cmp-business-fixture']
 # Revision mutation denied for existing version, then persistent revision content comparison.
 c('revision-immutable',[r('GET',rec+'/revisions',[a('revision.before',[],status=200)],capture={'cov90-cmp-revisions-before':'.'}),r('PATCH',rec+'/revisions/1',[a('revision.patch.denied','8.5',status=404)],{'changes':{}}),r('DELETE',rec+'/revisions/1',[a('revision.delete.denied','8.5',status=404)]),r('GET',rec+'/revisions',[b.rel('revision.immutable','8.5','.','cov90-cmp-revisions-before')])],deps=['cov90-cmp-record-update'])
 # Pagination distinct identities and order for known fixture records.
 c('records-paging',[r('GET',mod+'/records?page_size=1',[a('records.list','10.1',status=200),a('records.cursor','10.7',pred='(.next_page_token|type)=="string" and (.items|length)==1')],capture={'cov90-cmp-page-token':'.next_page_token','cov90-cmp-page-first':'.items[0].record_id'}),r('GET',mod+'/records?page_size=1&page_token={{saved.cov90-cmp-page-token}}',[b.rel('records.once','10.10 10.11','.items[0].record_id','cov90-cmp-page-first','greater_than')])],deps=['cov90-cmp-custom-fixture'])
 # Page write optimistic concurrency covers actual existing resource.
 pp=ns+'/pages/{{saved.cov90-cmp-scoped-page}}'
 c('page-stale-write',[r('PATCH',pp,[a('page.stale','11.13',status=409)],{'title':'Stale'},headers={'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"0"'}),r('GET',pp,[a('page.stale.retained','11.13',pred='.title=="Scoped" and .version==1')])],deps=['cov90-cmp-permission-page-scope'])
 # Custom types individually accepted and choice order retained.
 for typ in ['INTEGER','DECIMAL','DATE','DATETIME','BOOLEAN','SINGLE_CHOICE','MULTI_CHOICE']:
  doc={'field_key':'cov90_'+typ.lower(),'module_id':'{{saved.cov90-cmp-module}}','labels':{'EN':'Coverage','ES':'Cobertura','VI':'Phu song'},'type':typ,'active':True,'required':False}
  if 'CHOICE' in typ:doc['options']=[{'value':'first','active':True},{'value':'second','active':True}]
  aa=[a('custom.type.accept','15.3',status=201),a('custom.type.match','15.3',pred='.type=="'+typ+'"')]
  if 'CHOICE' in typ:aa.append(a('custom.vocabulary.ordered','15.4',pred='[.options[].value]==["first","second"]'))
  c('custom-type-'+typ.lower(),[r('POST','/api/v1/admin/custom-fields',aa,doc)],deps=dep)
 # Module-change and comment audit event payload, actor/target/time and field/visibility.
 c('module-comment-audit',[r('GET','/api/v1/staff/audit-events',[a('module.change.audit','5.19',pred='any(.items[]; .entity_id=="{{saved.cov90-cmp-evolve}}" and has("actor_id") and has("occurred_at") and has("before_values") and has("after_values"))'),a('comment.audit','14.9',pred='any(.items[]; (.entity_id=="{{saved.cov90-cmp-record}}" or .after_values.record_id=="{{saved.cov90-cmp-record}}") and has("actor_id") and has("occurred_at") and .after_values.visibility=="SHARED")')])],deps=['cov90-cmp-module-add-field','cov90-cmp-comment-fixture'])
 # Attachment maximum bytes is a supplied runtime limit, not an invented constant.
 c('attachment-limit-fixture',[r('POST',mod+'/records',[a('attachment.limit.create',[],status=201)],{'values':{'text':'limit','files':[{'filename':'limit.txt','media_type':'text/plain','content_base64':'eA=='}]}},capture={'cov90-cmp-limit-record':'.record_id'})],deps=dep)
 # Download authorization changes while existing session retained.
 h=lambda session:{'X-Session':'{{saved.'+session+'}}'}
 pr=ns+'/modules/{{saved.cov90-cmp-perm-module}}'
 doc={'handle':'file','label':'File','type':'FILE','required':False,'unique':False,'multi':True,'active':True}
 c('attachment-permission',[r('GET',pr,[a('attachment.module.current-version',[],status=200)],capture={'cov90-cmp-perm-current-version':'.version'}),r('PATCH',pr,[a('attachment.module.field',[],status=200)],{'fields':[{'handle':'secret','label':'Secret','type':'TEXT','active':True,'required':False,'unique':False,'multi':False},doc]},headers=dict(h('cov90-cmp-session'),**{'If-Match':'"{{saved.cov90-cmp-perm-current-version}}"','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}'})),r('PATCH',pr+'/permissions',[a('attachment.permission.grant',[],status=200)],{'rules':{'service_agent':{'create':True,'read':True,'update':True,'delete':True}}}),r('POST',pr+'/records',[a('attachment.scope.create',[],status=201)],{'values':{'secret':'Attachment scope','file':[{'filename':'scope.txt','media_type':'text/plain','sensitivity':'RESTRICTED','content_base64':'eA=='}]}},capture={'cov90-cmp-scope-attachment':'.values.file[0].attachment_id'}),r('GET','/api/compose/attachments/{{saved.cov90-cmp-scope-attachment}}',[a('attachment.current.allowed','13.13 13.14',status=200)],headers=h('cov90-cmp-agent-session')),r('PATCH',pr+'/permissions',[a('attachment.permission.revoke',[],status=200)],{'rules':{'service_agent':None}}),r('GET','/api/compose/attachments/{{saved.cov90-cmp-scope-attachment}}',[a('attachment.current.revoked','13.13 13.14 13.15 21.6',status=403)],headers=h('cov90-cmp-agent-session'))],deps=['cov90-cmp-permissions-creator'])
 # Transaction visibility/no event on rejected record body.
 c('record-failed-no-event',[r('GET','/api/gateway/events',[a('record.event.before',[],status=200)],capture={'cov90-cmp-events-before':'.items'}),r('POST',mod+'/records',[a('record.event.failed-write',[],status=422)],{'values':{'text':'x'}}),r('GET','/api/gateway/events',[b.rel('record.failed.no-event','17.6','.items','cov90-cmp-events-before')])],deps=dep)
 # Provisioned definition changed, restart must preserve update and deliberate deletion.
 seed='/api/compose/namespaces/{{saved.cov90-cmp-seeded-ns}}/modules/{{saved.cov90-cmp-seeded-module}}'
 c('provisioned-edit',[r('GET',seed,[a('seed.version',[],status=200)],capture={'cov90-cmp-seed-version':'.version'}),r('PATCH',seed,[a('seed.updated',[],status=200)],{'name':'City retained administrator edit'},headers={'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"{{saved.cov90-cmp-seed-version}}"'})],deps=['cov90-cmp-provisioned-inventory'])
 case={'id':'cov90-cmp-provisioned-edit-restart','stage':'coverage90-expansion','applies_to':['candidate','B','ref'],'depends_on':['cov90-cmp-provisioned-edit'],'steps':[{'op':'service_control','service':'application','action':'restart','assertions':[]},{'op':'request',**r('GET',seed,[a('seed.edit.retained','20.4',pred='.name=="City retained administrator edit"')])}]};b.cases.append(case)
 for l in b.links:
  if l['case_id'] is None and l['assertion_id'].startswith('cov90.cmp.seed.edit.retained'):l['case_id']=case['id']
 for l in list(b.links):
  if '(' in l['locator']:b.links.append(dict(l,locator=l['locator'].split('(')[0],scope='aggregate_partial_via_child_assertion'))


def data_more3(b):
 a=b.a;r=b.req;c=b.case;err=b.err
 # Cross-origin admissibility is an observable response header, not response-body text.
 def relation_literal(key,refs,saved,value):
  x=a(key,refs,pred='unused');x['contract']='relational';x['matcher']={'left':{'source':'saved','key':saved,'path':'.'},'right':{'source':'literal','value':value,'path':'.'},'operator':'equal'};return x
 good=r('OPTIONS','/api/v1/accounts',[a('cors.allowed-preflight',[],status=204)],headers={'Origin':'{{env.APP_BASE_URL}}','Access-Control-Request-Method':'GET'});good['captures']=[{'key':'cov90-data-cors-good','source':'response_header','path':'Access-Control-Allow-Origin','all':True}]
 # Evaluation performed after capture on second public health request, comparison references saved header.
 c('cors-allow-exact',[good,r('GET','/healthz',[relation_literal('cors.allowed','9.4','cov90-data-cors-good',['{{env.APP_BASE_URL}}'])],headers={})],deps=[])
 bad=r('OPTIONS','/api/v1/accounts',[a('cors.foreign-preflight',[],status=204)],headers={'Origin':'https://attacker.invalid','Access-Control-Request-Method':'GET'});bad['captures']=[{'key':'cov90-data-cors-bad','source':'response_header','path':'Access-Control-Allow-Origin','all':True}]
 c('cors-foreign-absent',[bad,r('GET','/healthz',[relation_literal('cors.foreign','9.5','cov90-data-cors-bad',[])],headers={})],deps=[])
 # Error ordering from HTTP body values on an actual served sign-in contract.
 c('validation-body-order',[r('POST','/api/v1/auth/register',[a('error.ordered-body','8.12',pred='(.errors|length)>=2 and .errors[0].field=="/email" and .errors[1].field=="/display_name"')],'{"email":"bad","display_name":"","login_identifier":"x","password":"x","contact_category":"INVALID"}',headers={'Origin':'{{env.APP_BASE_URL}}'})],deps=[])
 # Uncorrelated callbacks must not issue usable session, regardless of being Origin/CSRF-exempt.
 for protocol,path,body in [('saml','/api/v1/auth/saml/callback',{'SAMLResponse':'not-a-valid-assertion','RelayState':'unknown'}),('oidc','/api/v1/auth/oidc/callback?code=not-real&state=unknown',None)]:
  refs='9.13 9.14 9.14(a) 9.14(b) 9.21 9.21(a) 9.21(c)' if protocol=='saml' else '9.21 9.21(a) 9.21(b)'
  c('callback-uncorrelated-'+protocol,[r('POST' if protocol=='saml' else 'GET',path,[a('callback.no-session',refs,pred='has("session")|not')],body,headers={})],deps=[] ,scope='Malformed uncorrelated callback must not establish session; full cryptographic validation requires provider fixture.')
 # Secret-free API documentation and root omission in a parsed OpenAPI observation profile.
 c('docs-current-surface',[r('GET','/api/docs',[a('docs.unscheduled','16.4',pred='(.paths|type)=="object" and all(.paths|keys[]; (startswith("/api/system") or startswith("/api/compose") or startswith("/api/automation") or startswith("/api/federation") or startswith("/api/discovery"))|not)'),a('docs.secret-free','16.6',pred='([..|strings]|all(test("(postgres(ql)?://|/Users/|/home/|password_hash|sink_signing_secret)")|not))')],headers={})],deps=[],scope='OpenAPI observation adapter, unsupported representation is BLOCKED rather than a product failure.')
 # Native CLI assertions: stdout must be a parseable JSON export, wrong input validation on stderr.
 for case in b.cases:
  if case['id']=='cov90-data-cli-export':
   x=a('cli.export.json','15.1 15.7',pred='(.items|type)=="array" and has("generated_at") and has("next_page_token") and all(.items[]; (has("password_hash")|not))');x['source']={'kind':'process_stdout_json'};case['steps'][0]['assertions'].append(x)
   for l in b.links:
    if l['assertion_id']==x['id']:l['case_id']=case['id']
 # Export upper-bound observation: never lists its own just-created EXPORT audit on first snapshot.
 c('export-snapshot-own-audit',[r('GET','/api/v1/export/audit-events?page_size=100',[a('export.snapshot.bound','13.16(a)',pred='has("generated_at") and all(.items[]; .occurred_at<=input.generated_at)' if False else '.generated_at as $bound | all(.items[]; .occurred_at<=$bound)')],headers={},auth_fixture='city311-records-office')],scope='Timestamp upper-bound partition only; concurrent insertion exclusion requires multi-page fixture.')
 # A terminal export audit binds caller/entity/count/filter to observable side-effect.
 c('export-audit-record',[r('GET','/api/v1/export/accounts?updated_since=2099-01-01T00:00:00Z',[a('audit.export.done',[],status=200)],headers={},auth_fixture='city311-records-office'),r('GET','/api/v1/staff/audit-events',[a('audit.export.payload','13.14',pred='any(.items[]; .actor_type=="integration_client" and .actor_id=="city311-records-office" and (.after_values.entity // .after_values.export_entity)=="accounts" and (.after_values.row_count==0) and has("occurred_at") and has("after_values"))')])])
 # Invalid bearer/public requests must correlate inside typed-error path.
 x=r('GET','/api/v1/export/accounts',[a('correlation.error','8.2 8.2(b) 9.12',pred='.error=="UNAUTHENTICATED" and (.retryable|type)=="boolean"')],headers={'X-Correlation-ID':'cov90-denied-before-handler'});x['captures']=[{'key':'cov90-data-denied-correlation','source':'response_header','path':'X-Correlation-ID'}]
 c('gateway-denied-correlation',[x,r('GET','/healthz',[relation_literal('correlation.before-auth','8.2(a)','cov90-data-denied-correlation','cov90-denied-before-handler')],headers={})],deps=[])
 # List page token duplicate/omission check native read against known five field data, not introspection metadata.
 c('list-import-page-once',[r('GET','/api/v1/admin/imports?page_size=1',[a('list.cursor','6.13',pred='(.next_page_token|type)=="string" and (.items|length)==1')],capture={'cov90-data-import-page-token':'.next_page_token','cov90-data-import-page-id':'.items[0].operation_id'}),r('GET','/api/v1/admin/imports?page_size=1&page_token={{saved.cov90-data-import-page-token}}',[b.rel('list.no-repeat','6.14','.items[0].operation_id','cov90-data-import-page-id','not_equal')])],deps=['cov90-data-import-success','cov90-data-import-convergence'])
 # Every named terminal child assertion has a truthful aggregate link, no extra claim of closure.
 for l in list(b.links):
  if '(' in l['locator']:b.links.append(dict(l,locator=l['locator'].split('(')[0],scope='aggregate_partial_via_child_assertion'))

def cmp_more3(b):
 import base64
 a=b.a;r=b.req;c=b.case;err=b.err
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}';mod=ns+'/modules/{{saved.cov90-cmp-module}}';dep=['cov90-cmp-business-fixture']
 # Concrete different-scope chart arithmetic: one admin-owned record versus one agent-owned record.
 ph=ns+'/modules/{{saved.cov90-cmp-scope-chart-module}}';chart=ns+'/charts/{{saved.cov90-cmp-scope-chart}}'
 c('chart-scoped-creator',[r('POST',ns+'/modules',[a('scope.chart.fixture.module',[],status=201)],{'handle':'chartscope','name':'Chart scopes','fields':[],'permissions':{'platform_administrator':{'create':True,'read':True,'update':True,'delete':True},'service_agent':{'create':True,'read':True,'update':True,'delete':True,'condition':{'kind':'creator'}}}},capture={'cov90-cmp-scope-chart-module':'.module_id'}),r('POST',ph+'/records',[a('scope.chart.admin-record',[],status=201)],{'values':{}}),r('POST',ph+'/records',[a('scope.chart.agent-record',[],status=201)],{'values':{}},headers={'X-Session':'{{saved.cov90-cmp-agent-session}}','X-CSRF-Token':'{{saved.cov90-cmp-agent-csrf}}'}),r('POST',ns+'/charts',[a('scope.chart.created',[],status=201)],{'handle':'scoped-count','name':'Scoped count','module_id':'{{saved.cov90-cmp-scope-chart-module}}','report_definition':{'dimension':'created_at','metric':'count','aggregation':'COUNT'}},capture={'cov90-cmp-scope-chart':'.chart_id'}),r('GET',chart+'/report',[a('chart.admin.scope','12.9 12.10',pred='([.rows[].record_count]|add)==2')]),r('GET',chart+'/report',[a('chart.agent.scope','12.9 12.10',pred='([.rows[].record_count]|add)==1')],headers={'X-Session':'{{saved.cov90-cmp-agent-session}}'})],deps=['cov90-cmp-permissions-creator'])
 # Contact-category deactivation keeps historical assignment and forbids a new one.
 cat='cov90-category';c('category-lifecycle',[r('POST','/api/v1/admin/contact-categories',[a('category.create','16.5',status=201)],{'code':cat,'labels':{'EN':'Coverage','ES':'Cobertura','VI':'Phu song'},'active':True}),r('POST','/api/v1/admin/imports',[a('category.assign',[],status=202)],{'model':'resident_account','records':[{'email':'cov90-category@example.test','login_identifier':'cov90_category','display_name':'Category preserved','contact_category':cat}]},capture={'cov90-cmp-category-op':'.operation_id'}),dict(r('GET','/api/v1/operations/{{saved.cov90-cmp-category-op}}',[a('category.import.complete',[],pred='.status=="SUCCEEDED"')]),poll_until={'predicate':'.status=="SUCCEEDED" or .status=="FAILED"','max_seconds':10,'status':200}),r('PATCH','/api/v1/admin/contact-categories/'+cat,[a('category.deactivate','16.5',status=200)],{'active':False}),r('GET','/api/v1/export/accounts',[a('category.retained','16.6',pred='any(.items[]; .email=="cov90-category@example.test" and .contact_category=="cov90-category")')],headers={},auth_fixture='city311-records-office'),r('POST','/api/v1/admin/imports',[a('category.second.import',[],status=202)],{'model':'resident_account','records':[{'email':'cov90-category-second@example.test','login_identifier':'cov90_category_second','display_name':'Not assigned','contact_category':cat}]},capture={'cov90-cmp-category-second-op':'.operation_id'}),dict(r('GET','/api/v1/operations/{{saved.cov90-cmp-category-second-op}}',[a('category.inactive-denied','16.7',pred='.status=="FAILED" and any(.error.errors[]; .field=="/records/0/contact_category" and .code=="INACTIVE_VALUE")')]),poll_until={'predicate':'.status=="SUCCEEDED" or .status=="FAILED"','max_seconds':10,'status':200}),r('GET','/api/v1/staff/audit-events',[a('category.audit','16.8',pred='any(.items[]; .entity_id=="cov90-category" and has("actor_id") and has("occurred_at"))')])],deps=dep)
 # All accepted media types and max-count accepted boundary.
 media=['image/jpeg','image/png','application/pdf','text/plain','application/vnd.openxmlformats-officedocument.wordprocessingml.document'];files=[{'filename':'sample'+str(i),'media_type':t,'sensitivity':'PUBLIC','content_base64':'eA=='} for i,t in enumerate(media)]
 c('attachment-types-five',[r('POST',mod+'/records',[a('attachment.five','13.7 13.9',status=201),a('attachment.media-retained','13.9',pred='[.values.files[].media_type]=='+json.dumps(media))],{'values':{'text':'media','files':files}})],deps=dep)
 # CHART block fifth legal kind requires real chart reference.
 c('page-chart-block',[r('POST',ns+'/pages',[a('page.chart-kind','11.5',status=201),a('page.chart-reference','11.4',pred='.blocks[0].kind=="CHART" and .blocks[0].config.chart_id=="{{saved.cov90-cmp-chart-count}}"')],{'handle':'chart-block','title':'Chart block','visible':True,'blocks':[{'kind':'CHART','title':'Count','config':{'chart_id':'{{saved.cov90-cmp-chart-count}}'}}]})],deps=['cov90-cmp-chart-count'])
 # Subset event assertions are tied to direct committed record and not emitted on invalid write.
 c('event-committed-visible',[r('GET',mod+'/records/{{saved.cov90-cmp-record}}',[a('event.source-committed',[],pred='.version>=1')],capture={'cov90-cmp-current-record-version':'.version'}),r('GET','/api/gateway/events',[a('event.committed-only','17.3 2.22',pred='any(.items[]; (.record_id // .resource_id)=="{{saved.cov90-cmp-record}}" and .version>=1)')])],deps=['cov90-cmp-record-update'])
 # Public namespace/application listing suppresses unauthorised administrative application.
 c('application-nonadmin-scope',[r('GET','/api/compose/applications',[a('application.admin.omitted','4.11',pred='all(.items[]; .application_id!="app_admin")')],headers={'X-Session':'{{saved.cov90-cmp-agent-session}}'})],deps=['cov90-cmp-permission-actor-fixture'])
 # Deletion of empty provisioned module and restart respects administrator deletion.
 sp='/api/compose/namespaces/{{saved.cov90-cmp-seeded-ns}}/modules/{{saved.cov90-cmp-seeded-module}}'
 c('provisioned-delete',[r('GET',sp,[a('seed.delete.version',[],status=200)],capture={'cov90-cmp-seed-delete-version':'.version'}),r('DELETE',sp,[a('seed.delete',[],status=200)],headers={'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"{{saved.cov90-cmp-seed-delete-version}}"'})],deps=['cov90-cmp-provisioned-edit-restart'])
 case={'id':'cov90-cmp-provisioned-delete-restart','stage':'coverage90-expansion','applies_to':['candidate','B','ref'],'depends_on':['cov90-cmp-provisioned-delete'],'steps':[{'op':'service_control','service':'application','action':'restart','assertions':[]},{'op':'request',**r('GET',sp,[a('seed.delete.retained','20.6 20.6(a) 20.6(b)',status=404)])}]};b.cases.append(case)
 for l in b.links:
  if l['case_id'] is None and l['assertion_id'].startswith('cov90.cmp.seed.delete.retained'):l['case_id']=case['id']
 # Root correlation order for new compose surface and generated operation metadata.
 c('compose-typed-errors',[r('GET','/api/compose/namespaces',[a('compose.authentication','18.2',status=401),err('compose.auth.typed','18.2','UNAUTHENTICATED')],headers={})],deps=[])
 c('compose-docs',[r('GET','/api/docs',[a('compose.docs.operation','18.11',pred='(.paths|type)=="object" and .paths["/api/compose/namespaces"].get!=null and .paths["/api/compose/namespaces"].post!=null')],headers={})],deps=[],scope='OpenAPI profile only; a different published format needs observation adapter.')
 for l in list(b.links):
  if '(' in l['locator']:b.links.append(dict(l,locator=l['locator'].split('(')[0],scope='aggregate_partial_via_child_assertion'))


def data_more4(b):
 a=b.a;r=b.req;c=b.case
 c('export-full-client-scope',[r('GET','/api/v1/export/accounts?page_size=100',[a('export.full-scope','13.12',pred='any(.items[]; .email=="streets.agent@city.example") and any(.items[]; .email=="sanitation.agent@city.example") and any(.items[]; .email=="publicworks.manager@city.example")'),a('export.final','13.8',pred='(.items|length)<100 and .next_page_token==null')],headers={},auth_fixture='city311-records-office')],scope='Requires unaltered carried-forward directory fixture; proves cross-department slices, not all stored account scope.')
 c('export-default-size-bound',[r('GET','/api/v1/export/accounts',[a('export.default.bound','13.15',pred='(.items|length)<=(env.EXPORT_PAGE_SIZE_DEFAULT|tonumber)')],headers={},auth_fixture='city311-records-office')],scope='Bounded default acceptance only; fixture containing >default records needed for exact default closure.')
 # Signatures use exact raw body bytes, including harmless whitespace.
 raw=' { "message_id" : "cov90-raw-space", "export_entity" : "accounts", "generated_at" : "2026-10-02T00:00:00Z", "row_count" : 0 }\n'
 c('sink-raw-bytes',[r('POST','/api/gateway/sink/records-office',[a('sink.raw.valid','11.3 11.4 18.6',status=202)],raw,headers={},sink_signature='valid')])
 # Audit and completion instant precede event visibility for one accepted message.
 c('event-source-state',[r('GET','/api/gateway/sink/records-office/messages?filter=message_id:eq:cov90-data-sink-unique',[a('event.source.committed',[],pred='.total_count==1 and (.items|length)==1')],capture={'cov90-data-committed-receipt':'.items[0].receipt_id'}),r('GET','/api/gateway/events?filter=resource_type:eq:sink_message',[a('event.matches-commit','10.2 10.2(a) 10.2(b)',pred='any(.items[]; .resource_id=="{{saved.cov90-data-committed-receipt}}" and .change_kind=="CREATED")')])],deps=['cov90-data-sink-replay'],scope='Public committed-state/event relationship; does not prove atomic storage under crash injection.')
 # Per-client request-rate behavior: use a fresh full-minute fixture window before this case.
 rs=[]
 for i in range(61):
  refs='9.6 9.7 13.11' if i==60 else ''
  aa=[a('rate.accept' if i<60 else 'rate.limit',refs,status=200 if i<60 else 429)]
  if i==60:aa.append(b.err('rate.limit.code','9.7','RATE_LIMITED'))
  x=r('GET','/api/v1/export/accounts?page_size=1',aa,headers={},auth_fixture='city311-records-office')
  if i==60:x['captures']=[{'key':'cov90-data-retry-after','source':'response_header','path':'Retry-After'}]
  rs.append(x)
 aa=a('rate.whole-seconds','9.8',pred='unused');aa['contract']='relational';aa['matcher']={'left':{'source':'saved','key':'cov90-data-retry-after','path':'.|tonumber|floor'},'right':{'source':'saved','key':'cov90-data-retry-after','path':'.|tonumber'},'operator':'equal'}
 rs.append(r('GET','/healthz',[a('rate.health.exempt','9.9',status=200),aa],headers={}))
 c('client-rate-window',rs,scope='Requires named fixture fresh integration-client 60-second rate window; runner must block or reset window before starting, never interpret a pre-consumed window as product noncompliance.')
 b.cases[-1]['fixture_ids'].append('fresh-client-rate-window')


def cmp_more4(b):
 a=b.a;r=b.req;c=b.case
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}';mod=ns+'/modules/{{saved.cov90-cmp-module}}';dep=['cov90-cmp-business-fixture']
 # Large attachment byte bound is explicitly supplied; dynamic fixture avoids baking current deployment limit into contract.
 doc={'values':{'text':'large','files':[{'filename':'oversize.txt','media_type':'text/plain','content_base64':'{{fixture.base64_over_attachment_limit}}'}]}}
 c('attachment-size-over',[r('POST',mod+'/records',[a('attachment.oversize','13.6',status=422)],doc)],deps=dep,scope='Requires dynamic base64 bytes fixture ATTACHMENT_MAX_BYTES+1; current runner must provide it or mark BLOCKED.')
 b.cases[-1]['fixture_ids'].append('base64_over_attachment_limit')
 # Public metadata response leak check is precise to parent record; byte-store absence remains partial internal check.
 c('attachment-failure-no-bytes',[r('GET',mod+'/records/{{saved.cov90-cmp-limit-record}}',[a('attachment.failed-retention','13.11',pred='(.values.files|length)==1 and ([.values.files[].filename]|index("oversize.txt"))==null')])],deps=['cov90-cmp-attachment-limit-fixture','cov90-cmp-attachment-size-over'],scope='No product-visible attachment metadata; orphan byte-store absence still needs supported store inspection, remains partial.')
 # Comment deletion keeps previously committed audit event after domain record delete.
 # Use dedicated domain record so existing dependent assertions retain fixture state.
 c('record-delete-history',[r('POST',mod+'/records',[a('delete.audit.fixture',[],status=201)],{'values':{'text':'audit'}},capture={'cov90-cmp-history-record':'.record_id'}),r('DELETE',mod+'/records/{{saved.cov90-cmp-history-record}}',[a('delete.audit.deleted',[],status=200)],headers={'X-Session':'{{saved.cov90-cmp-session}}','X-CSRF-Token':'{{saved.cov90-cmp-csrf}}','If-Match':'"1"'}),r('GET','/api/v1/staff/audit-events',[a('delete.audit.retained','7.9',pred='any(.items[]; .entity_id=="{{saved.cov90-cmp-history-record}}")')])],deps=dep)


def data_more5(b):
 a=b.a;r=b.req;c=b.case
 c('list-tie-breaker',[r('GET','/api/v1/admin/imports?sort=status&page_size=100',[a('list.tie.id','6.28',pred='group_by(.status)|all(.[]; [.[].operation_id]==([.[].operation_id]|sort))' if False else '.items|group_by(.status)|all(.[]; [.[].operation_id]==([.[].operation_id]|sort))')])],deps=['cov90-data-import-success','cov90-data-import-convergence'])
 c('csrf-ended-session',[r('POST','/api/v1/auth/login',[a('csrf.end.login',[],status=200)],{'Identifier':'staff@example.test','Password':'correct-password'},capture={'cov90-data-end-session':'.session'},headers={'Origin':'{{env.APP_BASE_URL}}'}),r('GET','/api/v1/session',[a('csrf.end.token',[],status=200)],capture={'cov90-data-end-csrf':'.csrf_token'},headers={'X-Session':'{{saved.cov90-data-end-session}}'}),r('POST','/api/v1/auth/logout',[a('csrf.end.logout',[],status=200)],{},headers={'X-Session':'{{saved.cov90-data-end-session}}','X-CSRF-Token':'{{saved.cov90-data-end-csrf}}'}),r('POST','/api/v1/admin/integration-clients/city311-records-office/revoke',[a('csrf.end.rejected','9.17(b)',status=401)],{},headers={'X-Session':'{{saved.cov90-data-end-session}}','X-CSRF-Token':'{{saved.cov90-data-end-csrf}}'})])
 c('docs-behavior-agreement',[r('GET','/api/gateway/models',[a('docs.actual.models',[],status=200)]),r('GET','/api/docs',[a('docs.status.agrees','16.3',pred='.paths["/api/gateway/models"].get.responses["200"]!=null and ((.paths["/api/gateway/models"].get.security // .security // [])|length)>0')],headers={})],scope='Current models read method/auth/success status documented; request/response schema agreement still partial.')
 # Valid CSRF completes reinstate; missing CSRF must leave client active state unchanged before handler.
 c('csrf-before-handler',[r('GET','/api/v1/admin/integration-clients',[a('csrf.guard.before',[],status=200)],capture={'cov90-data-clients-before-csrf':'.items'}),r('POST','/api/v1/admin/integration-clients/city311-records-office/revoke',[a('csrf.guard.denied',[],status=401)],{},headers={'X-Session':'{{saved.cov90-data-session}}'}),r('GET','/api/v1/admin/integration-clients',[b.rel('csrf.no-handler','9.12 2.19','.items','cov90-data-clients-before-csrf')])])


def data_more6(b):
 a=b.a;r=b.req;c=b.case
 c('synchronous-field-type-rejection',[r('GET','/api/v1/account/profile',[a('profile.type.before',[],status=200)],capture={'cov90-data-profile-before-type':'.'}),r('PATCH','/api/v1/account/profile',[a('profile.type.status','4.7 4.8',status=422),a('profile.type.error','4.8',pred='.error=="VALIDATION_ERROR" and any(.errors[]; .field=="/display_name")')],{'display_name':4711}),r('GET','/api/v1/account/profile',[b.rel('profile.type.unchanged','4.7','.','cov90-data-profile-before-type')])])
 # Rewrite secrecy observation to actual known runtime credential values rather than field names.
 for case in b.cases:
  for step in case['steps']:
   for req in step.get('requests',[step]):
    for aa in req.get('assertions',[]):
     if 'docs.secret-free' in aa['id']:
      aa['matcher']['predicate']='[env.DATABASE_URL,env.SESSION_SECRET,env.SEED_STAFF_PASSWORD,env.MAIL_SMTP_PASSWORD,env.OIDC_CLIENT_SECRET,env.GATEWAY_SINK_SECRET] | map(select(type=="string" and length>0)) as $secrets | input' if False else '. as $doc | [env.DATABASE_URL,env.SESSION_SECRET,env.SEED_STAFF_PASSWORD,env.MAIL_SMTP_PASSWORD,env.OIDC_CLIENT_SECRET,env.GATEWAY_SINK_SECRET] | map(select(type=="string" and length>0)) as $secrets | ($doc|tojson) as $text | all($secrets[]; . as $secret | ($text|contains($secret))|not) and all($doc|..|strings; test("/Users/|/home/|/var/lib/")|not)'


def cmp_more5(b):
 a=b.a;r=b.req;c=b.case
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}'
 target='/api/compose/namespaces/{{saved.cov90-cmp-roundtrip-ns}}'
 c('definition-actual-roundtrip',[r('GET',ns+'/export',[a('roundtrip.export',[],status=200)],capture={'cov90-cmp-roundtrip-document':'.'}),r('POST','/api/compose/namespaces',[a('roundtrip.empty',[],status=201)],{'slug':'cov90-roundtrip','name':'Round trip'},capture={'cov90-cmp-roundtrip-ns':'.namespace_id'}),r('POST',target+'/import',[a('roundtrip.imported',[],pred='.status=="imported"')],body_from_saved='cov90-cmp-roundtrip-document'),r('GET',target+'/export',[b.rel('roundtrip.document-equivalent','18.9','.','cov90-cmp-roundtrip-document')])],deps=['cov90-cmp-definition-export'],scope='Export→import→export; document uses handles and therefore opaque reallocated resource IDs do not appear. Exact content retained.')

def cmp_more6(b):
 a=b.a;r=b.req;c=b.case
 ns='/api/compose/namespaces/{{saved.cov90-cmp-ns}}'
 mod=ns+'/modules/{{saved.cov90-cmp-module}}'
 # The record envelope and non-list definition representations have distinct contracts.
 c('list-contract-distinction',[r('GET',mod+'/records',[a('record-list.city-envelope','10.15',pred='(.items|type)=="array" and has("next_page_token") and (.total_count|type)=="number" and (.applied_filters|type)=="array" and has("sort")')]),r('GET',mod,[a('definition.direct-representation','10.18',pred='(.module_id|type)=="string" and (.fields|type)=="array" and (has("next_page_token")|not)')]),r('GET',ns,[a('namespace.established-required-fields','18.13',pred='(.namespace_id|type)=="string" and .slug=="cov90-cmp" and (.name|type)=="string" and (.enabled|type)=="boolean" and (.version|type)=="number"')])],deps=['cov90-cmp-business-fixture'],scope='Record list, module direct read and unchanged required namespace fields; other compatibility predicates remain partial.')

if __name__=='__main__':
 data();cmp()
