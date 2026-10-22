"""Independent list oracle over records observed through the prescribed APIs.

The fixture creates only ordinary signed receipts and empty resident imports.
No database relation name or candidate-provided command participates in this
matrix. Expected filter results are computed from a bounded, unchanged cohort.
"""
from datetime import datetime, timezone
from decimal import Decimal
from functools import cmp_to_key
import json
import re
import time
import urllib.parse

LISTS = {
    'audit': ('/api/v1/staff/audit-events', {'entity_type':'text','entity_id':'text','event_type':'text','actor_type':'text','actor_id':'text','occurred_at':'instant'}, ['occurred_at','entity_type','event_type'], ['-occurred_at'], ['event_id','id'], 'occurred_at'),
    'clients': ('/api/v1/admin/integration-clients', {'client_id':'text','active':'boolean'}, ['client_id','registered_at'], ['client_id'], ['id','client_id'], None),
    'imports': ('/api/v1/admin/imports', {'model':'text','status':'text','created_at':'instant'}, ['created_at','status'], ['-created_at'], ['operation_id','id'], 'created_at'),
    'receipts': ('/api/gateway/sink/records-office/messages', {'message_id':'text','outcome':'text','received_at':'instant'}, ['received_at'], ['-received_at'], ['receipt_id','id'], 'received_at'),
    'events': ('/api/gateway/events', {'resource_type':'text','resource_id':'text','change_kind':'text','occurred_at':'instant'}, [], [], ['event_id','id'], 'occurred_at'),
}
OBLIGATIONS = {
    'cohort': ['data-list-inventory.107-12-exact-inventory'],
    'all-pages': ['data-list-cursors.6-14','data-list-cursors.6-24'],
    'page-size': ['data-list-page-size.6-10','data-list-page-size.6-11'],
    'default-order': ['data-list-order.6-8','data-list-order.6-26-b'],
    'repeat': ['data-list-order.6-9'],
    'sorts': ['data-list-order.6-20','data-list-order.6-26-a','data-list-order.6-28'],
    'truth': ['data-list-filter-semantics.107-2','data-list-filter-semantics.107-3-exact-inventory','data-list-filter-semantics.107-3-eq','data-list-filter-semantics.107-3-ne','data-list-filter-semantics.107-3-lt','data-list-filter-semantics.107-3-le','data-list-filter-semantics.107-3-gt','data-list-filter-semantics.107-3-ge','data-list-filter-semantics.107-3-in','data-list-filter-semantics.107-3-present','data-list-filter-semantics.107-5','data-list-filter-semantics.107-7'],
    'conjunction': ['data-list-filter-semantics.107-1','data-list-filter-semantics.107-6'],
    'escapes': ['data-list-filter-semantics.107-4'],
}


def checks():
    result = {}
    for name in LISTS:
        for operation, observables in OBLIGATIONS.items():
            if name == 'events' and operation == 'sorts':
                continue
            bound = list(observables)
            if name == 'events' and operation == 'all-pages':
                bound[1] = 'data-domain-event-cursor.10-9-a'
            result['matrix.'+name+'.'+operation] = bound
    return result


def identity(row, name):
    for key in LISTS[name][4]:
        value = row.get(key)
        if isinstance(value,str) and value:
            return value
    raise ValueError('list stable identifier needs an explicit representation adapter')


def instant(value):
    match=re.fullmatch(r'(\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2})(?:\.(\d+))?([Zz]|[+-]\d{2}:\d{2})',value)
    if not match:
        raise ValueError('expected RFC 3339 instant')
    offset='+00:00' if match[3].upper()=='Z' else match[3]
    seconds=int(datetime.fromisoformat(match[1].upper()+offset).timestamp())
    return Decimal(seconds)+Decimal('0.'+(match[2] or '0'))


def scalar(value, kind):
    if value is None:
        return (0, '')
    return (1, instant(value) if kind == 'instant' else value)


def ordered(rows, name, order):
    if name == 'events':
        return list(rows)
    def compare(a,b):
        for field in order:
            key=field.lstrip('-')
            kind='instant' if key.endswith('_at') else LISTS[name][1].get(key,'text')
            av,bv=scalar(a.get(key),kind),scalar(b.get(key),kind)
            c=(av>bv)-(av<bv)
            if c:
                return -c if field.startswith('-') else c
        av,bv=identity(a,name),identity(b,name)
        return (av>bv)-(av<bv)
    return sorted(rows,key=cmp_to_key(compare))


