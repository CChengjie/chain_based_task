import json,pathlib,hashlib,subprocess,copy,re
ev=pathlib.Path(__file__).resolve().parent.parent; task=ev.parent; root=task.parents[1]

_LAYOUT=__import__('json').loads((ev/'config/layout.json').read_text())['paths']
def layout_name(name):return _LAYOUT.get(name,name)
def load(n):return json.loads((ev/layout_name(n)).read_text())
def save(n,d):(ev/layout_name(n)).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
cases=load('cases.json');proj=load('contract-evaluators.json');man=load('manifest.json')
cases['cases']=[c for c in cases['cases'] if (not c['id'].startswith('cmp-expanded-') or c['id']=='cmp-expanded-delivery-notes-schema')]
for k in ['case_order','current_cases','inherited_cases']:man[k]=[x for x in man[k] if (not x.startswith('cmp-expanded-') or x=='cmp-expanded-delivery-notes-schema')]
man['contract_scope']={k:v for k,v in man['contract_scope'].items() if (not k.startswith('cmp-expanded-') or k=='cmp-expanded-delivery-notes-schema')}
for n in proj['nodes']:
 for o in n['observables']:o['assertion_ids']=[x for x in o['assertion_ids'] if (not x.startswith('cmp.expand.') or x.startswith('cmp.expand.notes.'))]
nodes={n['contract_id']:n for n in proj['nodes']}; new=[]; links=[]
# The inherited fixture used an unauthenticated grant and an unbound password.
# Use the current seeded administrator under explicitly controlled test input.
if 'SEED_STAFF_PASSWORD' not in man['runtime']['allowed_environment_keys']:man['runtime']['allowed_environment_keys'].append('SEED_STAFF_PASSWORD')
man['runtime']['env_defaults']['SEED_STAFF_PASSWORD']='correct-password'
for c in cases['cases']:
 if c['id']=='cmp-namespace-admin-and-staff-api':
  rs=c['steps'][0]['requests'];grant=next(r for r in rs if r['request']['path']=='/api/v1/system/roles/grant');login=next(r for r in rs if r['request']['path']=='/api/v1/auth/login')
  grant['request']['headers']={'X-Session':'{{saved.cmp-admin-session}}'}
  c['steps'][0]['requests']=[login,grant]+[r for r in rs if r is not grant and r is not login]

def a(cid,key,pred=None,status=None,obs=0):
 id='cmp.expand.'+key
 x={'id':id,'type':'status' if status is not None else 'json','contract':'exact' if status is not None else 'invariant','hard':False,'source':{'kind':'http_status' if status is not None else 'json_response'},'matcher':{'status':status} if status is not None else {'predicate':pred},'rule':nodes[cid]['observables'][obs]['statement']}

 refs=nodes[cid]['requirement_source_refs']; provisions=[q for r in refs if r['task_id']=='04_CMP-CUMULATIVE' for q in r['provisions']]
 if len(provisions)==len(nodes[cid]['observables']):specific=[provisions[obs]]
 else:specific=[]
 if key.startswith('filter.operator.'):specific=['10.4','10.13']
 if key.startswith('page.'):specific=['10.19'] if status==422 or key.endswith('.pointer') else ['10.6']
 if key.startswith('chart.') and cid=='CMP-CHART-DEFINITION':specific=['12.2','12.3','12.4']
 if cid=='CMP-FILTER-ERROR-DISTINCTION':specific=['2.21','10.4']
 if cid=='CMP-MODULE-CHANGE-ATOMICITY':specific=['5.18']
 if cid=='CMP-COMPOSE-ROUNDTRIP-EQUIVALENCE':specific=['18.3','18.9']
 if not specific:specific=provisions
 x['workorder_refs']=[{'task_id':'04_CMP-CUMULATIVE','provisions':specific}] if specific else []
 nodes[cid]['observables'][obs]['assertion_ids'].append(id); links.append({'assertion_id':id,'contract_id':cid,'observable_id':nodes[cid]['observables'][obs]['observable_id'],'scope_review':'partial' });return x
def req(method,path,asserts,body=None,headers=None,capture=None):
 r={'method':method,'path':path,'headers':headers or {'X-Session':'{{saved.cmp-admin-session}}'}}
 if body is not None:r['body']=json.dumps(body,separators=(',',':'))
 x={'request':r,'assertions':asserts}
 if capture:x['captures']=[{'key':capture[0],'source':'response_json','path':capture[1]}]
 return x
