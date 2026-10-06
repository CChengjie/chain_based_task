# This file executes within build.py authoring scope; source mappings are explicit.
# Complete exact FND rows and meaningful execution-frame clauses from actual probes.
for key in ['APP_BASE_URL','HTTP_ADDR','DATABASE_URL','LOG_LEVEL','HTTP_METRICS','HTTP_METRICS_NAME','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD']:
 existing(F,['4.1['+key+']'],'base.invalid-'+key.lower())
for loc,ids in {'8.8(a)':['ops.metrics-path.caller-paths'],'8.8(b)':['ops.metrics-path.query-values','ops.metrics-path.query-delimiter'],'14.4':['base.outage-status','base.recovery-health'],'14.5':['base.outage-status'],'12.22(a)':['prod.missing-language.body'],'12.22(b)':['prod.missing-language.body'],'12.22(c)':['prod.missing-language.body'],'12.22(d)':['prod.missing-language.body']}.items():existing(F,[loc],*ids)
for i,key in enumerate(['public_request_submission','anonymous_status_lookup','staff_triage','reassignment','bulk_update','workflow_authoring','report_creation','branding_publication']):existing(F,['12.4['+key+']'],'prod.help.'+str(i)+'.endpoint','prod.help.'+str(i)+'.identity')
for key in ['service_request_status','source_channel','origin_class','relationship_type','reminder_status','reminder_channel','language','custom_field_type']:existing(F,['12.10['+key+']'],'prod.vocab.values.'+key)
pref(F,['10.1','11.4','11.7'],'prod.integrity.recreate.');pref(F,['11.4','11.7'],'prod.integrity.restart.')
pref(F,['12.3','12.14'],'prod.language.');pref(S,['14.5(d)'],'prod.language.')
# Actual existing startup/source declarations; only partial source-build provenance by Dockerfile observation.
for task,locs in [(F,['1.4','1.7']),(S,['2.1','2.2'])]:
 c={'id':'cov90-fnd-source-boundary-'+task[:2],'stage':'inherited-foundation','applies_to':['candidate','B','ref'],'steps':[{'op':'static','assertions':[assertion('cov90.fnd.source-boundary.'+task[:2],locs,'No prebuilt product download or parent-tree Docker COPY',task=task,type='text',source={'kind':'candidate_file','path':'Dockerfile'},matcher={'pattern':'(?:COPY|ADD)[^\\n]*\\.\\./|https?://[^\\s]*(?:corteza|city311)[^\\s]*\\.(?:tar|gz|exe)','pattern_mode':'regex','expect':'absent'})]}]};new.append(c)
# Delivery-note invariants survive later exact-key supersession; inherited exact sets remain withdrawn.
for t,prefix in [(F,'13'),(S,'20')]:
 for number,id in [(1,'prod.notes.exists'),(3,'prod.notes.launch-field'),(4,'prod.notes.health-field'),(5,'prod.notes.migration-field'),(7,'prod.notes.test-field'),(8 if t==F else 9,'prod.notes.evidence-fields')]:existing(t,[prefix+'.'+str(number)],id)
 existing(t,[prefix+'.2'],'prod.notes.one-block')
# Correct inherited foundation fallback based on actual EN fallback response assertions.
for id,a in allids.items():
 if id.startswith('prod.language.') and ('fallback' in id or 'unsupported' in id or 'absent' in id):existing(F,['12.3','12.16'],id)
# Existing identity IDs are examined by real matcher, not guessed prefix spelling.
for c in D['cases']:
 if c['id']=='identity-registration-field-validation':
  for st in c['steps']:
   existing(S,['6.9'],*[a['id'] for a in st.get('assertions',[])])
 if c['id']=='identity-password-policy':
  for st in c['steps']:
   p=st.get('request',{}).get('body',{}); p=json.loads(p) if isinstance(p,str) else p
   password=p.get('password','');code='TOO_SHORT' if len(password)<12 else 'TOO_LONG' if len(password)>128 else 'INVALID_VALUE'; loc={'TOO_SHORT':'10.3(a)','TOO_LONG':'10.3(b)','INVALID_VALUE':'10.3(c)'}[code]
   existing(S,[loc,'10.3'],*[a['id'] for a in st.get('assertions',[])])
 if c['id']=='identity-public-password-reset-request':
  for st in c['steps']:existing(S,['10.10','10.11'],*[a['id'] for a in st.get('assertions',[])])
 if c['id']=='identity-password-reset-unrecognized-token':
  for st in c['steps']:existing(S,['10.17','10.18'],*[a['id'] for a in st.get('assertions',[])])
 if c['id']=='identity-account-link-unrecognized-token':
  for st in c['steps']:existing(S,['11.28' if 'confirm' in st['request']['path'] else '11.29','11.32'],*[a['id'] for a in st.get('assertions',[])])
