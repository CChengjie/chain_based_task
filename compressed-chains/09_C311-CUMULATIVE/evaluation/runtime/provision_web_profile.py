#!/usr/bin/env python3
"""Prepare private WEB observation bindings using real loopback product APIs.

Preparation is not a scored observation. Credentials never enter provenance.
"""
import argparse, hashlib, http.cookiejar, json, os, secrets, time
from pathlib import Path
import urllib.error, urllib.parse, urllib.request
from provision_late_fed_bindings import runtime_credentials, FixtureBlocked

class WebFixtureBlocked(Exception): pass

def action(kind, **values): return {'action':kind, **values}
def goto(path): return action('goto',path=path)
def click(selector): return action('click',selector=selector)
def fill(selector,value): return action('fill',selector=selector,value=value)

def login_actions(identifier,password,marker='[data-account-menu]'):
    return [goto('/login'),fill('[name=login_identifier]',identifier),fill('[name=password]',password),click('#sign-in'),action('expect-visible',selector=marker)]

def provision(base, context, scenario, output):
    url=urllib.parse.urlsplit(base)
    if url.scheme not in ('http','https') or url.hostname not in ('127.0.0.1','localhost','::1'):
        raise WebFixtureBlocked('isolated loopback product origin required')
    owned=Path(context.get('work_dir','')).resolve()
    if not context.get('work_dir') or output.parent.resolve()!=owned or output.is_symlink():
        raise WebFixtureBlocked('profile must be directly inside evaluator-owned private work directory')
    env=runtime_credentials(context); password=env['SEED_STAFF_PASSWORD']
    target=urllib.parse.urlsplit(env.get('APP_BASE_URL',base));origin=target.scheme+'://'+target.netloc
    observations=[];deadline=time.monotonic()+60;jar=http.cookiejar.CookieJar()
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar))
    csrf=''
    def call(method,path,body=None,extra_headers=None):
        remaining=deadline-time.monotonic()
        if remaining<=0:raise WebFixtureBlocked('WEB fixture preparation exceeded60seconds')
        headers={'Content-Type':'application/json','Origin':origin}
        if csrf:headers['X-CSRF-Token']=csrf
        headers.update(extra_headers or {})
        request=urllib.request.Request(base.rstrip('/')+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=headers)
        try:r=opener.open(request,timeout=min(10,remaining))
        except urllib.error.HTTPError as e:r=e
        with r:raw=r.read(4*1024*1024);status=r.status
        observations.append({'method':method,'path':path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        try:data=json.loads(raw)
        except(ValueError,UnicodeDecodeError):data=None
        if not 200<=status<300 or not isinstance(data,dict):raise WebFixtureBlocked('real public fixture operation unavailable HTTP '+str(status)+' '+path.split('?')[0])
        return data
    # Login is initially anonymous; no stale admin credentials accompany it.
    session=call('POST','/api/v1/session',{'login_identifier':'platform.admin','password':password});csrf=session.get('csrf_token','')
    if not csrf or not any(c.name in ('city311_session','c311_session') for c in jar):raise WebFixtureBlocked('real seed admin session cookie or CSRF absent')
    profile={'schema':'web-ui-observation-profile-v1','home':'/','accounts':{
        'admin':{'actions':login_actions('platform.admin',password,'[data-admin-home]')},
        'staff':{'actions':login_actions('platform.admin',password,'[data-staff-home]')}},
        'language_selector':'select[name=language]','language_values':{'en':'EN','es':'ES','vi':'VI'},
        'login_paths':{'staff':'/login','constituent':'/login'},
        'font_catalogue':'select[name=font_family]','font_catalogue_auth':True,'font_catalogue_setup':[goto('/admin/branding'),action('expect-visible',selector='#publication-ready')]}
    profile['providers']={'constituent':{'Register':{'role':'link','name':'^Register$'},'Forgot password':{'role':'link','name':'^Forgot password$'},'Reset password':{'role':'link','name':'^Reset password$'},'forgot-password':{'role':'link','name':'^Forgot password$'},'reset-password':{'role':'link','name':'^Reset password$'}}}
    publication_case=scenario in ('late-web-brand-preview','late-web-brand-publication','late-web-brand-history','late-web-brand-rollback','late-web-content-draft','late-web-content-preview','late-web-content-publication','late-web-content-history','late-web-content-rollback','late-web-content-selected','late-web-logo-alt')
    # Each case gets an actual independent account; no shared admin mutation.
    account_needed=any(word in scenario for word in ('refresh','unsaved','help-','language-account','language-preserve','language-after-login','modal','widgets','route-denied')) or publication_case
    if account_needed:
        suffix=secrets.token_hex(8);identifier='web'+suffix;account_password='WEB-'+secrets.token_hex(12)+'!';display='WEB fixture '+suffix
        call('POST','/api/v1/accounts',{'email':identifier+'@fixture.example','login_identifier':identifier,'display_name':display,'password':account_password})
        if publication_case:
            call('POST','/api/v1/system/roles/grant',{'Actor':identifier+'@fixture.example','Permission':'platform_administrator'})
            profile['accounts']['admin']={'actions':login_actions(identifier,account_password)}
        # Registration is non-enumerating; verify real credentials before binding.
        auth=call('POST','/api/v1/session',{'login_identifier':identifier,'password':account_password})
        if not auth.get('actor_id') or not auth.get('csrf_token'):raise WebFixtureBlocked('registered constituent cannot authenticate')
        csrf=auth['csrf_token']
        profile['accounts']['constituent']={'actions':login_actions(identifier,account_password)}
        account=call('GET','/api/v1/account/profile')
        if not account:raise WebFixtureBlocked('server-saved profile unavailable')
    account_setup=[goto('/account'),action('expect-visible',selector='#account-ready')]
    profile['refresh']={'role':'constituent','path':'/account','setup':account_setup,'authenticated_marker':'[data-account-menu]','saved_selectors':['[data-saved-display-name]']}
    profile['unsaved']={'role':'constituent','setup':account_setup,'edit':'[name=display_name]','navigate':{'role':'link','name':'^My requests$'},'return_actions':account_setup}
    profile['help']={'role':'constituent','setup':account_setup,'input':'[name=display_name]','open':'#context-help','panel':'#help-dialog','close':'#close-help'}
    profile['language']={'after-login':{'role':'constituent','setup':account_setup,'selection_complete':[action('expect-visible',selector='#web-status:has-text("Language preference saved.")')]},'preserve':{'role':'constituent','setup':account_setup+[fill('[name=display_name]','Valid unsaved input')],'saved_selectors':['[data-saved-display-name]'],'input':'[name=display_name]'}}
    if 'constituent' in profile['accounts']:
        reauth=[click('#sign-out')]+profile['accounts']['constituent']['actions']
        profile['language']['account']={'role':'constituent','setup':account_setup,'selection_complete':[action('expect-visible',selector='#web-status:has-text("Language preference saved.")')],'new_session_actions':reauth+account_setup,'restore':[action('select',selector='select[name=language]',value='EN')]}
    profile['language']['fallback']={'setup':[goto('/')],'selector':'#fallback-text','english':'Privacy notice'}
    profile['idp_failure']={'actions':[goto('/login'),click({'role':'button','name':'^OIDC$'}),action('expect-visible',selector='#identity-explanation')],'explanation':'#identity-explanation','retry':'#sign-in'}
    profile['routes']={'denied':{'role':'constituent','path':'/admin/branding','message':'#route-denied'}}
    profile['unavailable']={'role':'staff','actions':[goto('/staff/bulk')],'marker':'#operation-unavailable','fabricated_data':'[data-fabricated-record]'}
    profile['accessibility']={
        'labels':{'setup':[goto('/login')]},'login_aa':{'setup':[goto('/login')]},
        'primary_actions':{'setup':[goto('/login')],'primary':'#sign-in'},
        'error_association':{'setup':[goto('/login')],'invalid_submit':[fill('[name=login_identifier]','invalid-account'),fill('[name=password]','Invalid-123!'),click('#sign-in'),action('expect-visible',selector='#validation-summary')],'input':'[name=login_identifier]'},
        'error_summary':{'setup':[goto('/login')],'invalid_submit':[fill('[name=login_identifier]','invalid-account'),fill('[name=password]','Invalid-123!'),click('#sign-in'),action('expect-visible',selector='#validation-summary')],'summary':'#validation-summary'},
        'live_status':{'setup':[goto('/login')],'trigger':[fill('[name=login_identifier]','invalid-account'),fill('[name=password]','Invalid-123!'),click('#sign-in'),action('expect-visible',selector='#validation-summary')]},
        'route_focus':{'actions':[click({'role':'link','name':'^Help$'})]}}
    for kind in ('modal_focus','modal_trap','modal_return'):
        profile['accessibility'][kind]={'setup':profile['accounts'].get('constituent',profile['accounts']['admin'])['actions']+account_setup,'open':'#context-help','dialog':'#help-dialog','close':'#close-help'}
    # Bind genuine administration views, not inferred DOM/file presence.
    view_paths={'workflow definitions':'/staff/workflows','execution history':'/staff/executions','report catalogue':'/staff/report-catalogue','report builder':'/staff/report-builder','branding':'/admin/branding','content':'/admin/content?key=HOME','help':'/admin/help','category':'/admin/category','custom-field':'/admin/custom-field','identity':'/admin/identity','integration':'/admin/integration'}
    profile['views']={name:{'actions':[goto(path),action('expect-visible',selector='#publication-ready' if name in ('branding','content','help') else '#platform-ready[data-state=completed]')],'marker':'h1[data-web-view=\"'+path.split('?',1)[0]+'\"]'} for name,path in view_paths.items()}
    for name,key in [('Home','HOME'),('Service Catalogue','SERVICE_CATALOGUE'),('Help','HELP'),('Footer','FOOTER'),('Terms','TERMS')]:
        profile['views'][name]={'actions':[goto('/admin/content?key='+key),action('expect-visible',selector='#publication-ready')],'marker':'h1[data-content-key=\"'+key+'\"]'}
    brand_fields={'organisation name':'organisation_name','logo':'logo','favicon':'favicon','portal wallpaper':'public_wallpaper','login header':'login_header','public header text':'public_header','public footer text':'public_footer','primary colour':'primary_colour','accent colour':'accent_colour','font family':'font_family'}
    profile['branding']={'setup':[goto('/admin/branding'),action('expect-visible',selector='#publication-ready')],'fields':{name:'[name='+field+']' for name,field in brand_fields.items()}}
    profile['branding_preview']={'setup':[goto('/admin/branding'),action('expect-visible',selector='#publication-ready')],'preview':'#brand-preview-frame','widths':{str(width):[action('select',selector='#preview-width',value=str(width))] for width in (360,768,1024)}}
    if publication_case:
        kind='branding' if scenario.startswith('late-web-brand-') or scenario=='late-web-logo-alt' else 'content'
        api='/api/v1/admin/branding' if kind=='branding' else '/api/v1/admin/content/HOME'
        editor='/admin/branding' if kind=='branding' else '/admin/content?key=HOME'
        state=call('GET',api);original_draft=state.get('draft');published=state.get('published')
        if not isinstance(original_draft,dict):raise WebFixtureBlocked('real publication draft unavailable')
        if not isinstance(published,dict):
            # Some supplied products begin without a selected publication. Establish a
            # real baseline via accepted API, never fabricate a public observation.
            call('POST',api+'/publish',extra_headers={'If-Match':'\"'+str(state['version'])+'\"'});state=call('GET',api);published=state.get('published')
        if not isinstance(published,dict):raise WebFixtureBlocked('real selected publication unavailable')
        baseline_version=state.get('version')
        versions=call('GET',api+'/versions').get('items',[])
        prior_published_version=max((row.get('version',0) for row in versions if isinstance(row,dict)),default=0)
        if not prior_published_version:raise WebFixtureBlocked('real selected publication history unavailable')
        if not isinstance(baseline_version,int):raise WebFixtureBlocked('real publication version unavailable')
        def editor_values(values):
            actions=[goto(editor),action('expect-visible',selector='#publication-ready')]
            for field,value in values.items():
                if kind=='content':
                    if field!='EN':continue
                    selector='[name=content]'
                else:selector='[name='+field+']'
                if not isinstance(value,str):continue
                actions.append(action('select',selector=selector,value=value) if field=='font_family' else fill(selector,value))
            return actions
        new_value='WEB observed '+secrets.token_hex(8)
        field='organisation_name' if kind=='branding' else 'EN'
        changed=dict(published);changed[field]=new_value
        profile['publication']={kind:{'setup':[goto(editor)],'public_read_actions':[goto('/'),action('expect-visible',selector=('#public-brand-ready[data-state=completed]' if kind=='branding' else '#public-content-ready[data-state=completed]'))],
            'public_selector':'#public-organisation-name' if kind=='branding' else '#public-home-content',
            'edit_actions':editor_values(changed)+[click('#save-draft'),action('expect-visible',selector='#draft-marker')],
            'draft_marker':'#draft-marker','preview_actions':[click('#preview-publication'),action('expect-visible',selector='#publication-status[data-state=preview]')],
            'preview_selector':'#preview-value','new_value':new_value,
            'publish_actions':[goto(editor),action('expect-visible',selector='#publication-ready'),click('#publish-publication'),action('expect-visible',selector='#publication-status[data-state=published]')],
            'history_actions':[click('#history-publication'),action('expect-visible',selector='#publication-status[data-state=history]')],
            'previous_version':'#publication-history [data-version="'+str(prior_published_version)+'"]',
            'current_version':'#publication-history [data-version="'+str(baseline_version+2)+'"]',
            'rollback_actions':[click('#rollback-publication'),action('expect-visible',selector='#publication-status[data-state=rolled-back]')],
            'restore':editor_values(published)+[click('#save-draft'),action('expect-visible',selector='#publication-status[data-state=draft]'),click('#publish-publication'),action('expect-visible',selector='#publication-status[data-state=published]')]+editor_values(original_draft)+[click('#save-draft'),action('expect-visible',selector='#publication-status[data-state=draft]')]}}
        if scenario=='late-web-logo-alt':
            logo=dict(original_draft);logo['logo_alt']='WEB logo '+secrets.token_hex(8)
            call('PATCH',api,logo,{'If-Match':'\"'+str(state['version'])+'\"'});logo_state=call('GET',api);call('POST',api+'/publish',extra_headers={'If-Match':'\"'+str(logo_state['version'])+'\"'})
            profile['logo']={'setup':[action('expect-visible',selector=('#public-brand-ready[data-state=completed]' if kind=='branding' else '#public-content-ready[data-state=completed]'))],'selector':'#brand-logo','alt':logo['logo_alt']}
            # Adapter owns restoration for logo too, preserving real previous state.
            profile['logo']['restore']=profile['publication'][kind]['restore']
    if 'constituent' in profile['accounts']:
        profile['accessibility']['widgets']={'setup':profile['accounts']['constituent']['actions']+account_setup+[click('#context-help')],'keyboard_actions':[action('press',selector='#close-help',key='Enter')],'outcome':'#context-help'}
    provenance={'schema':'web-real-fixture-provenance-v1','scenario':scenario,'bound_sections':sorted(profile),'observations':observations,'coverage_credit':False,'unbound_conditions':['real six-family OS/version browser clients','alternate configured server','failing provider and unavailable operation until verified bindings']}
    descriptor=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600);os.fchmod(descriptor,0o600)
    with os.fdopen(descriptor,'w') as handle:json.dump(profile,handle)
    return provenance

def main():
    p=argparse.ArgumentParser();p.add_argument('--base-url',required=True);p.add_argument('--context-json',type=Path,required=True);p.add_argument('--scenario',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    try:result=provision(a.base_url,json.loads(a.context_json.read_text()),a.scenario,a.output)
    except(FixtureBlocked,WebFixtureBlocked,urllib.error.URLError,TimeoutError,OSError,ValueError,KeyError) as e:
        print(json.dumps({'fixture_precondition_failure':'BLOCKED_BY_FIXTURE: '+str(e),'coverage_credit':False}));return 4
    print(json.dumps(result));return 0
if __name__=='__main__':raise SystemExit(main())