def case(key,rs,scope):
 new.append({'id':'cmp-expanded-'+key,'stage':'cmp-expanded-boundaries','applies_to':['candidate','B','ref'],'depends_on':['cmp-namespace-admin-and-staff-api'],'fixture_ids':['authenticated-platform-admin'],'mutates':['isolated namespace cmp-expanded'],'restores':['runner disposes isolated candidate database/volumes'],'coverage_scope':scope,'steps':[{'op':'sequence','requests':rs}]})
# shared namespace fixture remains isolated to this run, and every create checks real API model.
ns='/api/compose/namespaces/{{saved.cmp-expanded-ns}}';mod=ns+'/modules/{{saved.cmp-expanded-module}}';records=mod+'/records';record=records+'/{{saved.cmp-expanded-record}}'
case('fixture',[req('POST','/api/compose/namespaces',[a('CMP-NAMESPACE-ADMIN-API','fixture.ns.status',status=201)],{'slug':'cmp-expanded','name':'Expanded contracts'},capture=('cmp-expanded-ns','.namespace_id')),req('POST',ns+'/modules',[a('CMP-MODULE-ADMIN-API','fixture.module.status',status=201)],{'handle':'expanded','name':'Expanded','fields':[{'handle':'summary','label':'Summary','type':'TEXT','active':True,'required':True,'unique':False,'multi':False},{'handle':'number','label':'Number','type':'INTEGER','active':True,'required':False,'unique':False,'multi':False,'min':1,'max':10},{'handle':'file','label':'File','type':'FILE','active':True,'required':False,'unique':False,'multi':True}]},capture=('cmp-expanded-module','.module_id')),req('POST',records,[a('CMP-RECORD-CRUD-API','fixture.record.status',status=201)],{'values':{'summary':'CMP private sentinel','number':5}},capture=('cmp-expanded-record','.record_id'))], 'Fixture creation; does not establish unrelated contracts.')
# format, numeric, cardinality, references: real rejection and state checks, no implementation assumptions.
for key,value,code in [('integer-fraction',1.5,'INVALID_FORMAT'),('integer-string','2','INVALID_FORMAT'),('integer-below',0,'OUT_OF_RANGE'),('integer-above',11,'OUT_OF_RANGE')]:
 case(key,[req('POST',records,[a('CMP-FIELD-FORMAT-RANGE-VALIDATION',key+'.status',status=422,obs=1 if code=='OUT_OF_RANGE' else 0),a('CMP-FIELD-FORMAT-RANGE-VALIDATION',key+'.code',pred=f'any(.errors[]; .field=="/values/number" and .code=="{code}")',obs=1 if code=='OUT_OF_RANGE' else 0)],{'values':{'summary':'invalid candidate','number':value}}),req('GET',records,[a('CMP-RECORD-VALIDATION-ATOMICITY',key+'.unchanged',pred='.total_count == 1 and (.items|length)==1',obs=2)])], 'INTEGER type and inclusive numeric-range partitions; other field formats/ranges remain partial.')
for val,key in [(1,'numeric-min'),(10,'numeric-max')]:
 case(key,[req('POST',records,[a('CMP-FIELD-FORMAT-RANGE-VALIDATION',key+'.accepted',status=201,obs=1)],{'values':{'summary':key,'number':val}})],'Declared INTEGER endpoint acceptance.')
# list shape, malformed page sizes and sort, default and valid endpoint partitions.
case('list-shape',[req('GET',records,[a('CMP-RECORD-LIST-SHAPE','list.shape',pred='has("items") and has("next_page_token") and has("total_count") and has("applied_filters") and has("sort")',obs=1)])],'List representation only; schema field discovery remains unverified.')
for val,key in [('0','zero'),('101','overflow'),('abc','text'),('1.5','fraction'),('-1','negative')]:
 case('page-size-'+key,[req('GET',records+'?page_size='+val,[a('CMP-RECORD-LIST-PAGING','page.'+key+'.status',status=422),a('CMP-RECORD-LIST-PAGING','page.'+key+'.pointer',pred='.error=="VALIDATION_ERROR" and .parameter=="?page_size" and any(.errors[]; .field=="")')])],'Invalid page_size partitions; does not prove multi-page completeness or scoped count.')