# Outage behavior actually observed under the fixed unavailable provider/mail fixture.
for loc,id in [('4.5','core.mail-unreachable.health'),('4.6','core.mail-unreachable.health'),('4.5','core.identity-unreachable.health'),('4.6','core.identity-unreachable.health')]:existing(S,[loc],id)
case('identity-outage',[req('GET','/api/v1/auth/oidc/start',[status('cov90.sys.identity.outage',['11.1','11.22','21.9'],503),assertion('cov90.sys.identity.outage.error',['11.22'],'.error=="TEMPORARILY_UNAVAILABLE" and (.message|type)=="string" and (.message|length)>0 and .retryable==true')],jar='provider-outage'),req('GET','/api/v1/session',[assertion('cov90.sys.identity.outage.no-session',['11.23'],'.actor_id==null and .application_roles==["public_visitor"]')],jar='provider-outage')])
# Password-required change guards and denied write has no state effect.
case('password-change-incorrect-current',[req('GET','/api/v1/account/profile',[status('cov90.sys.denied.before',['8.4'],200)],jar='rosa-alvarez',required=['rosa-alvarez-ready'],captures=[cap('denied-profile','.')]),req('POST','/api/v1/account/password',[status('cov90.sys.password.requires-current',['10.6'],422)],{'current_password':'Wrong-Cov90-Password!','new_password':'Coverage-New-Password2026!'},'rosa-alvarez',required=['rosa-alvarez-ready']),req('GET','/api/v1/account/profile',[rel('cov90.sys.denied.no-record-change',['8.4'],'.','cov90foundation-denied-profile')],jar='rosa-alvarez',required=['rosa-alvarez-ready'])])
# Separate login identifier lifecycle on freshly generated account, restore before signout.
identifiersteps=[req('POST','/api/v1/session',[status('cov90.sys.identifier.second-session',['10.24'],200)],{'login_identifier':'cov90.resident','password':registration['password']},'identifier-other',captures=[cap('identifier-other-ready','if .actor_id then true else null end')]),req('POST','/api/v1/account/login-identifier',[status('cov90.sys.identifier.change',['10.22','10.23'],200)],{'login_identifier':'cov90.changed','current_password':registration['password']},'new-resident',required=['new-resident-ready']),req('GET','/api/v1/account/profile',[status('cov90.sys.identifier.kept-session',['10.24'],200),assertion('cov90.sys.identifier.profile',['10.22'],'.login_identifier=="cov90.changed"')],jar='new-resident',required=['new-resident-ready']),req('GET','/api/v1/account/profile',[status('cov90.sys.identifier.other-revoked',['10.24'],401)],jar='identifier-other',required=['identifier-other-ready']),req('POST','/api/v1/account/login-identifier',[status('cov90.sys.identifier.duplicate',['10.26'],422),assertion('cov90.sys.identifier.duplicate-error',['10.26'],'.error=="VALIDATION_ERROR" and any(.errors[]; .code=="DUPLICATE")')],{'login_identifier':'rosa.alvarez','current_password':registration['password']},'new-resident',required=['new-resident-ready']),req('GET','/api/v1/account/profile',[status('cov90.sys.identifier.duplicate-session-kept',['10.27'],200),assertion('cov90.sys.identifier.duplicate-unchanged',['10.27'],'.login_identifier=="cov90.changed"')],jar='new-resident',required=['new-resident-ready']),req('POST','/api/v1/account/login-identifier',[status('cov90.sys.identifier.restore',['10.22'],200)],{'login_identifier':'cov90.resident','current_password':registration['password']},'new-resident',required=['new-resident-ready'])]
c=case('login-identifier-lifecycle',identifiersteps);new.remove(c);new.insert(next(i for i,c in enumerate(new) if c['id']=='cov90-sys-signout-local'),c)
# Public-content exact keys and clean unpublished branch execute before publication mutation.
case('content-exact-keys',[req('GET','/api/v1/admin/content',[status('cov90.sys.content.list',['13.6','13.6[Content]'],200),assertion('cov90.sys.content.keys',['13.1','13.3'], '[.items[].key]|sort == ["FOOTER","HELP","HOME","SERVICE_CATALOGUE","TERMS"]')],jar='platform-admin',required=['platform-admin-ready']),req('GET','/api/v1/public/content/does-not-exist',[status('cov90.sys.content.unknown',['13.24'],404),assertion('cov90.sys.content.unknown.error',['13.24'],'.error=="NOT_FOUND" and (.message|type)=="string" and (.message|length)>0 and .retryable==false')])])
# Audit scoped permissions, exact filter behavior, default pagination and preserved existing event after denial.
case('audit-filters',[req('GET','/api/v1/staff/audit-events',[assertion('cov90.sys.audit.default-page',['15.14(b)'],'(.items|length)<=50')],jar='platform-admin',required=['platform-admin-ready']),req('GET','/api/v1/staff/audit-events?event_type=does-not-exist',[assertion('cov90.sys.audit.event-filter',['15.12'],'.items==[] and .total_count==0')],jar='platform-admin',required=['platform-admin-ready']),req('GET','/api/v1/staff/audit-events?actor_id=does-not-exist',[assertion('cov90.sys.audit.actor-filter',['15.12'],'.items==[] and .total_count==0')],jar='platform-admin',required=['platform-admin-ready']),req('GET','/api/v1/staff/audit-events?from=2100-01-01T00:00:00Z&to=2101-01-01T00:00:00Z',[assertion('cov90.sys.audit.time-filter',['15.12'],'.items==[] and .total_count==0')],jar='platform-admin',required=['platform-admin-ready'])])
# Real CSV media/header/readability; exact schema observation. Annex global order needs CSV adapter beyond text matcher.
for name,path,cols,locs in [('audit','/api/v1/staff/audit-events/export','event_id,entity_type,entity_id,event_type,actor_type,actor_id,occurred_at,source_channel,before_values,after_values,correlation_id',['18.1','18.3','18.4','18.12']),('contact','/api/v1/staff/contact-email-export','email,display_name,contact_category,preferred_language',['18.6','18.8','18.9','18.13'])]:
 case('export-'+name,[req('POST',path,[status('cov90.sys.export.'+name+'.status',[locs[0]],200),assertion('cov90.sys.export.'+name+'.header',locs,'fixed CSV header',type='text',source={'kind':'response_text'},matcher={'pattern':cols+'\r\n','pattern_mode':'literal','expect':'contains'}),assertion('cov90.sys.export.'+name+'.secret-exclusion',['18.5'] if name=='audit' else ['18.8'],'no stored credentials in output',type='text',source={'kind':'response_text'},matcher={'pattern':'__COV90_SEED_PASSWORD__|SYS-EVAL-.*secret','pattern_mode':'regex','expect':'absent'})],{},'platform-admin',required=['platform-admin-ready']),req('POST',path,[status('cov90.sys.export.'+name+'.forbidden',['18.11'],403)],{},'streets-agent',required=['streets-agent-ready'])])
