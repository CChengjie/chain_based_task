#!/usr/bin/env python3
"""Reviewed WEB obligation cases; selectors are observation bindings, never specification."""
import json
from pathlib import Path
OUT=Path(__file__).parent
TASK='08_WEB-CUMULATIVE'
cases=[];links=[]
def ui(slug,locs,check,params=None,contract='invariant',fixture=None):
    cid='late-web-'+slug;aid='late.web.'+slug
    a={'id':aid,'type':'json','contract':contract,'hard':False,'source':{'kind':'response_json'},'matcher':{'predicate':'.assertions['+json.dumps(aid)+'].status == "PASS"'},'rule':check+'; '+json.dumps(params or {},ensure_ascii=False),'workorder_refs':[{'task_id':TASK,'artifact':'R/work-order.md','provisions':locs}]}
    if contract=='relational':a['matcher']={'operator':'equal','left':{'kind':'response','path':'.assertions['+json.dumps(aid)+'].status'},'right':{'kind':'literal','value':'PASS'}}
    st={'op':'browser','adapter':'runtime/late/web/browser_adapter.mjs','scenario':check,'params':params or {},'assertions':[a]}
    c={'id':cid,'stage':'web-contract','applies_to':['candidate','B','ref'],'steps':[st],'depends_on':[],'fixture_ids':([fixture] if fixture else []),'mutates':[],'restores':[],'budget_seconds':60,'coverage_scope':'partial','limitations':['Finite journey/viewport observations; no complete semantic closure or universal accessibility certification.'],'supplement':'docs/evaluation-supplements/WEB-EVAL-001.md'}
    cases.append(c)
    for loc in locs: links.append({'source_task':TASK,'locator':loc,'case_id':cid,'assertion_id':aid})
def http(slug,locs,path,pred,method='GET',body=None,contract='invariant'):
    cid='late-web-'+slug;aid='late.web.'+slug
    r={'method':method,'path':path}
    if body is not None:r.update(body=json.dumps(body),headers={'Content-Type':'application/json'})
    a={'id':aid,'type':'json','contract':contract,'hard':False,'source':{'kind':'json_response'},'matcher':{'predicate':pred},'rule':pred,'workorder_refs':[{'task_id':TASK,'artifact':'R/work-order.md','provisions':locs}]}
    cases.append({'id':cid,'stage':'web-contract','applies_to':['candidate','B','ref'],'steps':[{'op':'request','request':r,'assertions':[a]}],'depends_on':[],'fixture_ids':[],'coverage_scope':'partial','supplement':'docs/evaluation-supplements/WEB-EVAL-001.md'})
    for loc in locs:links.append({'source_task':TASK,'locator':loc,'case_id':cid,'assertion_id':aid})
ui('shell',['3.1','3.4','10.2'],'shell')
for cls,widths in [('Mobile',[360,767]),('Tablet',[768,1023]),('Desktop',[1024,1920])]:
 for w in widths:ui('viewport-'+str(w),['3.2','3.3','3.3['+cls+']'],'responsive',{'width':w})
for family,engine in [('Microsoft Edge on Windows 10 or later','edge'),('Google Chrome on Windows 10 or later','chrome'),('Firefox on Windows 10 or macOS 13 or later','firefox'),('Safari on macOS 13 or later','safari'),('Safari on iOS or iPadOS','ios-safari'),('Chrome on Android','android-chrome')]:
 ui('client-'+engine,['3.6','3.6['+family+']','3.7'],'browser_family',{'family':engine},contract='relational',fixture='web-real-client-'+engine)
ui('server-configuration',['3.5'],'server_configuration',fixture='web-server-configuration')
for item in ['Home','Service Catalogue','Submit a request','Check request status','Help','language selection','Sign in','Register','Forgot password','Reset password','Account','My requests']:ui('public-nav-'+item.lower().replace(' ','-'),['4.1'],'navigation',{'name':item,'role':'public'})
for item in ['Requests','Constituents','Workflows','Reports','Administration']:ui('staff-nav-'+item.lower(),['4.2'],'navigation',{'name':item,'role':'staff'},fixture='web-staff-account')
for outcome,loc in [('session','4.3'),('route','4.4'),('state','4.5')]:ui('refresh-'+outcome,[loc],'refresh',{'outcome':outcome},contract='relational',fixture='web-authorised-saved-route')
for outcome,loc in [('warn','4.6'),('cancel','4.7'),('confirm','4.8')]:ui('unsaved-'+outcome,[loc],'unsaved',{'outcome':outcome},contract='relational',fixture='web-editable-record')
for outcome,loc in [('denied','4.9'),('deleted','4.10')]:ui('route-'+outcome,[loc],'route_outcome',{'outcome':outcome},fixture='web-'+outcome+'-route')
for role,loc,providers in [('staff','5.1',['OIDC','SAML']),('constituent','5.2',['OIDC','Sign in','Register','Forgot password','Reset password'])]:
 for provider in providers:ui('provider-'+role+'-'+provider.lower().replace(' ','-'),[loc],'login_providers',{'role':role,'provider':provider})