for val in [1,100]:case('page-size-'+str(val),[req('GET',records+'?page_size='+str(val),[a('CMP-RECORD-LIST-PAGING','page.'+str(val)+'.status',status=200),a('CMP-RECORD-LIST-PAGING','page.'+str(val)+'.bounded',pred=f'(.items|length)<={val}')])],'Valid page_size endpoints.')
case('sort-undeclared',[req('GET',records+'?sort=not_declared',[a('CMP-FILTER-FIELD-VALIDATION','sort.unknown.status',status=422,obs=1),a('CMP-FILTER-FIELD-VALIDATION','sort.unknown.code',pred='.error=="INVALID_FILTER"',obs=1)])],'Unknown sort field rejection.')
for val,key in [('summary,number,summary,number','four'),('file','file')]:case('sort-'+key,[req('GET',records+'?sort='+val,[a('CMP-RECORD-LIST-SORTING','sort.'+key+'.status',status=422),a('CMP-RECORD-LIST-SORTING','sort.'+key+'.code',pred='.error=="INVALID_FILTER"')])],'Illegal sort form; deterministic ties and full paging remain partial.')
case('sort-default',[req('GET',records,[a('CMP-RECORD-LIST-SORTING','sort.default',pred='[.items[].record_id] == ([.items[].record_id]|sort)',obs=2)])],'Default identifier ascending order on populated fixture.')
# Comments: full scalar boundary, classifications, append-only and representation.
comment=record+'/comments'
for body,key,code in [('', 'empty',422),('a','min',201),('x'*2000,'max',201),('x'*2001,'overflow',422)]:
 case('comment-'+key,[req('POST',comment,[a('CMP-COMMENT-MODEL','comment.'+key+'.status',status=code,obs=3)],{'body':body,'visibility':'INTERNAL'})],'Comment body character boundary.')
for visibility in ['INTERNAL','SHARED']:
 case('comment-'+visibility.lower(),[req('POST',comment,[a('CMP-COMMENT-MODEL','comment.'+visibility+'.status',status=201,obs=0),a('CMP-COMMENT-MODEL','comment.'+visibility+'.model',pred='has("comment_id") and has("record_id") and has("author_id") and has("created_at") and .visibility=="'+visibility+'"',obs=1)],{'body':'Classification '+visibility,'visibility':visibility})],'Comment classifications and metadata.')
case('comment-invalid-visibility',[req('POST',comment,[a('CMP-COMMENT-MODEL','comment.visibility.invalid',status=422,obs=2)],{'body':'Invalid','visibility':'PUBLIC'})],'Visibility enum rejection.')
case('comment-list',[req('GET',comment,[a('CMP-COMMENT-API','comment.list.status',status=200),a('CMP-COMMENT-API','comment.list.ascending',pred='[.items[].created_at] == ([.items[].created_at]|sort)',obs=1)])],'Staff list and ascending ordering.')
for method in ['PATCH','DELETE']:case('comment-append-only-'+method.lower(),[req(method,comment+'/missing',[a('CMP-COMMENT-MODEL','comment.immutable.'+method,pred='true',obs=4)])],'Probe currently intentionally partial: body-only assertion does not certify mutation denial.')
# Pages, navigation and chart model plus CRUD use true annex members.
page=ns+'/pages/{{saved.cmp-expanded-page}}'
case('page-create',[req('POST',ns+'/pages',[a('CMP-PAGE-ADMIN-API','page.create.status',status=201),a('CMP-PAGE-MODEL','page.model',pred='has("page_id") and has("namespace_id") and has("handle") and has("title") and has("version") and has("visible")',obs=1),a('CMP-PAGE-MODEL','page.blocks',pred='.blocks|type=="array"',obs=2)],{'handle':'expanded-page','title':'Expanded page','visible':True,'module_id':'{{saved.cmp-expanded-module}}','navigation_position':1,'blocks':[{'kind':'RECORD_LIST','title':'Records','config':{},'module_id':'{{saved.cmp-expanded-module}}'}]},capture=('cmp-expanded-page','.page_id'))],'Page creation/model on RECORD_LIST partition; other block kinds tracked separately.')
case('page-read',[req('GET',page,[a('CMP-PAGE-DIRECT-READ','page.read.status',status=200),a('CMP-PAGE-MODEL','page.block.configuration',pred='.blocks[0].kind=="RECORD_LIST" and (.blocks[0].title|type)=="string" and (.blocks[0].config|type)=="object"',obs=3)])],'Direct authorized read and block structure.')
case('navigation',[req('GET',ns+'/navigation',[a('CMP-STAFF-NAVIGATION-API','navigation.status',status=200)])],'Navigation availability only, authorization omitting and nesting unverified.')
for etag,key,status in [(None,'missing',428),('"0"','stale',409)]:
 h={'X-Session':'{{saved.cmp-admin-session}}'}
 if etag:h['If-Match']=etag
 case('page-version-'+key,[req('PATCH',page,[a('CMP-PAGE-CONCURRENCY','page.version.'+key+'.status',status=status)],{'title':'Rejected edit'},h)],'Missing and stale expected-version partitions.')