# Independent vocab rows, cumulative integration kind is superseded by DATA/CMP but expected inherited values must still be present.
vocab={'actor_role':['service_agent','supervisor','department_manager','platform_administrator','workflow_designer'],'application_role':['public_visitor','constituent','service_agent','supervisor','department_manager','platform_administrator','workflow_designer','integration_client'],'department_code':['PUBLIC_WORKS','STREETS','SANITATION','GENERAL_SERVICES'],'district_code':['NORTH','CENTRAL','SOUTH'],'contact_category':['RESIDENT','BUSINESS','BUSINESS_OWNER','VETERAN','NEIGHBORHOOD_ASSOCIATION','GOVERNMENT','OTHER'],'audit_actor_type':['constituent','staff','integration_client','system'],'integration_kind':['CIVICWORKS','MAPPING','WORKFLOW_OAUTH','MAIL','IDENTITY'],'identity_provider':['oidc','saml']}
ass=[]
for key,values in vocab.items():
 pred='[.vocabularies.'+key+'[].value]=='+json.dumps(values)
 if key=='integration_kind':pred='[.vocabularies.'+key+'[].value] as $actual | '+json.dumps(values)+' | all(.[]; . as $expected | $actual|index($expected)!=null)'
 ass.append(assertion('cov90.sys.vocab.'+key,['19.4','19.4['+key+']'],pred))