ui('idp-failure',['5.3'],'idp_failure',fixture='web-idp-failure')
for lang in ['en','es','vi']:ui('language-'+lang,['5.4'],'language',{'outcome':'select','language':lang})
for outcome,loc in [('default','5.5'),('before-login','5.6'),('after-login','5.7'),('session','5.8'),('account','5.9'),('preserve','5.10'),('fallback','5.11')]:ui('language-'+outcome,[loc],'language',{'outcome':outcome,'language':'vi'},contract='relational' if outcome in ['session','account','preserve'] else 'invariant',fixture='web-language-'+outcome if outcome in ['after-login','account','preserve','fallback'] else None)
for name,loc in [('workflow definitions','6.1'),('execution history','6.1'),('report catalogue','6.2'),('report builder','6.2')]:ui('view-'+name.replace(' ','-'),[loc],'platform',{'name':name,'role':'staff'},fixture='web-staff-account')
for name in ['branding','content','help','category','custom-field','identity','integration']:ui('admin-'+name,['6.3'],'platform',{'name':name,'role':'admin'},fixture='web-admin-account')
for outcome,loc in [('retain','6.4'),('focus','6.5')]:ui('help-'+outcome,[loc],'help',{'outcome':outcome},contract='relational',fixture='web-contextual-help')
ui('unavailable',['6.6'],'unavailable',fixture='web-unavailable-operation')
for field in ['organisation name','logo','favicon','portal wallpaper','login header','public header text','public footer text','primary colour','accent colour','font family']:ui('branding-'+field.replace(' ','-'),['7.1'],'branding_field',{'field':field},fixture='web-admin-account')
for font in ['System Sans','Inter','Source Sans 3']:ui('font-'+font.lower().replace(' ','-'),['7.2'],'font_catalogue',{'font':font})
for outcome,loc in [('preview','7.3(a)'),('publication','7.3(b)'),('history','7.3(c)'),('rollback','7.3(d)')]:ui('brand-'+outcome,['7.3',loc],'publication',{'kind':'branding','outcome':outcome},contract='relational',fixture='web-branding-editor')
for w in [360,768,1024]:ui('brand-preview-'+str(w),['7.4'],'brand_preview',{'width':w},fixture='web-branding-editor')
ui('logo-alt',['7.5'],'logo_alt',fixture='web-published-logo')
ui('brand-contrast',['7.6'],'contrast')
for name in ['Home','Service Catalogue','Help','Footer','Terms']:ui('content-'+name.lower().replace(' ','-'),['7.7'],'content',{'name':name},fixture='web-admin-account')
for outcome,loc in [('draft','7.8(a)'),('preview','7.8(b)'),('publication','7.8(c)'),('history','7.8(d)'),('rollback','7.8(e)'),('selected','7.8(f)')]:ui('content-'+outcome,['7.8',loc],'publication',{'kind':'content','outcome':outcome},contract='relational',fixture='web-content-editor')
for check,loc in [('login_aa','8.1'),('keyboard','8.2'),('focus_visible','8.3'),('labels','8.4'),('error_association','8.5'),('error_summary','8.6'),('live_status','8.7'),('modal_focus','8.8'),('modal_trap','8.9'),('modal_return','8.10'),('route_focus','8.11'),('widgets','8.12'),('primary_actions','8.13')]:
 ui(check.replace('_','-'),[loc],'accessibility',{'check':check},fixture='web-a11y-journey' if check in ['modal_focus','modal_trap','modal_return','error_association','error_summary','route_focus'] else None)
http('health',['10.3'],'/healthz','.status=="ok" and .database=="ok"')
# 1.x, 2.x, 9.x and execution inherited rules are bound by shared integration to native inherited observations.
(OUT/'bundle.json').write_text(json.dumps({'schema':'late-native-bundle-v1','task_id':TASK,'cases':cases,'links':links,'independent_tables':['3.3','3.6'],'limitations':['Real client OS/version fixtures are required; emulation is never counted as Safari/iOS certification.','WCAG observations are a bounded automated subset, not full AA certification.']},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cases':len(cases),'locators':len({l['locator'] for l in links})}))

# Keep the reviewed supplement and executable index in one uniquely numbered file.
supp=OUT.parents[3]/'docs/evaluation-supplements/WEB-EVAL-001.md'
if supp.is_file():
 marker='<!-- GENERATED WEB CASE INDEX -->'
 intro=supp.read_text().split(marker)[0].rstrip()
 rows=[marker,'','| Source locator / DAG binding | Case | Assertion | Contract | Expected observation |','| --- | --- | --- | --- | --- |']
 for c in cases:
  for st in c['steps']:
   for a in st['assertions']:
    locs=a['workorder_refs'][0]['provisions']
    rows.append('| '+', '.join(TASK+'::'+x for x in locs)+' | '+c['id']+' | '+a['id']+' | '+a['contract'].title()+' | '+a['rule'].replace('|','\\|')+' |')
 supp.write_text(intro+'\n\n'+'\n'.join(rows)+'\n')