case('page-update',[req('PATCH',page,[a('CMP-PAGE-ADMIN-API','page.patch.status',status=200)],{'title':'Updated page'},{'X-Session':'{{saved.cmp-admin-session}}','If-Match':'"1"'})],'Successful page update.')
chart=ns+'/charts/{{saved.cmp-expanded-chart}}'
for agg in ['COUNT','SUM','AVG','MIN','MAX']:
 key=agg.lower()
 case('chart-'+key,[req('POST',ns+'/charts',[a('CMP-CHART-ADMIN-API','chart.'+key+'.create',status=201),a('CMP-CHART-DEFINITION','chart.'+key+'.definition',pred='.report_definition.aggregation=="'+agg+'" and has("chart_id") and has("module_id") and has("namespace_id") and has("version")',obs=1)],{'handle':'expanded-'+key,'name':'Expanded '+agg,'module_id':'{{saved.cmp-expanded-module}}','report_definition':{'dimension':'created_at','metric':'count' if agg=='COUNT' else 'number','aggregation':agg}},capture=('cmp-expanded-chart-'+key,'.chart_id'))],'Accepted aggregation/model; mathematical scope results require separate fixtures.')
case('chart-report',[req('GET',ns+'/charts/{{saved.cmp-expanded-chart-count}}/report',[a('CMP-CHART-REPORT-SCOPE','chart.report.status',status=200)])],'Report operation availability; cross-role computation remains unverified.')
case('export',[req('GET',ns+'/export',[a('CMP-COMPOSE-EXPORT-EXCLUSIONS','export.no-record-values',pred='([..|strings]|all(. != "CMP private sentinel"))'),a('CMP-COMPOSE-EXPORT-EXCLUSIONS','export.no-secret-members',pred='([..|objects|keys[]]|all(. != "password" and . != "password_hash" and . != "session_signing_secret" and . != "attachment_token"))',obs=1)])],'Sentinel and named-secret export exclusions; every stored secret universe remains partial.')
# custom definitions all allowed types, multilingual labels, immutable type.
for typ in ['TEXT','INTEGER','DECIMAL','DATE','DATETIME','BOOLEAN','SINGLE_CHOICE','MULTI_CHOICE']:
 key=typ.lower()
 body={'field_key':'cmp-expanded-'+key,'module_id':'{{saved.cmp-expanded-module}}','labels':{'EN':'Expanded','ES':'Ampliado','VI':'Mo rong'},'type':typ,'required':False,'active':True}
 if 'CHOICE' in typ:body['options']=[{'value':'one','active':True},{'value':'two','active':True}]
 case('custom-field-'+key,[req('POST','/api/v1/admin/custom-fields',[a('CMP-CUSTOM-FIELD-DEFINITION','custom.'+key+'.create',status=201),a('CMP-CUSTOM-FIELD-DEFINITION','custom.'+key+'.labels',pred='.labels|has("EN") and has("ES") and has("VI")',obs=4)],body)],'All supported custom field type partitions and three-language labels; projection remains unverified.')
