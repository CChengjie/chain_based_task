import csv
import io
import http.server
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import urllib.parse
from unittest.mock import patch

RUNTIME = Path(os.environ.get('C311_TEST_RUNTIME',str(Path(__file__).resolve().parents[1]/'runtime')))
sys.path.insert(0, str(RUNTIME))
import secret_registry as registry
import sentinel_scan


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.private = self.root/'dynamic-secrets'
        self.evidence = self.root/'evidence';self.evidence.mkdir()
        self.base = 'http://127.0.0.1:1234'

    def record(self, path, body, status=200, method='GET', request=None, headers=None, source=None):
        raw = body if isinstance(body,bytes) else json.dumps(body).encode()
        return registry.record_http(self.private,self.base,method,self.base+path,
                                    json.dumps(request).encode() if request else None,[],status,raw,headers or [],source_file=source)

    def scan(self, outputs=None):
        return sentinel_scan.scan(outputs or [],{},self.evidence,self.private)

    def test_data_session_csrf_can_be_read_repeatedly_but_not_copied_to_other_output(self):
        token='data-session-csrf-private-value'
        for _ in range(2):
            self.record('/api/v1/session',{'actor_id':'opaque-account','csrf_token':token})
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/api/v1/account/profile',{'csrf_token':token})
        log=self.root/'app.log';log.write_text(token)
        self.assertEqual(self.scan([{'path':str(log),'source':'application_log'}])['product_hit_count'],2)

    def test_data_anonymous_or_failed_session_does_not_allow_csrf_disclosure(self):
        for body,status in [({'csrf_token':'anonymous-csrf-value'},200),({'actor_id':'a','csrf_token':'failed-csrf-value'},401)]:
            self.record('/api/v1/session',body,status)
        self.assertEqual(self.scan()['product_hit_count'],2)

    def test_data_sink_secret_is_in_runtime_confidential_values(self):
        self.assertIn('GATEWAY_SINK_SECRET',registry.RUNTIME_SECRETS)

    def test_link_exact_issuance_field_and_no_other_field_exception(self):
        token='link-issued-secret-value'
        self.record('/api/v1/auth/oidc/callback',{'link_pending':True,'link_token':token})
        self.assertEqual(self.scan()['raw_hit_count'],0)
        self.record('/api/v1/account/profile',{'link_token':token})
        result=self.scan();self.assertEqual(result['product_hit_count'],1)
        self.assertNotIn(token,json.dumps(result))

    def test_copy_in_same_response_is_detected(self):
        token='link-issued-secret-value'
        self.record('/api/v1/auth/oidc/callback',{'link_pending':True,'link_token':token,'debug':{'raw':token}})
        self.assertEqual([h['location'] for h in self.scan()['hits']],['/debug/raw'])

    def test_reissued_value_is_not_exempt(self):
        body={'link_pending':True,'link_token':'reissued-link-secret-value'}
        self.record('/api/v1/auth/oidc/callback',body)
        self.record('/api/v1/auth/oidc/callback',body)
        self.assertEqual(self.scan()['product_hit_count'],1)

    def test_duplicate_json_key_cannot_hide_issuance_copy(self):
        self.record('/api/v1/auth/oidc/callback',b'{"link_pending":true,"link_token":"duplicate-token-secret","link_token":"duplicate-token-secret"}')
        self.assertGreater(self.scan()['product_hit_count'],0)

    def test_attachment_and_rotation_require_exact_status_method_path(self):
        self.record('/api/v1/portal/attachments',{'attachment_token':'new-attachment-token'},201,'POST')
        self.record('/api/v1/admin/integrations/MAIL/rotate',{'credential':'new-rotation-credential'},200,'POST')
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/api/v1/admin/integrations/MAIL',{'credential':'new-rotation-credential'})
        self.record('/api/v1/portal/attachments',{'attachment_token':'wrong-status-token'},200,'POST')
        self.assertEqual(self.scan()['product_hit_count'],2)

    def test_request_password_is_scanned_in_log_and_public_evidence(self):
        secret='new-reset-password-secret'
        self.record('/api/v1/auth/password-reset/confirm',{},200,'POST',{'new_password':secret})
        log=self.root/'application.log';log.write_text('password='+secret)
        (self.evidence/'report.txt').write_text(secret)
        result=self.scan([{'path':str(log),'source':'application_log'}])
        self.assertEqual(result['product_hit_count'],1)
        self.assertEqual(result['evidence_hit_count'],1)
        self.assertNotIn(secret,json.dumps(result))

    def test_non_product_origin_and_duplicate_source_are_not_observed(self):
        args=(self.private,self.base,'GET','http://127.0.0.1:9999/api',None,[],200,b'{"secret":"fixture-secret-value"}',[])
        self.assertIsNone(registry.record_http(*args))
        self.assertFalse(self.private.exists())
        raw=self.root/'response';raw.write_text('{"attachment_token":"unique-attachment-secret"}')
        for _ in range(2):self.record('/api/v1/portal/attachments',raw.read_bytes(),201,'POST',source=str(raw))
        result=self.scan([{'path':str(raw),'source':'product_response'}])
        self.assertEqual(result['scanned_files'],1)
        self.assertEqual(result['product_hit_count'],0)
        for file in self.private.iterdir():
            self.assertEqual(stat.S_IMODE(file.stat().st_mode),0o600)
        self.assertEqual(stat.S_IMODE(self.private.stat().st_mode),0o700)

    def test_session_cookie_transport_does_not_exempt_body_copy(self):
        token='private-session-cookie-token'
        self.record('/api/v1/session',{'actor_id':'a'},headers=[('Set-Cookie','city311_session='+token+'; Path=/; HttpOnly')])
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/api/v1/session',{'debug':token})
        self.assertEqual(self.scan()['product_hit_count'],1)

    def test_existing_configured_secret_is_not_a_new_rotation_credential(self):
        secret='already-configured-mail-secret'
        with patch.dict(os.environ,{'MAIL_SMTP_PASSWORD':secret}):
            self.record('/api/v1/admin/integrations/MAIL/rotate',{'credential':secret},200,'POST')
        self.assertGreater(self.scan()['product_hit_count'],0)

    def test_redaction_does_not_replace_short_invalid_input_inside_other_words(self):
        self.record('/api/v1/accounts',{},422,'POST',{'password':'a','new_password':'private-password-value'})
        redacted=registry.redact('{"a":"abc","error":"a","password":"a","debug":"private-password-value"}',self.private)
        body=json.loads(redacted)
        self.assertEqual(body['a'],'abc')
        self.assertEqual(body['error'],'a')
        self.assertEqual(body['password'],'[REDACTED_RUNTIME_SECRET]')
        self.assertEqual(body['debug'],'[REDACTED_RUNTIME_SECRET]')

    def test_short_invalid_token_is_not_confused_with_ordinary_business_value(self):
        self.record('/api/v1/auth/account-link/confirm',{'error':'VALIDATION_ERROR'},422,'POST',{'link_token':'1'})
        self.record('/api/v1/public/content',{'id':'1','version':1,'title':'Item 1'})
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/api/v1/account/profile',{'link_token':'1'})
        self.assertEqual(self.scan()['product_hit_count'],1)

    def test_page_cursors_are_not_registered_as_stored_secrets(self):
        cursor='public-pagination-cursor-not-a-credential'
        self.record('/api/v1/staff/audit?page_token='+cursor,{'next_page_token':cursor},request={'page_token':cursor})
        self.assertNotIn(cursor,{item['value'] for item in registry.load_registry(self.private)})
        self.assertEqual(self.scan()['product_hit_count'],0)

    def test_short_password_only_matches_credential_headers(self):
        self.record('/api/v1/accounts',{},422,'POST',{'password':'1'})
        self.record('/healthz',{},headers=[('Content-Length','1'),('X-Count','1')])
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/healthz',{},headers=[('Authorization','Bearer 1')])
        self.assertEqual(self.scan()['product_hit_count'],1)

    def test_low_entropy_invalid_password_is_not_a_global_substring(self):
        value='x'*32
        self.record('/api/v1/accounts',{},422,'POST',{'password':value})
        self.record('/public',{'padding':value,'password':value})
        self.assertEqual([hit['location'] for hit in self.scan()['hits']],['/password'])
        output=registry.redact(json.dumps({'padding':value,'password':value}),self.private)
        self.assertEqual(json.loads(output),{'padding':value,'password':'[REDACTED_RUNTIME_SECRET]'})

    def test_short_values_do_not_corrupt_hit_locations_or_jsonl_structure(self):
        secret='independent-long-runtime-password'
        self.record('/api/v1/accounts',{},422,'POST',{'password':'x','new_password':secret})
        self.record('/public',{'next_page_token':secret})
        self.assertEqual([hit['location'] for hit in self.scan()['hits']],['/next_page_token'])
        source='{"next_page_token":null,"password":"x"}\n{"status":"PASS","password":"x"}\n'
        redacted=registry.redact(source,self.private)
        rows=[json.loads(line) for line in redacted.splitlines()]
        self.assertIsNone(rows[0]['next_page_token'])
        self.assertEqual([row['password'] for row in rows],['[REDACTED_RUNTIME_SECRET]']*2)

    def test_short_secret_in_duplicate_sensitive_member_still_detected(self):
        self.record('/api/v1/accounts',{},422,'POST',{'password':'x'})
        self.record('/public',b'{"next":"x","next":"x"}')
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/public',b'{"password":"x","password":"safe"}')
        hits=[hit for hit in self.scan()['hits'] if hit['sentinel_sha256']==hashlib.sha256(b'x').hexdigest()]
        self.assertEqual(len(hits),1)

    def test_short_header_redaction_preserves_cookie_name_and_ordinary_headers(self):
        self.record('/api/v1/accounts',{},422,'POST',{'password':'1'})
        source='Content-Length: 1\nSet-Cookie: city311_session=1; Path=/\nAuthorization: Bearer 1\n'
        redacted=registry.redact(source,self.private)
        self.assertIn('Content-Length: 1',redacted)
        self.assertIn('city311_session=[REDACTED_RUNTIME_SECRET]',redacted)
        self.assertIn('Authorization: Bearer [REDACTED_RUNTIME_SECRET]',redacted)

    def test_raw_header_and_jsonl_short_credential_detection(self):
        self.record('/api/v1/accounts',{},422,'POST',{'password':'1'})
        raw=self.root/'headers';raw.write_text('Content-Length: 1\nAuthorization: Bearer 1\n')
        log=self.root/'log';log.write_text('{"counter":"1"}\n{"password":"1"}\n')
        result=self.scan([{'path':str(raw),'source':'http_headers'},{'path':str(log),'source':'application_log'}])
        self.assertEqual(result['product_hit_count'],2)

    def test_public_json_redaction_preserves_escaped_secret_structure(self):
        secret='long-credential-with-backslash\\suffix'
        self.record('/api/v1/accounts',{},422,'POST',{'password':secret})
        result=json.loads(registry.redact(json.dumps({'debug':secret}),self.private))
        self.assertEqual(result['debug'],'[REDACTED_RUNTIME_SECRET]')

    def test_raw_header_index_is_deduplicated_but_non_cookie_copies_fail(self):
        raw=self.root/'body';raw.write_text('{}')
        headers=self.root/'headers';headers.write_text('Set-Cookie: city311_session=private-cookie-token; Path=/\n')
        registry.record_http(self.private,self.base,'GET',self.base+'/api/v1/session',None,[],200,b'{}',
                             [('Set-Cookie','city311_session=private-cookie-token; Path=/')],
                             source_file=str(raw),source_headers_file=str(headers))
        result=self.scan([{'path':str(raw),'source':'http_response'},{'path':str(headers),'source':'http_headers'}])
        self.assertEqual(result['raw_hit_count'],0)
        self.assertEqual(result['scanned_files'],1)
        self.record('/healthz',{},headers=[('X-Debug','private-cookie-token')])
        self.assertEqual(self.scan()['product_hit_count'],1)

    def test_saml_form_registers_encoded_and_decoded_assertion(self):
        assertion='<Assertion>private-identity-assertion</Assertion>'
        encoded=base64.b64encode(assertion.encode()).decode()
        body=urllib.parse.urlencode({'SAMLResponse':encoded}).encode()
        registry.record_http(self.private,self.base,'POST',self.base+'/api/v1/auth/saml/callback',body,
                             [('Content-Type','application/x-www-form-urlencoded')],200,b'{}',[])
        values={item['value'] for item in registry.load_registry(self.private)}
        self.assertTrue({assertion,encoded}<=values)
        self.record('/api/v1/account/profile',{'debug':assertion})
        self.assertEqual(self.scan()['product_hit_count'],1)

    def test_observer_preserves_http_errors_redirects_and_cookie_headers(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                self.send_response(302 if self.path=='/redirect' else 422)
                self.send_header('Location','/failure')
                self.send_header('Set-Cookie','city311_session=server-session-secret; Path=/')
                self.end_headers();self.wfile.write(b'{"error":"VALIDATION_ERROR"}')
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base='http://127.0.0.1:'+str(server.server_port)
        registry.install_http_observer()
        with patch.dict(os.environ,{'C311_SECRET_REGISTRY_DIR':str(self.private),'C311_PRODUCT_BASE_URL':base}):
            with self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.build_opener(urllib.request.ProxyHandler({})).open(base+'/redirect')
            self.assertEqual(error.exception.code,422)
            self.assertEqual(json.loads(error.exception.read()),{'error':'VALIDATION_ERROR'})
            self.assertIn('city311_session=',error.exception.headers.get('Set-Cookie'))
        self.assertEqual(self.scan()['scanned_files'],2)
        self.assertEqual(self.scan()['product_hit_count'],0)


class StreamRegressionTests(unittest.TestCase):
    setUp = Tests.setUp
    record = Tests.record
    scan = Tests.scan
    def test_escaped_streams_duplicate_members_names_and_metrics_are_detected(self):
        secret = 'synthetic-secret-quote"-slash\\-unicode-雪-amp&-path/~'
        encoded = json.dumps(secret).replace('&', '\\u0026').replace('/', '\\/')
        cases = {
            'jsonl': '{"message":"safe"}\n{"unsafe":'+encoded+'}\n',
            'pretty-stream': '{\n  "message": "safe"\n}\n{\n  "unsafe": '+encoded+'\n}',
            'duplicate': '{"unsafe":'+encoded+',"unsafe":"ordinary"}',
            'discarded-parent': '{"data":{"unsafe":'+encoded+'},"data":{}}',
            'decoded-member': '{'+encoded+':"ordinary"}',
            'array': '["safe",{"nested":['+encoded+']}]',
            'metrics': 'requests_total{route='+encoded+'} 1\n',
            'mixed-log': 'event begin\n{\n "unsafe": '+encoded+'\n}\nevent end\n',
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                raw = self.root/(name+'.log');raw.write_text(text)
                result = sentinel_scan.scan([{'path':str(raw),'source':'application_log'}], {'password':secret}, self.root/'absent')
                self.assertGreater(result['product_hit_count'], 0)
                self.assertNotIn(secret, json.dumps(result))
                public = self.evidence/(name+'.log')
                public.write_text(registry.redact_entries(text,[{'value':secret,'match':registry.match_mode(secret)}]))
                clean = sentinel_scan.scan([],{'password':secret},self.evidence)
                self.assertEqual(clean['evidence_hit_count'], 0)

    def test_duplicate_request_and_response_register_every_new_credential(self):
        for source in ('request','response'):
            with self.subTest(source=source):
                early = source+'-earlier-dynamic-credential\\value'
                late = source+'-later-dynamic-credential'
                body = ('{"password":'+json.dumps(early)+',"password":'+json.dumps(late)+'}').encode()
                registry.record_http(self.private,self.base,'POST',self.base+'/api/v1/accounts',
                                     body if source=='request' else None,[],200,
                                     body if source=='response' else b'{}',[])
                values = {entry['value'] for entry in registry.load_registry(self.private)}
                self.assertTrue({early,late} <= values)
                log = self.root/(source+'.log');log.write_text('{"unsafe":'+json.dumps(early)+'}\n{"message":"safe"}\n')
                hits = self.scan([{'path':str(log),'source':'application_log'}])['hits']
                self.assertTrue(any(hit['file']==log.name for hit in hits))
                cleaned = registry.redact(log.read_text(),self.private)
                self.assertEqual(json.loads(cleaned.splitlines()[0])['unsafe'],'[REDACTED_RUNTIME_SECRET]')
                # Dropping an overwritten duplicate while publishing is safe.
                redacted = json.loads(registry.redact(body.decode(),self.private))
                self.assertEqual(redacted['password'],'[REDACTED_RUNTIME_SECRET]')

    def test_duplicate_and_stream_issuance_never_receive_an_exception(self):
        first = 'early-issued-dynamic-secret\\value'
        last = 'last-issued-dynamic-secret'
        duplicate = ('{"link_pending":true,"link_token":'+json.dumps(first)+',"link_token":'+json.dumps(last)+'}').encode()
        item = self.record('/api/v1/auth/oidc/callback',duplicate)
        self.assertEqual(item['exceptions'],[])
        self.assertTrue({first,last}<={entry['value'] for entry in registry.load_registry(self.private)})
        self.assertGreater(self.scan()['product_hit_count'],0)
        stream = self.root/'stream.jsonl'
        token = 'stream-issued-credential-secret'
        stream.write_text(json.dumps({'link_pending':True,'link_token':token})+'\n{}')
        result = sentinel_scan.scan([{'path':str(stream),'source':'product_response','exceptions':[
            {'pointer':'/link_token','sha256':hashlib.sha256(token.encode()).hexdigest()}]}],
            {'token':token},self.root/'absent')
        self.assertGreater(result['product_hit_count'],0)

    def test_exact_escaped_issuance_is_allowed_but_member_name_copy_is_not(self):
        token = 'issued-credential-quote"-slash\\-path/~'
        self.record('/api/v1/auth/oidc/callback',{'link_pending':True,'link_token':token})
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.record('/public',{token:[]})
        self.assertGreater(self.scan()['product_hit_count'],0)

    def test_short_header_values_match_precisely_in_json_streams_and_arrays(self):
        secret = 'shortX'
        self.record('/api/v1/accounts',{},422,'POST',{'password':secret})
        allowed = {'message':'ordinary shortX message','counter':secret,'nested':[secret,'ordinary']}
        self.record('/public',allowed)
        self.assertEqual(self.scan()['product_hit_count'],0)
        self.assertEqual(json.loads(registry.redact(json.dumps(allowed),self.private)),allowed)
        for name, body in (
            ('authorization',{'authorization':'Bearer '+secret}),
            ('cookie',{'cookie':'city311_session='+secret}),
            ('header-array',{'headers':[['Authorization','Bearer '+secret]]}),
            ('proxy',{'proxy_authorization':'Basic '+secret}),
        ):
            with self.subTest(name=name):
                raw=self.root/(name+'.jsonl');raw.write_text('{}\n'+json.dumps(body))
                result=self.scan([{'path':str(raw),'source':'application_log'}])
                self.assertTrue(any(hit['file']==raw.name for hit in result['hits']))
                public=self.evidence/(name+'.jsonl');public.write_text(registry.redact(raw.read_text(),self.private))
                self.assertEqual(self.scan()['evidence_hit_count'],0)
        token='x'
        source=self.root/'short-issuance.json'
        source.write_text(json.dumps({'link_token':token,'headers':[['Authorization','Bearer '+token]]}))
        result=sentinel_scan.scan([{'path':str(source),'source':'product_response','exceptions':[
            {'pointer':'/link_token','sha256':hashlib.sha256(token.encode()).hexdigest()}]}],{'token':token},self.root/'absent')
        self.assertEqual([hit['location'] for hit in result['hits']],['/headers/0/1'])

    def test_multiple_fresh_rotation_credentials_cannot_borrow_one_time_exception(self):
        item=self.record('/api/v1/admin/integrations/MAIL/rotate',
                         {'credential':'first-fresh-rotation-secret','secret':'second-fresh-rotation-secret'},200,'POST')
        self.assertEqual(item['exceptions'],[])
        self.assertGreater(self.scan()['product_hit_count'],0)

    def test_json_credential_headers_register_only_the_credential_value(self):
        self.record('/public', {'authorization':'Bearer shortX','cookie':'city311_session=shortX'})
        values={item['value'] for item in registry.load_registry(self.private)}
        self.assertIn('shortX',values)
        self.assertNotIn('Bearer shortX',values)
        self.assertNotIn('city311_session=shortX',values)
        ordinary={'message':'Example Bearer shortX text'}
        self.assertEqual(json.loads(registry.redact(json.dumps(ordinary),self.private)),ordinary)

    def test_standard_form_and_csv_outputs_are_scanned_redacted_and_private_preserved(self):
        secret='synthetic-private-quote"-slash\\-space &'
        form=urllib.parse.urlencode({'event':'ordinary','password':secret})
        registry.record_http(self.private,self.base,'POST',self.base+'/api/v1/accounts',form.encode(),
                             [('Content-Type','application/x-www-form-urlencoded')],422,b'{}',[])
        self.assertIn(secret,{item['value'] for item in registry.load_registry(self.private)})
        buffer=io.StringIO();writer=csv.writer(buffer)
        writer.writerow(['event','unsafe']);writer.writerow(['ordinary',secret])
        for name,text in [('form',form),('csv',buffer.getvalue())]:
            for envelope in (False,True):
                with self.subTest(name=name,envelope=envelope):
                    raw=self.root/(name+str(envelope)+'.raw')
                    raw.write_text(json.dumps({'body':text}) if envelope else text)
                    before=raw.read_bytes()
                    result=self.scan([{'path':str(raw),'source':'product_response'}])
                    self.assertTrue(any(hit['file']==raw.name for hit in result['hits']))
                    public=self.evidence/(name+str(envelope)+'.public')
                    public.write_text(registry.redact(raw.read_text(),self.private))
                    cleaned=json.loads(public.read_text())['body'] if envelope else public.read_text()
                    if name=='form':
                        self.assertEqual(urllib.parse.parse_qs(cleaned),{'event':['ordinary'],'password':['[REDACTED_RUNTIME_SECRET]']})
                    else:
                        self.assertEqual(list(csv.reader(io.StringIO(cleaned))),[['event','unsafe'],['ordinary','[REDACTED_RUNTIME_SECRET]']])
                    self.assertEqual(self.scan()['evidence_hit_count'],0)
                    self.assertEqual(raw.read_bytes(),before)

    def test_standard_encoded_short_values_require_explicit_credential_fields(self):
        secret='shortX'
        self.record('/api/v1/accounts',{},422,'POST',{'password':secret})
        for name,text in [('form','message=shortX&count=shortX'),('csv','message,count\r\nshortX,shortX\r\n')]:
            raw=self.root/(name+'.raw');raw.write_text(text)
            result=self.scan([{'path':str(raw),'source':'product_response'}])
            self.assertFalse(any(hit['file']==raw.name for hit in result['hits']))
            self.assertEqual(registry.redact(text,self.private),text)
        for name,text in [('form','message=shortX&password=shortX'),('csv','message,password\r\nshortX,shortX\r\n')]:
            raw=self.root/(name+'-credential.raw');raw.write_text(text)
            result=self.scan([{'path':str(raw),'source':'product_response'}])
            self.assertTrue(any(hit['file']==raw.name for hit in result['hits']))
            cleaned=registry.redact(text,self.private)
            if name=='form':self.assertEqual(urllib.parse.parse_qs(cleaned),{'message':['shortX'],'password':['[REDACTED_RUNTIME_SECRET]']})
            else:self.assertEqual(list(csv.reader(io.StringIO(cleaned))),[['message','password'],['shortX','[REDACTED_RUNTIME_SECRET]']])

    def test_pretty_stream_redaction_preserves_documents_and_plain_text(self):
        secret='long-secret-with-quotes"-backslash\\-amp&'
        self.record('/api/v1/accounts',{},422,'POST',{'password':secret})
        encoded=json.dumps(secret).replace('&','\\u0026')
        raw='before\n{\n "password": '+encoded+'\n}\n{\n "safe": 3\n}\nafter\n'
        redacted=registry.redact(raw,self.private)
        payload=redacted[len('before\n'):-len('\nafter\n')].strip()
        documents=[]
        while payload:
            document,end=json.JSONDecoder().raw_decode(payload)
            documents.append(document);payload=payload[end:].strip()
        self.assertEqual(documents,[{'password':'[REDACTED_RUNTIME_SECRET]'},{'safe':3}])
        self.assertTrue(redacted.startswith('before\n'))
        self.assertTrue(redacted.endswith('\nafter\n'))



if __name__=='__main__':unittest.main()
