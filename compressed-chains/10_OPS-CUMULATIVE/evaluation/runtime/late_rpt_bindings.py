"""Prepare RPT cases through real public HTTP. Bindings describe data, never PASS."""
import hashlib,http.cookiejar,json,secrets,time,urllib.request,urllib.error
class RPTBindingBlocked(Exception):pass

def provision_rpt(base,origin,password,admin_session,admin_csrf,observations,scenario=None):
    deadline=time.monotonic()+90
    credentials={'admin':{'X-Session':admin_session,'X-CSRF-Token':admin_csrf}}
    actors={}
    def call(role,method,path,body=None):
        remaining=deadline-time.monotonic()
        if remaining<=0:raise RPTBindingBlocked('RPT public preparation exceeded90seconds')
        headers={'Content-Type':'application/json','Origin':origin,**credentials.get(role,{})}
        req=urllib.request.Request(base.rstrip('/')+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=headers)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:response=opener.open(req,timeout=min(10,remaining))
        except urllib.error.HTTPError as e:response=e
        with response:raw=response.read(4*1024*1024);status=response.status
        observations.append({'kind':'fixture_control','role':role,'method':method,'path':path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        try:payload=json.loads(raw)
        except (ValueError,UnicodeDecodeError):payload=None
        if not 200<=status<300 or not isinstance(payload,dict):raise RPTBindingBlocked('RPT public precondition '+method+' '+path+' HTTP '+str(status))
        if path=='/api/v1/session':
            cookie=response.headers.get('Set-Cookie','').split(';',1)[0]
            if not cookie.startswith('city311_session=') or not payload.get('csrf_token') or not payload.get('actor_id'):raise RPTBindingBlocked('RPT real role session unavailable')
            credentials[role]={'X-Session':cookie.split('=',1)[1],'X-CSRF-Token':payload['csrf_token']};actors[role]=payload['actor_id']
        return payload
    call('manager','POST','/api/v1/session',{'login_identifier':'publicworks.manager','password':password})
    call('viewer','POST','/api/v1/session',{'login_identifier':'streets.agent','password':password})
    viewer_profile=call('viewer','GET','/api/v1/account/profile')
    viewer_actor=viewer_profile.get('email')
    if not isinstance(viewer_actor,str) or not viewer_actor:raise RPTBindingBlocked('viewer actual account key unavailable')
    suffix=secrets.token_hex(8);narrow='rpt_fixture_'+suffix
    call('admin','POST','/api/v1/system/roles/grant',{'Actor':viewer_actor,'Permission':narrow})
    fields=['id','account_id','actor_type','login_identifier','email','display_name','preferred_language','active','roles','department_codes','district_codes','contact_category','email_opt_out','created_at','updated_at']
    # Use actual creator identity returned by the accepted creation, not login ID.
    definition={'entity':'accounts','columns':['id','display_name','created_at'],'filters':[{'field':'active','op':'eq','value':True}],'grouping':['actor_type'],'sort':['id']}
    shared=call('manager','POST','/api/v1/staff/reports',definition);rid=shared.get('id')
    if not isinstance(rid,str) or not rid or not shared.get('creator_id'):raise RPTBindingBlocked('saved report actual identity missing')
    route='/api/v1/staff/reports/'+rid
    call('manager','POST',route+'/share',{'role':narrow})
    rows=call('manager','GET',route+'/run').get('items',[])
    viewer_rows=call('viewer','GET',route+'/run').get('items',[])
    allowed=next((r['id'] for r in viewer_rows if r.get('id')),None)
    foreign=next((r['id'] for r in rows if r.get('id') not in {v.get('id') for v in viewer_rows}),None)
    if allowed and not foreign:
        # Seeded accounts overlap NORTH; create a real CENTRAL-only staff row.
        call('admin','POST','/api/v1/system/users',{'ID':secrets.token_hex(16),'Email':'rpt-central-'+suffix+'@fixture.example','Password':'RPT-Private-'+secrets.token_hex(12)+'!','Department':'STREETS','DepartmentCodes':['STREETS'],'DistrictCodes':['CENTRAL'],'ActorType':'staff','Active':True,'DisplayName':'RPT foreign scope '+suffix})
        rows=call('manager','GET',route+'/run').get('items',[])
        viewer_rows=call('viewer','GET',route+'/run').get('items',[])
        foreign=next((r['id'] for r in rows if r.get('id') not in {v.get('id') for v in viewer_rows}),None)
    if not allowed or not foreign:raise RPTBindingBlocked('nonvacuous RPT scoped row partition unavailable')
    # Independent CSV report includes actual imported escaping values.
    email='rpt-'+suffix+'@fixture.example';escaping='Comma, quote " and\r\nnewline '+suffix
    imported=call('admin','POST','/api/v1/admin/imports',{'model':'resident_account','records':[{'email':email,'login_identifier':'rpt'+suffix,'display_name':escaping,'contact_category':'RESIDENT','preferred_language':'EN'}]})
    if imported.get('status')!='SUCCEEDED':raise RPTBindingBlocked('RPT public CSV import not completed')
    csv_definition={'entity':'accounts','columns':['id','display_name','created_at'],'filters':[{'field':'email','op':'eq','value':email}],'grouping':[],'sort':['id']}
    csv_report=call('admin','POST','/api/v1/staff/reports',csv_definition)
    csv_route='/api/v1/staff/reports/'+csv_report['id']
    csv_rows=call('admin','GET',csv_route+'/run')['items']
    if not csv_rows:raise RPTBindingBlocked('actual CSV canary not queryable')
    # Date partition uses actual different created_at values across preexisting and imported rows.
    date_report=call('admin','POST','/api/v1/staff/reports',{'entity':'accounts','columns':fields,'filters':[],'grouping':[],'sort':['id']})
    date_route='/api/v1/staff/reports/'+date_report['id']
    all_rows=call('admin','GET',date_route+'/run')['items']
    newest=next((r for r in all_rows if r.get('email')==email),None)
    older=next((r for r in all_rows if newest and r.get('created_at')!=newest.get('created_at')),None)
    manager_headers={'Origin':origin,**credentials['manager']}
    ops={
      'audit':{'method':'GET','path':'/api/v1/staff/audit-events','item_id_field':'event_id'},
      'report_create':{'method':'POST','path':'/api/v1/staff/reports','headers':manager_headers},
      'report_list':{'method':'GET','path':'/api/v1/staff/reports','headers':manager_headers},
      'report_read':{'method':'GET','path':'/api/v1/staff/reports/{id}','headers':manager_headers},
      'report_run':{'method':'GET','path':route+'/run','headers':{'Origin':origin}},
      'report_share':{'method':'POST','path':route+'/share','headers':manager_headers},
      'report_revoke_authority':{'method':'POST','path':'/api/v1/system/roles/revoke','headers':{'Origin':origin,'X-CSRF-Token':admin_csrf,'X-Session':admin_session}},
      'report_csv':{'method':'GET','path':csv_route+'/csv','headers':{'Origin':origin}},
      'report_export':{'method':'GET','path':route+'/export','headers':{'Origin':origin}},
      'report_catalogue':{'method':'GET','path':'/api/v1/staff/reports','headers':{'Origin':origin}},
      'report_builder':{'method':'GET','path':'/api/v1/staff/report-builder?entity=accounts','headers':{'Origin':origin}},
    }
    fixture={'report':{'ids':{'id':rid},'definition':definition,'creator_id':shared['creator_id'],'allowed_id':allowed,'foreign_id':foreign,'formerly_allowed_id':allowed,'narrow_role':narrow,'wide_role':'platform_administrator','revoke':{'Actor':viewer_actor,'Permission':narrow}},
      'report_columns_values':(fields*2)[:21],'report_grouping_values':['actor_type','active'],'report_sort_values':['id','display_name','created_at','email'],
      'csv':{'header':csv_definition['columns'],'escaping_values':[escaping],'timestamp_columns':[2]},
      'catalogue':{'allowed_ids':[r['id'] for r in call('viewer','GET','/api/v1/staff/reports')['items']]},
      'builder':{'fields':fields,'filters':fields,'grouping':fields,'sorting':fields},
      'export_snapshot':{'snapshot_ids':[r['id'] for r in call('manager','GET',route+'/run')['items']]},
    }
    if newest and older:
      # Separate fully-scoped filter report is used only for report_filter scenario.
      fixture['report_filters']=[{'partition':'date','matching_id':newest['id'],'nonmatching_id':older['id'],'filters':[{'field':'created_at','op':'eq','value':newest['created_at']}]},{'partition':'controlled_vocabulary','matching_id':newest['id'],'nonmatching_id':older['id'],'filters':[{'field':'actor_type','op':'eq','value':'constituent'},{'field':'email','op':'eq','value':email}]}]
      fixture['report_filter_operation']={'method':'POST','path':date_route+'/run','headers':{'Origin':origin,'X-CSRF-Token':admin_csrf}}
    if scenario=='late-rpt-report-filter':ops['report_run']=fixture.pop('report_filter_operation',{'method':'POST','path':date_route+'/run','headers':{'Origin':origin,'X-CSRF-Token':admin_csrf}})
    public_admin=credentials['admin'] if scenario in ('late-rpt-report-filter','late-rpt-csv-encoding') else credentials['manager']
    return {'roles':{'admin':{'X-Session':public_admin['X-Session']},'manager':{'X-Session':credentials['manager']['X-Session']},'viewer':{'X-Session':credentials['viewer']['X-Session']}},'operations':ops,'fixtures':fixture,'session_canaries':[credentials[x]['X-Session'] for x in ('manager','viewer')], 'coverage_credit':False}