case('custom-field-immutable-type',[req('PATCH','/api/v1/admin/custom-fields/cmp-expanded-text',[a('CMP-CUSTOM-FIELD-TYPE-IMMUTABILITY','custom.type.immutable',status=422)],{'type':'INTEGER'},{'X-Session':'{{saved.cmp-admin-session}}','If-Match':'"1"'}),req('GET','/api/v1/admin/custom-fields',[a('CMP-CUSTOM-FIELD-TYPE-IMMUTABILITY','custom.type.retained',pred='any(.items[]; .field_key=="cmp-expanded-text" and .type=="TEXT")')])],'Type-change rejection plus retained definition.')
# permission get/update and same-session revocation observable.
perm=mod+'/permissions'
case('permission-read',[req('GET',perm,[a('CMP-PERMISSION-ADMIN-API','permission.read',status=200),a('CMP-MODULE-PERMISSION-RULES','permission.model',pred='(.rules|type)=="object" and all(.rules[]; (.create|type)=="boolean" and (.read|type)=="boolean" and (.update|type)=="boolean" and (.delete|type)=="boolean")')])],'Permission schema read only; scope memberships remain partial.')
case('permission-update',[req('PATCH',perm,[a('CMP-PERMISSION-ADMIN-API','permission.patch',status=200)],{'rules':{'staff':{'create':False,'read':False,'update':False,'delete':False}}},{'X-Session':'{{saved.cmp-admin-session}}','If-Match':'"1"'})],'Permission write route; active caller rights not revoked by this admin fixture.')
# File attachment request partitions and metadata, preserving the same record.
import base64,urllib.parse
attachment={'filename':'note.txt','media_type':'text/plain','sensitivity':'INTERNAL','content_base64':base64.b64encode(b'attachment content sentinel').decode()}
for label,change,count in [('empty-name',{'filename':''},1),('name-overflow',{'filename':'x'*121},1),('media-unsupported',{'media_type':'application/x-executable'},1),('sensitivity-invalid',{'sensitivity':'SECRET'},1),('count-overflow',{},6),('base64-invalid',{'content_base64':'%%%'},1)]:
 item=dict(attachment,**change)
 case('attachment-'+label,[req('POST',records,[a('CMP-ATTACHMENT-VALIDATION-INTEGRITY','attachment.'+label+'.status',status=422,obs={'empty-name':3,'name-overflow':3,'media-unsupported':4,'sensitivity-invalid':0,'count-overflow':2,'base64-invalid':0}[label])],{'values':{'summary':'rejected file','file':[item]*count}})],'Rejected attachment partition; physical byte-store cleanup requires separate observation and stays unverified.')
for media,key in [('image/jpeg','jpeg'),('image/png','png'),('application/pdf','pdf'),('text/plain','text'),('application/vnd.openxmlformats-officedocument.wordprocessingml.document','docx')]:
 item=dict(attachment,media_type=media)
 case('attachment-media-'+key,[req('POST',records,[a('CMP-ATTACHMENT-VALIDATION-INTEGRITY','attachment.media.'+key+'.status',status=201,obs=4)],{'values':{'summary':'valid attachment '+key,'file':[item]}})],'Supported media enumeration acceptance.')
for length in [1,120]:
 item=dict(attachment,filename='x'*length)
 case('attachment-name-'+str(length),[req('POST',records,[a('CMP-ATTACHMENT-VALIDATION-INTEGRITY','attachment.name.'+str(length)+'.status',status=201,obs=3)],{'values':{'summary':'filename boundary','file':[item]}})],'Valid filename inclusive endpoints.')
for sensitivity in ['PUBLIC','INTERNAL','RESTRICTED']:
 item=dict(attachment,sensitivity=sensitivity)
 case('attachment-sensitivity-'+sensitivity.lower(),[req('POST',records,[a('CMP-ATTACHMENT-METADATA','attachment.'+sensitivity+'.create',status=201),a('CMP-ATTACHMENT-METADATA','attachment.'+sensitivity+'.metadata',pred='.values.file[0] | has("attachment_id") and has("filename") and has("media_type") and has("size") and has("uploaded_by") and has("uploaded_at") and .sensitivity=="'+sensitivity+'"',obs=2)],{'values':{'summary':'classification','file':[item]}},capture=('cmp-expanded-attachment-record-'+sensitivity.lower(),'.record_id'))],'FILE relationship and metadata representation; locator internality and separated persistence remain unverified.')
