import base64
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

RUNTIME=Path(__file__).resolve().parents[1]/'runtime'
spec=importlib.util.spec_from_file_location('attachment_receipts_tests',RUNTIME/'attachment_receipts.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
CAP={'schema':'city311-api-capabilities-v1','attachment_receipt_resolution':{
    'method':'POST','path':'/custom/receipt','request_field':'receipt',
    'response_fields':{'id':'identifier','filename':'name','media_type':'type','size':'length','expires_at':'expiration'},
    'errors':{'unknown':404,'expired':410,'session_required':401,'forbidden':403}}}
FILE_TEXT='independent-file-content-quote\"-bytes'
ISSUED={'token':'synthetic-private-receipt','before':0,'after':1,
        'content_sentinels':[FILE_TEXT,base64.b64encode(FILE_TEXT.encode()).decode()],'metadata':{
    'id':'attachment-1','filename':'file.txt','media_type':'text/plain','size':4,'expires_at':'2026-10-14T05:00:00Z'}}

class ReceiptTests(unittest.TestCase):
    def test_capability_is_bounded_and_allows_other_names(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'API-CAPABILITIES.json';path.write_text(json.dumps(CAP))
            cap,digest=m.load_capability(directory)
            self.assertEqual(cap['path'],'/custom/receipt');self.assertEqual(len(digest),64)
            for value in ('https://other/receipt','//other/receipt','/../outside','/receipt?cmd=x','/receipt;id'):
                changed=json.loads(json.dumps(CAP));changed['attachment_receipt_resolution']['path']=value
                path.write_text(json.dumps(changed))
                with self.assertRaises(m.ProbeError):m.load_capability(directory)
            changed=json.loads(json.dumps(CAP));changed['attachment_receipt_resolution']['shell']='touch anything'
            path.write_text(json.dumps(changed))
            with self.assertRaises(m.ProbeError):m.load_capability(directory)

    def test_outside_symlink_and_unknown_projection_are_gaps(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);candidate=root/'candidate';candidate.mkdir()
            external=root/'external.json';external.write_text(json.dumps(CAP))
            (candidate/'API-CAPABILITIES.json').symlink_to(external)
            with self.assertRaises(m.ProbeError):m.load_capability(candidate)
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            with patch.object(probe,'resolve',return_value=(200,{'unexpected':123})):
                with self.assertRaises(m.ProbeError):probe.accepted(object(),ISSUED)

    def test_alias_projection_accepts_equivalent_instant(self):
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            body={name:ISSUED['metadata'][key] for key,name in probe.capability['response_fields'].items()}
            body['expiration']='2026-10-14T13:00:00+08:00'
            with patch.object(probe,'resolve',return_value=(200,body)):probe.accepted(object(),ISSUED)
            for key,value in (('identifier','wrong-attachment'),('expiration','2026-10-14T06:00:00Z'),('body',FILE_TEXT)):
                with patch.object(probe,'resolve',return_value=(200,{**body,key:value})):
                    with self.assertRaises(AssertionError):probe.accepted(object(),ISSUED)

    def test_denial_rejects_metadata_and_wrong_authority(self):
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            for status,body,accepted in ((403,{'error':'FORBIDDEN'},True),(200,{},False),(403,{'identifier':'attachment-1'},False),(403,{'detail':ISSUED['token']},False)):
                with patch.object(probe,'resolve',return_value=(status,body)):
                    if accepted:probe.denied(object(),ISSUED,'forbidden')
                    else:
                        with self.assertRaises(AssertionError):probe.denied(object(),ISSUED,'forbidden')

    def test_metadata_aliases_and_harmless_additional_fields_are_legal(self):
        for identifier in ('content','body'):
            capability=copy.deepcopy(CAP['attachment_receipt_resolution'])
            capability['response_fields'].update(id=identifier,expires_at='message')
            with patch.object(m,'load_capability',return_value=(capability,'hash')):
                probe=m.ReceiptProbe('http://unused',{})
                body={name:ISSUED['metadata'][key] for key,name in capability['response_fields'].items()}
                with patch.object(probe,'resolve',return_value=(200,body)):
                    probe.accepted(object(),ISSUED)
                with patch.object(probe,'resolve',return_value=(403,{'error':'FORBIDDEN','message':'insufficient authority'})):
                    probe.denied(object(),ISSUED,'forbidden')
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            body={name:ISSUED['metadata'][key] for key,name in probe.capability['response_fields'].items()}
            with patch.object(probe,'resolve',return_value=(200,{**body,'body':'descriptive metadata','content':'unrelated explanation'})):
                probe.accepted(object(),ISSUED)

    def test_decoded_token_and_file_sentinels_are_rejected_in_json_keys_and_values(self):
        issued=copy.deepcopy(ISSUED);issued['token']='private-receipt-quote"-slash\\-雪'
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            metadata={name:issued['metadata'][key] for key,name in probe.capability['response_fields'].items()}
            for secret in [issued['token'],*issued['content_sentinels']]:
                for extra in ({'debug':{'copy':[secret]}},{'debug':{secret:'ordinary'}}):
                    for status in (200,403):
                        with self.subTest(status=status,kind='token' if secret==issued['token'] else 'content'):
                            body={**(metadata if status==200 else {'error':'FORBIDDEN'}),**extra}
                            with patch.object(probe,'resolve',return_value=(status,json.loads(json.dumps(body)))):
                                with self.assertRaises(AssertionError):
                                    if status==200:probe.accepted(object(),issued)
                                    else:probe.denied(object(),issued,'forbidden')

    def test_denial_metadata_requires_an_issued_binding(self):
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            for body in ({'error':'FORBIDDEN','length':4},{'error':'FORBIDDEN','type':'text/plain'},
                         {'error':'FORBIDDEN','identifier':'generic-error-reference'}):
                with patch.object(probe,'resolve',return_value=(403,body)):
                    probe.denied(object(),ISSUED,'forbidden')
            for key in ('id','filename','expires_at'):
                with self.subTest(key=key):
                    body={'error':'FORBIDDEN',probe.capability['response_fields'][key]:ISSUED['metadata'][key]}
                    with patch.object(probe,'resolve',return_value=(403,body)):
                        with self.assertRaises(AssertionError):probe.denied(object(),ISSUED,'forbidden')
            with patch.object(probe,'resolve',return_value=(403,{'error':'FORBIDDEN','expiration':'2026-10-14T13:00:00+08:00'})):
                with self.assertRaises(AssertionError):probe.denied(object(),ISSUED,'forbidden')
            with patch.object(probe,'resolve',return_value=(404,{'error':'NOT_FOUND'})):
                probe.denied(object(),{'token':'new-unknown-private-receipt'},'unknown')

    def test_stage_retains_only_private_text_and_base64_sentinels(self):
        observed={}
        def staged(client,method,path,body,headers):
            text=body.decode();filename=text.split('filename="',1)[1].split('"',1)[0]
            content=text.split('\r\n\r\n',1)[1].rsplit('\r\n--',1)[0]
            observed['content']=content
            return 201,{'attachment_token':'private-issued-token','attachment_id':'opaque-id','filename':filename,
                        'media_type':'text/plain','size':len(content.encode()),'expires_at':'2026-10-14T05:00:00Z'}
        with patch.object(m,'request',side_effect=staged):issued=m.stage(object(),'sentinel')
        self.assertEqual(issued['content_sentinels'],[observed['content'],base64.b64encode(observed['content'].encode()).decode()])
        self.assertNotIn('content_sentinels',issued['metadata'])

    def test_request_does_not_follow_redirects(self):
        self.assertIsNone(m.NoRedirect().redirect_request(None,None,302,'',{},'http://elsewhere'))

    def test_unicode_opaque_token_cannot_leak_in_error_text(self):
        with patch.object(m,'load_capability',return_value=(CAP['attachment_receipt_resolution'],'hash')):
            probe=m.ReceiptProbe('http://unused',{})
            with patch.object(probe,'resolve',return_value=(403,{'error':'FORBIDDEN','message':'private 凭据'})):
                with self.assertRaises(AssertionError):probe.denied(object(),{'token':'凭据'},'forbidden')

    def test_quick_checks_identity_after_restart_and_classifies_restart_error(self):
        actor=SimpleNamespace();probe=SimpleNamespace(declaration_sha256='hash',accepted=lambda *a:None,denied=lambda *a:None)
        with patch.object(m,'ReceiptProbe',return_value=probe),patch.object(m,'actor',return_value=(actor,'identifier','password')),patch.object(m,'stage',return_value=ISSUED),patch.object(m,'relogin') as relogin:
            result=m.quick('http://unused',{},lambda *a:None)
            self.assertEqual(result['status'],'PASS');self.assertEqual(len(result['checks']),12);relogin.assert_called_once()
            for private in [ISSUED['token'],*ISSUED['content_sentinels']]:self.assertNotIn(private,json.dumps(result))
            result=m.quick('http://unused',{},lambda *a:(_ for _ in ()).throw(m.subprocess.TimeoutExpired('restart',45)))
            self.assertEqual(result['status'],'INFRA_ERROR');self.assertTrue(result['coverage_gaps'])
            result=m.quick('http://unused',{},lambda *a:(_ for _ in ()).throw(RuntimeError('foreign restart probe unavailable')))
            self.assertEqual(result['status'],'INFRA_ERROR')

if __name__=='__main__':unittest.main()
