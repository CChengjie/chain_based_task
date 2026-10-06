"""Structural diagnostic differences only; never expose candidate values or IDs."""
import hashlib,json
from collections import Counter

FIELDS=set(('business migrations help sentinel runtime_records users records workflows modules namespaces revisions values audit domain_events domain_fingerprints queues reminders integration_clients event_versions idempotency sessions id event_id execution_id record_id request_id actor_id user_id namespace_id module_id workflow_id status type kind state version name role active enabled created_at updated_at deleted_at claimed_at completed_at next_due_at attempt_count attempts actions result error field payload configuration fields email password_hash settings metadata value values list items count source token issued_at expires_at').split())
COLLECTIONS={'users','records','workflows','modules','namespaces','revisions','domain_fingerprints','integration_clients','event_versions','idempotency'}
FAMILIES=('aut.event.','aut.clock.','c311.number.','c311.idempotency.','sys.mail.deliveries','sys.federation_session.clock.','rpt.report.','cmp.record.domain.metadata.')

def label(key,parent):
    key=str(key);digest=hashlib.sha256(key.encode()).hexdigest()[:16]
    if parent=='values':
        family=next((prefix.rstrip('.') for prefix in FAMILIES if key.startswith(prefix)),None)
        return (family+'.' if family else '')+'<key-sha256:'+digest+'>'
    if parent not in COLLECTIONS and key in FIELDS:return key
    return '<key-sha256:'+digest+'>'

def safe_diff(before,after,max_changes=128):
    counts=Counter()
    def change(kind,path,count=1):counts[(path or '$',kind)]+=count
    def compare(a,b,path='',parent=''):
        if type(a)!=type(b):change('type_changed',path);return
        if isinstance(a,dict):
            for key in a.keys()-b.keys():change('removed',path+'.'+label(key,parent))
            for key in b.keys()-a.keys():change('added',path+'.'+label(key,parent))
            for key in a.keys()&b.keys():compare(a[key],b[key],path+'.'+label(key,parent),str(key))
        elif isinstance(a,list):
            identity=None
            for key in ('event_id','execution_id','id','record_id','request_id'):
                if a+b and all(isinstance(row,dict) and isinstance(row.get(key),(str,int)) for row in a+b) and len({row[key] for row in a})==len(a) and len({row[key] for row in b})==len(b):identity=key;break
            if identity:
                aa={str(row[identity]):row for row in a};bb={str(row[identity]):row for row in b}
                for key in aa.keys()-bb.keys():change('row_removed',path+'.<id-sha256:'+hashlib.sha256(key.encode()).hexdigest()[:16]+'>')
                for key in bb.keys()-aa.keys():change('row_added',path+'.<id-sha256:'+hashlib.sha256(key.encode()).hexdigest()[:16]+'>')
                for key in aa.keys()&bb.keys():compare(aa[key],bb[key],path+'.<id-sha256:'+hashlib.sha256(key.encode()).hexdigest()[:16]+'>')
            else:
                if len(a)!=len(b):change('list_length_changed',path,abs(len(a)-len(b)))
                for index,(aa,bb) in enumerate(zip(a,b)):compare(aa,bb,path+'.<index:'+str(index)+'>')
        elif isinstance(a,str) and a!=b:
            try:aa=json.loads(a);bb=json.loads(b)
            except (ValueError,TypeError):aa=bb=None
            if isinstance(aa,(dict,list)) and type(aa)==type(bb):
                if aa==bb:change('encoded_json_format_changed',path)
                else:compare(aa,bb,path+'.<encoded-json>')
            else:change('string_changed',path)
        elif a!=b:change(type(a).__name__+'_changed',path)
    compare(before,after)
    rows=[{'path':path,'change':kind,'count':count} for (path,kind),count in sorted(counts.items())]
    return {'equal':before==after,'total_changes':sum(counts.values()),'change_path_count':len(rows),'changes':rows[:max_changes],'omitted_change_paths':max(0,len(rows)-max_changes),'raw_values_saved':False,'identity_labels':'sha256-prefix16'}