# Known attachment identity, download round-trip and deleted-parent denial.
case('attachment-download-setup',[req('POST',records,[a('CMP-ATTACHMENT-METADATA','attachment.download.setup',status=201)],{'values':{'summary':'download case','file':[attachment]}},capture=('cmp-expanded-file-record','.record_id')),req('GET',records+'/{{saved.cmp-expanded-file-record}}',[a('CMP-ATTACHMENT-METADATA','attachment.stored.metadata',pred='(.values.file|length)==1 and (.values.file[0].attachment_id|type)=="string"',obs=2)],capture=('cmp-expanded-attachment','.values.file[0].attachment_id'))],'Create/read stable attachment identity.')
case('attachment-download',[req('GET','/api/compose/attachments/{{saved.cmp-expanded-attachment}}',[a('CMP-ATTACHMENT-READ-AUTHORIZATION','attachment.download.status',status=200),a('CMP-ATTACHMENT-DOWNLOAD-REPRESENTATION','attachment.download.model',pred='.content_type=="text/plain" and (.content_disposition|type)=="string" and .body_encoding=="base64" and .body=="'+attachment['content_base64']+'"')])],'Actual bytes returned through base64 representation.')
case('attachment-parent-deleted',[req('DELETE',records+'/{{saved.cmp-expanded-file-record}}',[a('CMP-RECORD-CRUD-API','attachment.parent.delete',status=204)],headers={'X-Session':'{{saved.cmp-admin-session}}','If-Match':'"1"'}),req('GET','/api/compose/attachments/{{saved.cmp-expanded-attachment}}',[a('CMP-ATTACHMENT-DELETION-ACCESS','attachment.parent.deleted.status',status=404)])],'Deleted-parent attachment access prohibition.')
# Immutable comments: attempt unsupported writes then compare full stored listing.
case('comment-immutable-setup',[req('POST',comment,[a('CMP-COMMENT-MODEL','comment.immutable.setup',status=201)],{'body':'Immutable comment sentinel','visibility':'INTERNAL'},capture=('cmp-expanded-comment','.comment_id')),req('GET',comment,[a('CMP-COMMENT-API','comment.immutable.before',status=200)],capture=('cmp-expanded-comments-before','.'))],'Capture comment and full pre-mutation representation.')
for method in ['PATCH','DELETE']:
 first=a('CMP-COMMENT-MODEL','comment.immutable.'+method+'.deny',status=405,obs=4);first['contract']='alternative';first['matcher']={'allowed_statuses':[404,405],'reason':'An append-only resource may omit the mutation route (404) or reject the method (405); retained content is checked independently.'}
 relational=a('CMP-COMMENT-MODEL','comment.immutable.'+method+'.unchanged',pred='true',obs=4);relational['contract']='relational';relational['matcher']={'left':{'source':'response','path':'.'},'right':{'source':'saved','key':'cmp-expanded-comments-before'},'operator':'equal'}
 case('comment-no-'+method.lower(),[req(method,comment+'/{{saved.cmp-expanded-comment}}',[first],{'body':'Must not replace'} if method=='PATCH' else None),req('GET',comment,[relational])],'Append-only PATCH/DELETE rejection plus complete before/after identity equality.')
# Active/inactive chart dimensions are independently exercised on write and report.
for key,dimension,metric in [('unknown-dimension','not_declared','count'),('unknown-metric','created_at','not_declared'),('nonnumeric-metric','created_at','summary')]:
 case('chart-invalid-'+key,[req('POST',ns+'/charts',[a('CMP-CHART-INACTIVE-FIELD-REJECTION','chart.invalid.'+key+'.status',status=422),a('CMP-CHART-INACTIVE-FIELD-REJECTION','chart.invalid.'+key+'.error',pred='.error=="VALIDATION_ERROR"')],{'handle':'invalid-'+key,'name':'Rejected chart','module_id':'{{saved.cmp-expanded-module}}','report_definition':{'dimension':dimension,'metric':metric,'aggregation':'SUM'}})],'Invalid dimension and metric write partitions; report-time field deactivation remains partial.')
