import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('sys_mail_probe',Path(__file__).resolve().parents[1]/'runtime/sys_mail_probe.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class MailProtocolEvidenceTests(unittest.TestCase):
    def protocol_receipt(self,delays=(1.123456789,5.234567891)):
        raw={};sensitive=['private-smtp-user','private-smtp-password','private-mail-body']
        class Observer:
            def __init__(self,context):self.code=None
            def start(self):pass
            def close(self):pass
            def mode(self,code,recipient):
                self.code=code;sensitive.append(recipient)
                start=12345.123456789
                samples=[]
                for index in range(3 if code in (421,451) else 1):
                    reply_at=start+.123456789
                    samples.append({'connection':index+4,'started':start,'recipient_sha256':[hashlib.sha256(recipient.lower().encode()).hexdigest()],
                                    'tls':True,'authenticated':True,'accepted':code==250,
                                    'username':sensitive[0],'password':sensitive[1],'body':sensitive[2],'recipient':recipient,
                                    'replies':[{'code':220,'at':start+.012345678,'text':sensitive[1]},
                                               {'code':code,'at':reply_at,'text':sensitive[2]}]})
                    if index<len(delays):start=reply_at+delays[index]
                raw[code]=samples
            def events(self):return raw[self.code]
        with patch.object(module,'ProtocolObserver',Observer),patch.object(module,'staff',return_value=object()),patch.object(module.time,'sleep'):
            probe=module.MailProbe('http://127.0.0.1',{'env':{'MAIL_SMTP_USERNAME':sensitive[0],'MAIL_SMTP_PASSWORD':sensitive[1]}})
            probe.send=lambda client,payload:{'delivery_id':'private-delivery-id'}
            def settled(client,delivery_id):
                code=list(raw)[-1]
                return {'delivery_state':'ACCEPTED' if code==250 else 'FAILED','attempts':len(raw[code]),'terminal_outcome':str(code)}
            probe.settled=settled
            for name in ('notifications','normal','scope','outage'):setattr(probe,name,lambda:None)
            receipt=probe.run()
        return receipt,raw,sensitive

    def test_every_protocol_retains_unrounded_attributed_samples(self):
        receipt,raw,_=self.protocol_receipt()
        self.assertEqual(receipt['status'],'PASS')
        owners=set()
        for code,events in raw.items():
            check=next(row for row in receipt['checks'] if row['id']=='protocol.'+str(code)+'.observed')
            self.assertIsInstance(check['actual'],dict)
            actual=check['actual']
            self.assertEqual(actual['clock'],'SMTP observer time.monotonic; seconds')
            self.assertEqual(actual['protocol_code'],code)
            self.assertEqual(len(actual['samples']),len(events))
            for index,(sample,event) in enumerate(zip(actual['samples'],events),1):
                self.assertEqual(sample['attempt_index'],index)
                self.assertEqual(sample['connection_index'],event['connection'])
                self.assertEqual(sample['started_monotonic_seconds'],event['started'])
                owner=module.digest({'protocol_code':code,'recipient_sha256':event['recipient_sha256']})
                self.assertEqual(sample['sample_owner_sha256'],owner)
                owners.add(owner)
                self.assertEqual(sample['replies'],[{'reply_index':i,'code':reply['code'],'at_monotonic_seconds':reply['at']} for i,reply in enumerate(event['replies'],1)])
        self.assertEqual(len(owners),5)

    def test_public_samples_recompute_original_intervals_and_status(self):
        for delays,expected in (((1.123456789,5.234567891),'PASS'),((.7,5.2),'FAIL'),((2.717,5.788),'FAIL')):
            with self.subTest(delays=delays):
                receipt,raw,_=self.protocol_receipt(delays)
                for code in (421,451):
                    actual=next(row['actual'] for row in receipt['checks'] if row['id']=='protocol.'+str(code)+'.observed')
                    self.assertIsInstance(actual,dict)
                    projected=[{'started':sample['started_monotonic_seconds'],'replies':[{'at':reply['at_monotonic_seconds'],'code':reply['code']} for reply in sample['replies']]} for sample in actual['samples']]
                    self.assertEqual(module.timing(projected),module.timing(raw[code]))
                    retry=next(row for row in receipt['checks'] if row['id']=='protocol.'+str(code)+'.retry-times')
                    self.assertEqual(retry['status'],expected)
                    self.assertEqual(retry['actual']['intervals_seconds'],[round(delay,3) for delay in module.timing(projected)[0]])
                    self.assertEqual(retry['actual']['tolerance_seconds'],{'early':.05,'late':1.25})

    def test_receipt_whitelist_excludes_credentials_content_and_addresses(self):
        receipt,_,sensitive=self.protocol_receipt()
        encoded=json.dumps(receipt)
        for value in sensitive+['private-delivery-id']:
            self.assertNotIn(value,encoded)
        for check in receipt['checks']:
            if check['id'].endswith('.observed'):
                self.assertIsInstance(check['actual'],dict)
                self.assertEqual(set(check['actual']),{'clock','protocol_code','samples'})
                for sample in check['actual']['samples']:
                    self.assertEqual(set(sample),{'attempt_index','connection_index','started_monotonic_seconds','sample_owner_sha256','replies'})
                    for reply in sample['replies']:self.assertEqual(set(reply),{'reply_index','code','at_monotonic_seconds'})

    def test_malformed_observer_scalars_do_not_export_private_values(self):
        self.assertTrue(callable(getattr(module,'protocol_evidence',None)),'public timing evidence projection is missing')
        for field in ('started','connection','code','at'):
            event={'connection':1,'started':12.25,'recipient_sha256':['private-address@example.test'],
                   'replies':[{'code':421,'at':12.75}]}
            (event if field in ('started','connection') else event['replies'][0])[field]='private-smtp-password'
            with self.subTest(field=field):
                with self.assertRaises(module.ProbeError) as error:module.protocol_evidence(421,[event])
                self.assertNotIn('private-smtp-password',str(error.exception))


if __name__=='__main__':unittest.main()
