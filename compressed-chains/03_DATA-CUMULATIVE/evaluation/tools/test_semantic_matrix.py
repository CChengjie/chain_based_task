import importlib.util
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from http.cookies import SimpleCookie
import json
from pathlib import Path
import threading
import unittest
from urllib.parse import urlsplit,parse_qs

path=Path(__file__).resolve().parents[1]/'runtime/semantic_matrix.py'
spec=importlib.util.spec_from_file_location('matrix',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
HELP,VOCAB,CATALOGUE=module.load_spec()

class Handler(BaseHTTPRequestHandler):
    mutation=''
    preference='EN'
    def log_message(self,*args):pass
    def respond(self,status,body,cookie=None):
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
        rid=self.headers.get('X-Request-Id','')
        if not module.re.fullmatch('[A-Za-z0-9_.-]{1,64}',rid):rid='generated-id'
        self.send_header('X-Request-Id',rid)
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers();self.wfile.write(json.dumps(body).encode())
    def cookies(self):
        result=SimpleCookie();result.load(self.headers.get('Cookie',''));return result
    def language(self):
        query=parse_qs(urlsplit(self.path).query);cookie=self.cookies()
        if self.mutation=='locale' and query.get('locale'):return query['locale'][0]
        if query.get('language',[''])[0] in ('EN','ES','VI'):return query['language'][0]
        if 'city311_language' in cookie:return cookie['city311_language'].value
        return self.preference if 'city311_session' in cookie else 'EN'
    def do_GET(self):
        path=urlsplit(self.path).path;language=self.language()
        if path=='/api/v1/public/vocabularies':
            values={key:[{'value':value} for value in items] for key,items in VOCAB.items()}
            for item in values['service_request_status']:
                labels=CATALOGUE['service_request_status'][item['value']];used=language if language in labels else 'EN'
                item.update(label=labels[used],label_language=used)
            if self.mutation=='label':values['service_request_status'][0]['label']='incorrect label'
            if self.mutation=='duplicate':values['service_request_status'][-1]=values['service_request_status'][0]
            self.respond(200,{'language':language,'vocabularies':values});return
        if path.startswith('/api/v1/public/help/') and path.rsplit('/',1)[-1] in HELP:
            key=path.rsplit('/',1)[-1];context=HELP[key];texts=CATALOGUE['help'][context];used=language if language in texts else 'EN'
            self.respond(200,{'help_key':key,'context_key':context,'language':language,'content_language':used,'content':texts[used],'version':1,'updated_at':'2026-10-14T00:00:00Z'});return
        if path=='/api/v1/account/profile' and 'city311_session' in self.cookies():
            self.respond(200,{'preferred_language':self.preference});return
        status=403 if path=='/api/v1/admin/branding' else 401 if path=='/api/v1/account/profile' else 404
        self.respond(status,{'error':{403:'FORBIDDEN',401:'UNAUTHENTICATED',404:'NOT_FOUND'}[status],'message':'denied','retryable':False})
    def do_PATCH(self):
        body=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))));language=body.get('language')
        if language not in ('EN','ES','VI'):
            cookies=self.cookies();authenticated='city311_session' in cookies
            error={'error':'VALIDATION_ERROR','message':'invalid language','retryable':False,'errors':[{'field':'/language','code':'REQUIRED' if language is None else 'INVALID_VALUE'}]}
            cookie=None
            if self.mutation in ('invalid-cookie-resend','invalid-cookie-attributes') and 'city311_language' in cookies:
                cookie='city311_language='+cookies['city311_language'].value+'; Path=/; HttpOnly; SameSite=Lax'
                if self.mutation=='invalid-cookie-attributes':cookie+='; Max-Age=3600'
            if self.mutation=='authenticated-invalid-cookie' and authenticated:
                cookie='city311_language=EN; Path=/; HttpOnly; SameSite=Lax'
            if self.mutation=='authenticated-invalid-code' and authenticated:error['errors'][0]['code']='WRONG'
            if self.mutation=='authenticated-invalid-message' and authenticated:error['message']=1
            if self.mutation=='authenticated-invalid-errors' and authenticated:error['errors']=None
            self.respond(422,error,cookie);return
        if 'city311_session' in self.cookies():type(self).preference=language
        self.respond(200,{'language':language},'city311_language='+language+'; Path=/; HttpOnly; SameSite=Lax')
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length','0')))
        if self.path=='/api/v1/accounts':self.respond(202,{'status':'accepted'})
        else:self.respond(200,{'actor_id':'actor'},'city311_session=session; Path=/; HttpOnly; SameSite=Lax')