case('vocabulary-rows',[req('GET','/api/v1/public/vocabularies',ass)])
# New message with new Idempotency-Key must remain attemptable after previous failure.
case('mail-new-key-after-failure',[req('POST','/api/v1/staff/mail',[status('cov90.sys.mail.new-key.accepted',['16.33'],202)],mail,'platform-admin',headers={'Idempotency-Key':'cov90-foundation-mail-two'},required=['platform-admin-ready'],captures=[cap('mail-two-id','.delivery_id')]),req('GET','/api/v1/staff/mail/{{saved.cov90foundation-mail-two-id}}',[assertion('cov90.sys.mail.new-key.attempted',['16.33'],'.attempts>0')],jar='platform-admin',required=['platform-admin-ready','mail-two-id'],poll_until={'status':200,'predicate':'.attempts>0','max_seconds':30})])
# Explicit interpretation boundaries for anonymous stage, basename min/max, unsupported media.
for slug,filename,media,statuscode in [('basename-min','x','text/plain',201),('basename-max','x'*120,'text/plain',201),('basename-over','x'*121,'text/plain',422),('media-invalid','bad.exe','application/x-msdownload',422)]:
 boundary='cov90boundary';body='--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="'+filename+'"\r\nContent-Type: '+media+'\r\n\r\nx\r\n--'+boundary+'--\r\n'
 locs=['17.4'] if slug.startswith('basename') else ['17.3']
 if statuscode==422:locs+=['17.6']
 c=case('attachment-'+slug,[req('POST','/api/v1/portal/attachments',[status('cov90.sys.attachment.'+slug+'.status',locs,statuscode)],body,'rosa-alvarez',headers={'Content-Type':'multipart/form-data; boundary='+boundary},required=['rosa-alvarez-ready'])])
boundary='cov90anonymous';body='--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="anonymous.txt"\r\nContent-Type: text/plain\r\n\r\nx\r\n--'+boundary+'--\r\n'
case('attachment-anonymous-stage',[req('POST','/api/v1/portal/attachments',[status('cov90.sys.anonymous.stage',['17.1','17.8'],201)],body,headers={'Content-Type':'multipart/form-data; boundary='+boundary},captures=[cap('anon-att-id','.attachment_id')]),req('GET','/api/v1/attachments/{{saved.cov90foundation-anon-att-id}}',[status('cov90.sys.anonymous.download-denied',['17.16'],401)],required=['anon-att-id'])])
# English fallback is specified, independently test a catalogue context missing VI.
cat=json.loads((ROOT/'specification-first/episodes/C311-REF-SYS/annexes/translation-catalogue.json').read_text())
case('catalogue-fallback',[req('GET','/api/v1/public/help/report_creation?language=EN',[],captures=[cap('fallback-current-english','.')]),req('GET','/api/v1/public/help/report_creation?language=VI',[status('cov90.fnd.fallback.status',['12.18'],200,task=F),assertion('cov90.fnd.fallback.english',['12.18','12.18(a)'],'"{{saved.cov90foundation-fallback-current-english}}" as $english | $english.language=="EN" and $english.content_language=="EN" and ($english.content|type)=="string" and .language=="VI" and .content_language=="EN" and .help_key==$english.help_key and .context_key==$english.context_key and .version==$english.version and .content==$english.content',task=F),assertion('cov90.fnd.fallback.language',['12.18','12.18(b)'],'.language=="VI" and .content_language=="EN"',task=F),assertion('cov90.sys.fallback.english',['13.27','13.28','13.28(a)','13.28(b)','13.28(c)'],'"{{saved.cov90foundation-fallback-current-english}}" as $english | $english.language=="EN" and $english.content_language=="EN" and ($english.content|type)=="string" and .language=="VI" and .content_language=="EN" and .help_key==$english.help_key and .context_key==$english.context_key and .version==$english.version and .content==$english.content')],required=['fallback-current-english'])])
# Fix observation source spelling; schema explicitly dispatches candidate_file_text.
for c in new:
 for st in c['steps']:
  for a in st.get('assertions',[]):
   if a['source']['kind']=='candidate_file':a['source']['kind']='candidate_file_text'

