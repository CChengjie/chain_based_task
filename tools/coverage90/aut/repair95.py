"""Reviewed black-box authority and failure boundaries, shared by AUT and later nodes."""
def extend(g):
    req,ass,seq,create,base,ctl,fr=[g[x] for x in ['req','assertion','sequence','create','base','control_status','fixture_req']]
    ns,other,other_session=g['ns'],g['other'],g['other_session']
    mkp='cov95-auth-module';mp=g['ns_path']+'/modules/{{saved.'+mkp+'}}';rp=mp+'/records'
    tk='cov95-auth-target';tp=g['ns_path']+'/modules/{{saved.'+tk+'}}';target_records=tp+'/records'
    admin={'platform_administrator':{'create':True,'read':True,'update':True,'delete':True},'workflow_designer':None}
    readonly={**admin,'workflow_designer':{'create':False,'read':True,'update':False,'delete':False}}
    _permission_step = [0]
    def permissions(rules,path=mp,key=mkp):
        # Each fixture mutation is a separate executable assertion.  Keep
        # control IDs unique across the generated sequences so the evaluator
        # can retain one-to-one assertion receipts.
        _permission_step[0] += 1
        return req('PATCH',path+'/permissions',[ctl('authority.permissions.%d' % _permission_step[0],200)],{'rules':rules},requires=[key])
    setup=seq('authority95-fixture',[req('POST',g['ns_path']+'/modules',[ctl('authority.module',201)],{'handle':'auth-boundary','name':'Authority boundary','fields':[{'handle':'text','label':'Text','type':'TEXT','required':False,'unique':False,'multi':False,'active':True},{'handle':'number','label':'Number','type':'INTEGER','required':False,'unique':False,'multi':False,'active':True}]},captures={mkp:'.module_id'},requires=[ns]),permissions(readonly),req('POST',g['ns_path']+'/modules',[ctl('authority.target',201)],{'handle':'auth-target','name':'Action target','fields':[{'handle':'text','label':'Text','type':'TEXT','required':False,'unique':False,'multi':False,'active':True}]},captures={tk:'.module_id'},requires=[ns]),permissions(readonly,tp,tk)],['cov90-aut-module-fixture','cov90-aut-denied-write-no-change'])
    tr={'event_type':'record.created','namespace':'cov90-aut','module':'auth-boundary'}
    body=base('authority95-action-denied',trigger=tr,actions=[{'kind':'CREATE_RECORD','namespace':'cov90-aut','module':'auth-target','values':{'text':'"unauthorized-effect"'}}]);body['run_as']=other
    cr,k,p=create('authority95-action-denied',body);cr['required_captures'] += [mkp,tk,other_session];cr['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'}
    lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}';ek='cov95-denied-execution';hp='/api/v1/admin/workflow-executions/{{saved.'+ek+'}}'
    seq('authority95-action-denied',[cr,req('POST',p+'/activate',[ctl('authority.activate',200)],requires=[k],version=1),req('POST',rp,[ctl('authority.admin-trigger',201)],{'values':{'text':'authorized-trigger'}},requires=[mkp]),req('GET',lp,[ass('authority.current-run-as',['8.7','8.7(a)','8.7(b)','8.8','8.8(a)','8.20','8.20(b)','8.20(c)'],'(.items|length)==1 and .items[0].result=="FAILED" and .items[0].actions[0].outcome=="FAILED" and .items[0].actions[0].reason=="FORBIDDEN"')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=15,captures={ek:'.items[0].execution_id'}),req('GET',target_records,[ass('authority.no-wider-scope',['8.8(b)','8.11'],'all(.items[]; .values.text!="unauthorized-effect")')],requires=[tk]),req('POST',p+'/deactivate',[ctl('authority.deactivate',200)],requires=[k],version=2)],[setup])
    # The owning designer sees this execution before read permission is revoked.
    def designer(r):r['request']['headers']={'X-Session':'{{saved.'+other_session+'}}'};r['required_captures'].append(other_session);return r
    seq('authority95-execution-read-revocation',[designer(req('GET',hp,[ctl('scope.before',200)],requires=[ek])),permissions(admin),designer(req('GET',hp,[ass('scope.direct-denied',['14.18(c)','14.18(f)','14.9','14.9(a)','14.9(b)'],status=403)],requires=[ek])),designer(req('GET','/api/v1/admin/workflow-executions',[ass('scope.list-omits','14.18(e)','all(.items[]; .execution_id!="{{saved.'+ek+'}}")')],requires=[ek])),permissions(readonly)],['cov90-aut-authority95-action-denied'])
    # A deletion snapshot must be subject to run_as read authority, too.
    tr={'event_type':'record.deleted','namespace':'cov90-aut','module':'auth-boundary'}
    body=base('authority95-deletion-denied',trigger=tr);body['run_as']=other
    cr,k,p=create('authority95-deletion-denied',body);cr['required_captures'].append(mkp)
    dl='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}';rk='cov95-auth-delete-record'
    seq('authority95-deletion-denied',[fr('POST','/_reset'),cr,req('POST',rp,[ctl('delete.source',201)],{'values':{'text':'private-deletion-snapshot'}},captures={rk:'.record_id'},requires=[mkp]),req('POST',p+'/activate',[ctl('delete.activate',200)],requires=[k],version=1),permissions(admin),req('DELETE',rp+'/{{saved.'+rk+'}}',[ctl('delete.commit',204)],requires=[rk],version=1),req('GET',dl,[ass('delete.no-execution',['4.6(b)','4.6(c)','8.20(a)'],'.items==[]')],requires=[k],delay_before_seconds=3),fr('GET','/_observations',[ass('delete.no-value-leak','4.6(d)','.calls==[]')]),req('POST',p+'/deactivate',[ctl('delete.restore-workflow',200)],requires=[k],version=2),permissions(readonly)],['cov90-aut-authority95-execution-read-revocation'])
    # A nullable record expression fails a condition rather than an action.
    body=base('condition95-null-failure',trigger={'event_type':'record.created','namespace':'cov90-aut','module':'auth-boundary'},conditions=[{'left':'record.number','operator':'EQ','right':'1'}])
    cr,k,p=create('condition95-null-failure',body);cr['required_captures'].append(mkp)
    lp='/api/v1/admin/workflow-executions?workflow_id={{saved.'+k+'}}'
    seq('condition95-null-failure',[fr('POST','/_reset'),cr,req('POST',p+'/activate',[ctl('null.activate',200)],requires=[k],version=1),req('POST',rp,[ctl('null.source',201)],{'values':{'text':'null-number'}},requires=[mkp]),req('GET',lp,[ass('condition.failure',['5.16','10.14','10.14(a)','10.14(b)'],'(.items|length)==1 and .items[0].result=="SKIPPED" and .items[0].conditions[0].holds==false and .items[0].conditions[0].reason=="NULL_VALUE" and .items[0].actions==[]')],requires=[k],poll_until='(.items|length)==1 and .items[0].result!=null',poll_timeout_seconds=15),fr('GET','/_observations',[ass('condition.no-action','10.14(b)','.calls==[]')]),req('POST',p+'/deactivate',[ctl('null.restore',200)],requires=[k],version=2)],['cov90-aut-authority95-deletion-denied'])
    # An actual workflow write followed by activation/deactivation is observed in audit.
    cr,k,p=create('audit95-boundary')
    seq('audit95-boundary',[cr,req('PATCH',p,[ctl('audit.patch',200)],{'name':'Audit boundary updated'},requires=[k],version=1),req('POST',p+'/activate',[ctl('audit.activate',200)],requires=[k],version=2),req('POST',p+'/deactivate',[ctl('audit.deactivate',200)],requires=[k],version=3),req('GET','/api/v1/staff/audit-events?filter=entity_type:eq:workflow&filter=entity_id:eq:{{saved.'+k+'}}&page_size=100',[ass('audit.workflow-writes',['5.9','7.10','14.11'],'([.items[]|select(.entity_id=="{{saved.'+k+'}}")]|length)>=4 and all(.items[]|select(.entity_id=="{{saved.'+k+'}}"); (.actor_id|type)=="string" and (.occurred_at|type)=="string" and has("before_values") and has("after_values"))')],requires=[k])])