class Tests(unittest.TestCase):
    def test_rfc3339_accepts_go_nanoseconds_and_rejects_invalid_dates(self):
        self.assertTrue(module.timestamp('2026-10-14T07:43:13.23172559Z'))
        self.assertTrue(module.timestamp('2026-10-14T07:43:13.123456789+08:00'))
        self.assertTrue(module.timestamp('2026-10-14T07:43:13.1Z'))
        self.assertFalse(module.timestamp('2026-02-30T07:43:13Z'))
        self.assertFalse(module.timestamp('2026-10-14T07:43:13'))
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=cls.server.serve_forever,daemon=True).start()
        cls.url='http://127.0.0.1:'+str(cls.server.server_port)
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
    def setUp(self):Handler.mutation='';Handler.preference='EN'
    def test_allowed_public_matrix_passes(self):
        result=module.Matrix(self.url,{}).run()
        self.assertEqual(result['status'],'PASS',[item for item in result['checks'] if item['status']!='PASS'])
        ids=[item['id'] for item in result['checks']]
        self.assertEqual(len(ids),len(set(ids)))
    def test_invalid_language_may_resend_an_unchanged_cookie(self):
        Handler.mutation='invalid-cookie-resend';matrix=module.Matrix(self.url,{});matrix.language()
        self.assertTrue(all(item['status']=='PASS' for item in matrix.checks),[item for item in matrix.checks if item['status']=='FAIL'])
    def test_authenticated_invalid_language_cannot_replace_cookie(self):
        Handler.mutation='authenticated-invalid-cookie';matrix=module.Matrix(self.url,{});matrix.language()
        self.assertTrue(any(item['id'].startswith('language.account.unchanged.') and item['id'].endswith('.cookie') and item['status']=='FAIL' for item in matrix.checks))
    def test_authenticated_invalid_language_keeps_exact_error_contract(self):
        for mutation in ('authenticated-invalid-code','authenticated-invalid-message','authenticated-invalid-errors'):
            with self.subTest(mutation=mutation):
                Handler.mutation=mutation;matrix=module.Matrix(self.url,{});matrix.language()
                self.assertTrue(any(item['id'].startswith('language.account.invalid.') and item['id'].endswith('.validation') and item['status']=='FAIL' for item in matrix.checks))
    def test_invalid_language_cannot_change_cookie_attributes(self):
        Handler.mutation='invalid-cookie-attributes';matrix=module.Matrix(self.url,{});matrix.language()
        self.assertTrue(any(item['id']=='preference.invalid.REQUIRED.no-cookie-write' and item['status']=='FAIL' for item in matrix.checks))
    def test_wrong_label_is_rejected(self):
        Handler.mutation='label';matrix=module.Matrix(self.url,{});matrix.public_matrix()
        self.assertTrue(any(item['id'].endswith('.DRAFT.label') and item['status']=='FAIL' for item in matrix.checks))
    def test_duplicate_status_cannot_mask_missing_status(self):
        Handler.mutation='duplicate';matrix=module.Matrix(self.url,{});matrix.public_matrix()
        self.assertTrue(any(item['id'].endswith('.service_request_status.values') and item['status']=='FAIL' for item in matrix.checks))
    def test_locale_cannot_replace_language(self):
        Handler.mutation='locale';matrix=module.Matrix(self.url,{});matrix.language()
        self.assertTrue(any(item['id']=='language.locale-ignored.help.selected' and item['status']=='FAIL' for item in matrix.checks))

if __name__=='__main__':unittest.main()