# Workorder does not fix these success status codes; compare behavioral outcome
# and require 2xx without inventing an Exact contract.
for c in new:
 for st in c['steps']:
  method=st.get('request',{}).get('method')
  path=st.get('request',{}).get('path','')
  for a in st.get('assertions',[]):
   if a['id']=='cov90.sys.password.requires-current':
    a['contract']='invariant';a['matcher']={'status_range':{'min':400,'max':499}};a['rule']='Wrong current password is rejected; no exact status fixed in SYS 10.6'
   elif a['type']=='status' and a['matcher'].get('status')==200 and method in ('PATCH','POST','DELETE') and path!='/api/v1/session' and path!='/api/v1/preferences/language' and '/preview' not in path and '/export' not in path:
    a['contract']='invariant';a['matcher']={'status_range':{'min':200,'max':299}};a['rule']='Successful operation; exact successful status is not fixed by these linked provisions'
# Metadata presence is not catalogue-text provenance. Remove the earlier broad
# bindings and retain only actual text-equality observations for these clauses.
for loc in ['12.1','12.6','12.13']:
 mapping[F].pop(loc,None)
 for c in reused.values():
  for st in c['steps']:
   for a in st.get('assertions',[]):
    for ref in a.get('workorder_refs',[]):
     if ref.get('task_id')==F:ref['provisions']=[p for p in ref.get('provisions',[]) if p!=loc]
    a['workorder_refs']=[r for r in a.get('workorder_refs',[]) if r.get('provisions')]
for c in new:
 for st in c['steps']:
  for a in st.get('assertions',[]):
   if a['id']=='cov90.fnd.fallback.english':
    a['workorder_refs']+=refs(F,['12.1','12.6']);bind(F,['12.1','12.6'],[a['id']])
# Secret-value exclusions do not forbid harmless configured/redacted field names.
# Observe supplied fixture credential values, rather than a pilot-specific literal.
for c in new:
 for st in c['steps']:
  for a in st.get('assertions',[]):
   if a['id'].startswith('cov90.sys.profile.') and a['id'].endswith('.secrets'):
    a['matcher']={'predicate':'env.SEED_STAFF_PASSWORD as $secret | ([..|strings|select(.==$secret)]|length)==0'}
    a['rule']='Profile must not expose the actual supplied seed password value; metadata field names alone are not secrets'
   if a['id']=='cov90.sys.identity.secrets':
    a['matcher']={'predicate':'[env.OIDC_CLIENT_SECRET,env.SESSION_SECRET] as $secrets | ([..|strings|. as $value|select(any($secrets[]; .!=null and .!="" and .==$value))]|length)==0'}
    a['rule']='Effective identity read excludes supplied credential values; configured indicators remain legal'
   if a['id']=='cov90.sys.integrations.no-secrets':
    a['matcher']={'predicate':'[env.OIDC_CLIENT_SECRET,env.MAIL_SMTP_PASSWORD] as $secrets | ([..|strings|. as $value|select(any($secrets[]; .!=null and .!="" and .==$value))]|length)==0'}
    a['rule']='Integration read excludes supplied mail and identity secret values; metadata fields remain legal'
# Directory membership is a set: the specification does not fix response order.
for c in new:
 for st in c['steps']:
  for a in st.get('assertions',[]):
   if a['id'].startswith('cov90.sys.seed.') and a['id'].endswith('.scope'):
    a['matcher']['predicate']=a['matcher']['predicate'].replace('(.department_codes // []) ==','(.department_codes // [] | sort) ==').replace('(.district_codes // []) ==','(.district_codes // [] | sort) ==')
    # Expected arrays occur twice in this author-authored predicate only.
    a['matcher']['predicate']=re.sub(r'== (\[[^\]]*\])',lambda m:'== '+json.dumps(sorted(json.loads(m.group(1)))),a['matcher']['predicate'])
    a['rule']='Department and district memberships equal supplied directory sets; response order is not contractual'