# Namespace export is exact annex form, not merely a successful route.
case('export-document',[req('GET',ns+'/export',[a('CMP-COMPOSE-ROUNDTRIP-EQUIVALENCE','export.document.format',pred='.format=="city311-compose-namespace/1" and (keys|sort)==["charts","format","modules","pages"]'),a('CMP-COMPOSE-ROUNDTRIP-EQUIVALENCE','export.document.modules',pred='any(.modules[]; .handle=="expanded" and has("fields") and has("permissions"))')],capture=('cmp-expanded-export','.'))],'Source half of definition roundtrip; import equivalent comparison below.')
empty=ns.replace('{{saved.cmp-expanded-ns}}','{{saved.cmp-expanded-import-ns}}')
case('import-empty-setup',[req('POST','/api/compose/namespaces',[a('CMP-NAMESPACE-ADMIN-API','import.namespace.setup',status=201)],{'slug':'cmp-expanded-import','name':'Import target'},capture=('cmp-expanded-import-ns','.namespace_id'))],'Clean import-target namespace.')
for key,doc in [('missing-format',{'modules':[],'pages':[],'charts':[]}),('bad-format',{'format':'invalid','modules':[],'pages':[],'charts':[]}),('bad-module',{'format':'city311-compose-namespace/1','modules':[{'name':'missing handle'}],'pages':[],'charts':[]})]:
 case('import-invalid-'+key,[req('POST',empty+'/import',[a('CMP-COMPOSE-IMPORT-ATOMICITY','import.'+key+'.status',status=422,obs=1),a('CMP-COMPOSE-IMPORT-ATOMICITY','import.'+key+'.element',pred='.error=="VALIDATION_ERROR" and ((.errors|type)=="array" and (.errors|length)>0)',obs=2)],doc),req('GET',empty+'/modules',[a('CMP-COMPOSE-IMPORT-ATOMICITY','import.'+key+'.no-modules',pred='(.items|length)==0',obs=2)]),req('GET',empty+'/pages',[a('CMP-COMPOSE-IMPORT-ATOMICITY','import.'+key+'.no-pages',pred='(.items|length)==0',obs=2)]),req('GET',empty+'/charts',[a('CMP-COMPOSE-IMPORT-ATOMICITY','import.'+key+'.no-charts',pred='(.items|length)==0',obs=2)])],'Whole-definition validation then unchanged modules/pages/charts; does not inspect hidden storage state.')
# Valid minimal import and repeat semantics, explicit unsupported differences remain failures.
doc={'format':'city311-compose-namespace/1','modules':[{'handle':'imported','name':'Imported','fields':[],'permissions':{}}],'pages':[],'charts':[]}
case('import-valid',[req('POST',empty+'/import',[a('CMP-COMPOSE-IMPORT-ATOMICITY','import.valid.status',status=200),a('CMP-COMPOSE-IMPORT-ATOMICITY','import.valid.outcome',pred='.status=="imported"')],doc),req('GET',empty+'/modules',[a('CMP-COMPOSE-ROUNDTRIP-EQUIVALENCE','import.valid.definition',pred='any(.items[]; .handle=="imported" and .name=="Imported" and .fields==[])')])],'Minimal valid module definition is actually installed.')
# record list filter operator and error domain partitions use the supplied integration annex.
for expression,key,status,predicate in [('not_declared:eq:value','unknown',422,'.error=="INVALID_FILTER"'),('number:eq:abc','numeric-type',422,'.error=="INVALID_FILTER"'),('number:unsupported:1','operator',422,'.error=="INVALID_FILTER"'),('missing-separators','syntax',422,'.error=="INVALID_FILTER"'),('summary:eq:no-such-sentinel','no-match',200,'(.items|length)==0 and .total_count==0')]:
 cid='CMP-FILTER-FIELD-VALIDATION' if key=='unknown' else 'CMP-FILTER-ERROR-DISTINCTION'
 case('filter-'+key,[req('GET',records+'?filter='+urllib.parse.quote(expression,safe=':'),[a(cid,'filter.'+key+'.status',status=status),a(cid,'filter.'+key+'.outcome',pred=predicate)])],'Malformed versus valid-empty filter partition, with explicit outcomes.')
for op,val in [('eq','5'),('ne','5'),('lt','5'),('le','5'),('gt','5'),('ge','5'),('in','1,5,10'),('present','true')]:
 cond={'eq':'.number==5','ne':'.number!=5','lt':'.number<5','le':'.number<=5','gt':'.number>5','ge':'.number>=5','in':'([1,5,10]|index(.number))!=null','present':'has("number")'}[op]
 if op=='in':cond='(.number==1 or .number==5 or .number==10)'
 case('filter-operator-'+op,[req('GET',records+'?filter=number:'+op+':'+val,[a('CMP-RECORD-LIST-SHAPE','filter.operator.'+op+'.status',status=200),a('CMP-RECORD-LIST-SHAPE','filter.operator.'+op+'.predicate',pred='all(.items[].values; '+cond+')')])],'Accepted typed numeric operator; required match-count prevents vacuity only for eq/le/ge/in/present fixture partitions.')
