import http.cookiejar
import importlib.util
import io
import json
from pathlib import Path
import unittest
import urllib.request

RUNTIME=Path(__file__).resolve().parents[1]/'runtime'

class Response(io.BytesIO):
    status=200
    def __init__(self, body):super().__init__(json.dumps(body).encode())

class Opener:
    def __init__(self):self.requests=[]
    def open(self, request, **kwargs):
        self.requests.append(request)
        return Response({'actor_id':'staff-1','csrf_token':'private-csrf','version':7})

class DataHttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('data_http',RUNTIME/'data_http.py')
        cls.module=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.module)

    def test_anonymous_login_has_origin_without_session_probe(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
        request=urllib.request.Request('http://127.0.0.1:43210/api/v1/session',data=b'{}',method='POST')
        client.open(request,timeout=2)
        self.assertEqual(len(raw.requests),1)
        self.assertEqual(request.get_header('Origin'),'http://127.0.0.1:43210')
        self.assertIsNone(request.get_header('X-csrf-token'))

    def test_isolated_variant_uses_transport_base_and_configured_origin(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43211',request_origin='http://127.0.0.1:43210')
        request=urllib.request.Request('http://127.0.0.1:43211/api/v1/account/profile',data=b'{}',method='PATCH',headers={'Cookie':'city311_session=opaque'})
        request.data_version_resource='/api/v1/account/profile'
        client.open(request,timeout=2)
        self.assertEqual(request.get_header('Origin'),'http://127.0.0.1:43210')
        self.assertEqual(request.get_header('X-csrf-token'),'private-csrf')
        self.assertEqual(request.get_header('If-match'),'"7"')
        self.assertTrue(all(r.full_url.startswith('http://127.0.0.1:43211/') for r in raw.requests))

    def test_explicit_cookie_gets_session_token_before_mutation(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
        request=urllib.request.Request('http://127.0.0.1:43210/api/v1/account/profile',data=b'{}',method='PATCH',headers={'Cookie':'city311_session=opaque'})
        client.open(request,timeout=2)
        self.assertEqual(raw.requests[0].full_url,'http://127.0.0.1:43210/api/v1/session')
        self.assertEqual(raw.requests[0].get_header('Cookie'),'city311_session=opaque')
        self.assertEqual(request.get_header('X-csrf-token'),'private-csrf')
        self.assertIsNone(request.get_header('If-match'))

    def test_explicit_negative_headers_are_preserved(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
        request=urllib.request.Request('http://127.0.0.1:43210/api/v1/account/profile',data=b'{}',method='PATCH',headers={'Origin':'https://foreign.invalid','X-CSRF-Token':'wrong','If-Match':'wrong','Cookie':'city311_session=opaque'})
        client.open(request,timeout=2)
        self.assertEqual(len(raw.requests),1)
        self.assertEqual(request.get_header('Origin'),'https://foreign.invalid')
        self.assertEqual(request.get_header('X-csrf-token'),'wrong')
        self.assertEqual(request.get_header('If-match'),'wrong')

    def test_opt_out_and_bearer_and_saml_do_not_get_session_tokens(self):
        for path,headers,optout in [('/api/v1/session',{},True),('/api/v1/export/accounts',{'Authorization':'Bearer service'},False),('/api/v1/auth/saml/callback',{'Cookie':'city311_session=opaque'},False)]:
            with self.subTest(path=path):
                raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
                request=urllib.request.Request('http://127.0.0.1:43210'+path,data=b'{}',headers=headers)
                request.data_preconditions=not optout
                client.open(request,timeout=2)
                self.assertEqual(len(raw.requests),1)
                self.assertIsNone(request.get_header('X-csrf-token'))
                if optout:self.assertIsNone(request.get_header('Origin'))

    def test_city_identity_requests_are_not_modified(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
        request=urllib.request.Request('http://identity.city.example:43211/token',data=b'grant_type=client_credentials')
        client.open(request,timeout=2)
        self.assertEqual(request.header_items(),[])

    def test_version_binding_requires_explicit_success_adapter(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
        request=urllib.request.Request('http://127.0.0.1:43210/api/v1/account/profile',data=b'{}',method='PATCH')
        request.data_version_resource='/api/v1/account/profile'
        client.open(request,timeout=2)
        self.assertEqual(request.get_header('If-match'),'"7"')
        self.assertEqual(raw.requests[0].get_method(),'GET')

    def test_success_mutations_read_the_owning_resource(self):
        paths=[('PATCH','/api/v1/account/profile','/api/v1/account/profile'),
               ('POST','/api/v1/account/password','/api/v1/account/profile'),
               ('POST','/api/v1/account/login-identifier','/api/v1/account/profile'),
               ('PATCH','/api/v1/preferences/language','/api/v1/account/profile'),
               ('PATCH','/api/v1/admin/identity','/api/v1/admin/identity'),
               ('PATCH','/api/v1/admin/accounts/actor-1','/api/v1/admin/accounts/actor-1'),
               ('POST','/api/v1/admin/integrations/mail/rotate','/api/v1/admin/integrations/mail')]
        for method,path,resource in paths:
            with self.subTest(path=path):
                self.assertEqual(self.module.success_version_resource(method,path),resource)
                raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
                request=urllib.request.Request(client.base_url+path,data=b'{}',method=method)
                request.data_version_resource=self.module.success_version_resource(method,path)
                client.open(request,timeout=2)
                self.assertEqual(raw.requests[0].full_url,client.base_url+resource)
                self.assertEqual(request.get_header('If-match'),'"7"')

    def test_version_negatives_are_not_repaired(self):
        for value in ('"0"','wrong','',None):
            with self.subTest(value=value):
                raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
                headers={} if value is None else {'If-Match':value}
                request=urllib.request.Request(client.base_url+'/api/v1/admin/identity',data=b'{}',method='PATCH',headers=headers)
                if value is not None:request.data_version_resource='/api/v1/admin/identity'
                client.open(request,timeout=2)
                self.assertEqual(len(raw.requests),1)
                self.assertEqual(request.get_header('If-match'),value)

    def test_publication_and_arbitrary_paths_require_explicit_version_adapter(self):
        for method,path in [('PATCH','/api/v1/admin/content/HOME'),('POST','/api/v1/admin/content/HOME/publish'),
                            ('PATCH','/api/v1/arbitrary'),('GET','/api/v1/admin/accounts/actor-1')]:
            self.assertIsNone(self.module.success_version_resource(method,path))

    def test_prepared_shutdown_write_needs_no_reads_after_database_lock(self):
        raw=Opener();client=self.module.DataOpener(raw,'http://127.0.0.1:43210')
        request=urllib.request.Request(client.base_url+'/api/v1/preferences/language',data=b'{}',method='PATCH',headers={'Cookie':'city311_session=opaque'})
        request.data_version_resource='/api/v1/account/profile'
        client.prepare(request,timeout=2)
        self.assertEqual([r.get_method() for r in raw.requests],['GET','GET'])
        request.data_preconditions=False
        raw.requests=[]
        client.open(request,timeout=2)
        self.assertEqual([r.get_method() for r in raw.requests],['PATCH'])
        self.assertEqual(request.get_header('If-match'),'"7"')

if __name__=='__main__':unittest.main()