def matches(row, field, op, wanted, kind):
    value=row.get(field)
    present=field in row and value is not None
    if op=='present':
        return present == wanted
    if not present:
        return False
    current=scalar(value,kind)
    if op=='in':
        return any(current==scalar(item,kind) for item in wanted)
    expected=scalar(wanted,kind)
    return {'eq':current==expected,'ne':current!=expected,'lt':current<expected,'le':current<=expected,'gt':current>expected,'ge':current>=expected}[op]


def escaped(value):
    if type(value) is bool:
        return 'true' if value else 'false'
    return str(value).replace('\\','\\\\').replace(',','\\,')


def comparison_filters(base, field, op, raw):
    # The annex defines presence explicitly, but not comparisons with absent
    # values. Restrict comparison cohorts rather than inventing null semantics.
    return list(base) + ([] if op == 'present' else [field + ':present:true']) + [field + ':' + op + ':' + raw]


def fetch(probe, name, filters=(), sort=None, size=100):
    path=LISTS[name][0]
    pairs=[('filter',value) for value in filters]
    if size is not None:
        pairs.append(('page_size',str(size)))
    if sort is not None:
        pairs.append(('sort',','.join(sort)))
    response=probe.request(probe.admin,path+'?'+urllib.parse.urlencode(pairs))
    if response['status'] != 200 or not isinstance(response['body'],dict):
        return response, None
    first=response['body']
    rows=[]
    seen=set()
    for _ in range(150):
        body=response['body']
        if not isinstance(body.get('items'),list):
            return response,None
        rows.extend(body['items'])
        token=body.get('next_page_token')
        if token is None or name=='events' and not body['items']:
            return {'status':200,'body':first,'final_token':token},rows
        if not isinstance(token,str) or not token or token in seen:
            return response,None
        seen.add(token)
        response=probe.request(probe.admin,path+'?'+urllib.parse.urlencode(pairs+[('page_token',token)]))
        if response['status']!=200 or not isinstance(response['body'],dict):
            return response,None
    return response,None