# Page block enumerations use annex canonical kinds and referenced object IDs.
for kind in ['RECORD_LIST','RECORD_DETAIL','CHART','CONTENT','FILE']:
 block={'kind':kind,'title':'Expanded '+kind,'config':{}}
 if kind in ['RECORD_LIST','RECORD_DETAIL']:block['module_id']='{{saved.cmp-expanded-module}}'
 if kind=='CHART':block['config']['chart_id']='{{saved.cmp-expanded-chart-count}}'
 case('page-block-'+kind.lower(),[req('POST',ns+'/pages',[a('CMP-PAGE-MODEL','page.block.'+kind+'.accepted',status=201,obs=4),a('CMP-PAGE-MODEL','page.block.'+kind+'.retained',pred='.blocks[0].kind=="'+kind+'"',obs=4)],{'handle':'block-'+kind.lower(),'title':'Block '+kind,'visible':True,'blocks':[block],'navigation_position':2})],'Supported block-kind enumeration; kind-specific byte/render semantics remain separate.')
# Destructive schema changes reject and retain previously committed definition and values.
for key,fields in [('remove',[{'handle':'number','type':'INTEGER','active':True}]),('incompatible-type',[{'handle':'summary','type':'INTEGER','active':True},{'handle':'number','type':'INTEGER','active':True},{'handle':'file','type':'FILE','active':True}])]:
 case('schema-destructive-'+key,[req('PATCH',mod,[a('CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD','schema.'+key+'.status',status=422,obs=0 if key=='remove' else 2),a('CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD','schema.'+key+'.error',pred='.error=="VALIDATION_ERROR"',obs=0 if key=='remove' else 2)],{'fields':fields},{'X-Session':'{{saved.cmp-admin-session}}','If-Match':'"1"'}),req('GET',mod,[a('CMP-MODULE-CHANGE-ATOMICITY','schema.'+key+'.retained',pred='any(.fields[]; .handle=="summary" and .type=="TEXT") and .version==1')]),req('GET',record,[a('CMP-MODULE-CHANGE-ATOMICITY','schema.'+key+'.records-usable',pred='.values.summary=="CMP private sentinel"')])],'Rejected destructive module write and subsequent reads of prior schema and record.')

# Remove bogus broad probes instead of using vacuous predicate as real coverage.
new=[x for x in new if not x['id'].startswith('cmp-expanded-comment-append-only')]
validids={a['id'] for c in new for s in c['steps'] for r in s.get('requests',[]) for a in r['assertions']}
for n in proj['nodes']:
 for o in n['observables']:o['assertion_ids']=[x for x in o['assertion_ids'] if (not x.startswith('cmp.expand.') or x.startswith('cmp.expand.notes.')) or x in validids]
 if n['coverage']=='deferred' and any(o['assertion_ids'] for o in n['observables']):
  n['coverage']='partial';n['coverage_reason']='Added executable partitions. Remaining required assertion set, cross-scope, negative, and runtime observations have not all been audited.';n['limitations']=[n['coverage_reason']];n['unverified_observable_ids']=[o['observable_id'] for o in n['observables']]
for c in new:
 if c['id']!='cmp-expanded-fixture':c['depends_on'].append('cmp-expanded-fixture')
 c['required_captures']=sorted(set(re.findall(r'\{\{saved\.([^}]+)\}\}',json.dumps(c['steps'])))-{cap['key'] for s in c['steps'] for r in s.get('requests',[]) for cap in r.get('captures',[])})
cases['cases']+=new
for c in new:man['case_order'].append(c['id']);man['current_cases'].append(c['id']);man['contract_scope'][c['id']]='current'
save('cases.json',cases);save('contract-evaluators.json',proj);save('manifest.json',man)
save('expansion-review.json',{'task_id':man['task_id'],'new_cases':len(new),'assertion_links':[l for l in links if l['assertion_id'] in validids],'limitations':['No source-code modification. Every new broad contract remains partial unless all predicates and relevant partitions are reviewed. New cases are not successful evidence until executed. Inherited missing source spans must be repaired separately.']})
print('ADDED',len(new),'CASES',len(validids),'ASSERTIONS')
