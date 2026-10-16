"""Read-only adversarial fixture checks. No product or evaluator source edits."""
import copy
import http.cookiejar
import importlib.util
import json
from pathlib import Path
import sys
from unittest.mock import patch

E=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(E/'tools'));sys.path.insert(0,str(E/'runtime'))
import test_publication_matrix as fixtures
import identity_matrix

results=[]
for fault in ('old-history-metadata-corrupt','denied-patch-applies-body','conflict-patch-applies-body'):
    fixture=fixtures.Fixture();original=fixture.respond
    def respond(client,path,method,body,headers,fault=fault):
        record=fixture.records.get(path)
        if record and method=='PATCH' and body and 'draft' in body:
            denied=fault=='denied-patch-applies-body' and client.actor!='platform.admin'
            conflict=fault=='conflict-patch-applies-body' and headers.get('If-Match')!=json.dumps(str(record['version']))
            if denied or conflict:record['draft']=copy.deepcopy(body['draft'])
        status,value=original(client,path,method,body,headers)
        if fault=='old-history-metadata-corrupt' and path.endswith('/versions') and isinstance(value,dict) and len(value.get('versions',[]))>2:
            value=copy.deepcopy(value);value['versions'][-1]['publishedAt']='2001-01-01T00:00:00+00:00';value['versions'][-1]['publisher']={'id':'wrong-publisher'}
        return status,value
    fixture.respond=respond
    receipt=fixtures.Tests().run_matrix(fixture,'lifecycle')
    result={'fault':fault,'matrix_status':receipt['status'],'checks':len(receipt['checks']),'failed':[r['id'] for r in receipt['checks'] if r['status']=='FAIL']}
    if fault!='old-history-metadata-corrupt':
        path='/api/v1/admin/branding';before=copy.deepcopy(fixture.records[path]);client=fixture.client('http://fixture')
        client.actor='streets.agent' if fault.startswith('denied') else 'platform.admin'
        draft=copy.deepcopy(before['draft']);draft['publicHeader']='UNAUTHORIZED_DISTINCT_WRITE'
        header=json.dumps(str(before['version'])) if fault.startswith('denied') else '"999999"'
        status,_=fixture.respond(client,path,'PATCH',{'draft':draft},{'If-Match':header})
        result.update(distinct_write_status=status,distinct_write_changed_record=fixture.records[path]!=before)
    else:
        result.update(contradiction='Older history actor and timestamp are wrong even though versions and payloads remain unchanged.')
    results.append(result)

sessions={'first','independent'};blocked_profile=set()
class Client:
    def __init__(self,url):self.jar=http.cookiejar.CookieJar()
    def request(self,method,path):
        token=next((cookie.value for cookie in self.jar),'')
        if method=='DELETE':blocked_profile.add(token);self.jar.clear();return 204,{},{}
        if path=='/api/v1/session':return 200,{'actor_id':'account' if token in sessions else None},{}
        return (401 if token in blocked_profile else 200),{},{}
def client(token):
    value=Client('http://fixture');value.jar.set_cookie(http.cookiejar.Cookie(0,'session',token,None,False,'fixture',False,False,'/',True,False,None,True,None,None,{}));return value
with patch.object(identity_matrix.evaluate,'Client',Client):
    matrix=identity_matrix.Matrix('http://fixture',{});matrix.signout('oidc',client('first'),client('independent'))
    results.append({'fault':'profile-only-signout-denial','matrix_status':'PASS' if all(r['status']=='PASS' for r in matrix.checks) else 'FAIL','checks':len(matrix.checks),'old_cookie_session_remains_authenticated':matrix.authenticated(client('first'))})
Path(__file__).with_name('results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