def run(probe):
    """Run after the basic list grammar checks using its authenticated actor."""
    now=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
    seeded=True
    suffixes = ['plain', 'comma,part', 'slash\\part', 'colon:part'] + ['row'+str(i) for i in range(47)]
    for suffix in suffixes:
        receipt=probe.sink_request({'message_id':probe.prefix+'.matrix.'+suffix,'export_entity':'accounts','generated_at':now,'row_count':0})
        seeded = seeded and receipt['status']==202
    for _ in range(51):
        result=probe.request(probe.admin,'/api/v1/admin/imports','POST',{'model':'resident_account','records':[]},probe.headers())
        body=result['body']
        if result['status']!=202 or not isinstance(body,dict) or not isinstance(body.get('operation_id'),str):
            seeded=False
            continue
        operation=body['operation_id']
        deadline=time.monotonic()+40
        while time.monotonic()<deadline:
            result=probe.request(probe.admin,'/api/v1/operations/'+urllib.parse.quote(operation,safe=''))
            body=result['body']
            if isinstance(body,dict) and body.get('status') in ('SUCCEEDED','FAILED','CANCELLED'):
                seeded = seeded and result['status']==200 and body['status']=='SUCCEEDED'
                break
            time.sleep(.2)
        else:
            seeded=False
    cutoff=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
    for name,(path,fields,sortable,default,_,time_field) in LISTS.items():
        label='matrix.'+name+'.'
        base_filters=[time_field+':ge:'+now, time_field+':le:'+cutoff] if time_field else []
        base,rows=fetch(probe,name,base_filters)
        valid=seeded and rows is not None and bool(rows) and all(isinstance(row,dict) for row in rows)
        probe.check(label+'cohort',OBLIGATIONS['cohort'],valid,'ordinary operations establish observable records for every prescribed list',{'status':base['status'],'records':len(rows) if rows is not None else None})
        if not valid:
            continue
        ids=[identity(row,name) for row in rows]
        response,paged=fetch(probe,name,base_filters,size=7)
        exact=paged==rows and len(ids)==len(set(ids)) and (response.get('final_token') is not None if name=='events' else response.get('final_token') is None)
        probe.check(label+'all-pages',[],exact,'page_size=7 enumerates each unchanged record once with the required final cursor')
        size_ok=True
        for size in (1,100,None):
            response=probe.request(probe.admin,path+'?'+urllib.parse.urlencode([('filter',v) for v in base_filters]+([] if size is None else [('page_size',str(size))])))
            value=response['body']
            size_ok=size_ok and response['status']==200 and isinstance(value,dict) and value.get('items')==rows[:50 if size is None else size]
        probe.check(label+'page-size',[],size_ok,'minimum, maximum and absent page_size select the expected number of matching records', {'cohort_size':len(rows),'crosses_default_boundary':len(rows)>50})
        if len(rows)<=50 and name!='clients':
            probe.gap(OBLIGATIONS['page-size'], 'The '+name+' cohort does not cross the default 50-row boundary; default-size truncation has not been observed.')
        probe.check(label+'default-order',[],rows==ordered(rows,name,default),'default order and stable identifier tie-break match the independent oracle')
        _,again=fetch(probe,name,base_filters)
        probe.check(label+'repeat',[],again==rows,'repeated unchanged traversal preserves records and order')
        if sortable:
            sort_ok=True
            orders=[[field] for field in sortable]+[['-'+field] for field in sortable]+[sortable[:3]]
            for order in orders:
                _,actual=fetch(probe,name,base_filters,sort=order)
                sort_ok=sort_ok and actual==ordered(rows,name,order)
            probe.check(label+'sorts',[],sort_ok,'all allowed ascending/descending sort fields and multi-field ordering agree with independent comparison')
        truth_ok=conjunction_ok=escape_ok=True
        for field,kind in fields.items():
            values=[row[field] for row in rows if row.get(field) is not None]
            if not values:
                values=['no-present-value']
            chosen=values[0]
            for op in ('eq','ne','lt','le','gt','ge','in','present'):
                raw=escaped(chosen)
                expected=chosen
                if op=='in':
                    expected=[chosen, values[-1]]
                    raw=','.join(escaped(v) for v in expected)
                elif op=='present':
                    expected=True;raw='true'
                requested=comparison_filters(base_filters,field,op,raw)
                response,actual=fetch(probe,name,requested)
                if op in ('lt','le','gt','ge') and kind!='instant':
                    truth_ok=truth_ok and response['status']==422 and isinstance(response['body'],dict) and response['body'].get('error')=='INVALID_FILTER' and response['body'].get('failing_filter')==len(requested)-1
                else:
                    wanted=[row for row in rows if matches(row,field,op,expected,kind)]
                    truth_ok=truth_ok and actual==wanted
            _,absent=fetch(probe,name,base_filters+[field+':present:false'])
            truth_ok=truth_ok and absent==[row for row in rows if row.get(field) is None]
            filters=[field+':eq:'+escaped(chosen),field+':ne:'+escaped(chosen)]
            response,actual=fetch(probe,name,base_filters+filters)
            conjunction_ok=conjunction_ok and response['status']==200 and actual==[]
            if kind=='text':
                for value in (probe.prefix+'.matrix.comma,part',probe.prefix+'.matrix.slash\\part',probe.prefix+'.matrix.colon:part'):
                    response,actual=fetch(probe,name,base_filters+[field+':eq:'+escaped(value)])
                    escape_ok=escape_ok and actual==[row for row in rows if row.get(field)==value]
                response,_=fetch(probe,name,base_filters+[field+':eq:bad\\q'])
                escape_ok=escape_ok and response['status']==422 and isinstance(response['body'],dict) and response['body'].get('error')=='INVALID_FILTER'
        probe.check(label+'truth',[],truth_ok,'operator truth tables, field typing and inapplicable range operators match the independent oracle')
        probe.check(label+'conjunction',[],conjunction_ok,'all repeated filters hold, including contradictory filters on one field')
        probe.check(label+'escapes',[],escape_ok,'literal commas/backslashes/colons are decoded correctly and undefined escapes are rejected')
