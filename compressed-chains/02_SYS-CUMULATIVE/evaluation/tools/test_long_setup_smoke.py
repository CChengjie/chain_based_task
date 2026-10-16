import copy
import unittest
import smoke_long_setup as smoke

class Tests(unittest.TestCase):
    def receipt(self):
        return {'status':'SETUP_ONLY','lifetimes_seconds':{'reset':900,'link':900,'idle_session':1800,'absolute_session':28800,'attachment_receipt':3600},
                'checks':[{'id':name,'status':'PASS'} for name in sorted(smoke.SETUP_IDS)]+[{'id':'attachment.owner.before','status':'NOT_RUN'}]}

    def test_all_eleven_setups_do_not_claim_lifetime_pass(self):
        setup,pending=smoke.checked_smoke(self.receipt());self.assertEqual(len(setup),11);self.assertEqual(pending,1)

    def test_pass_or_shortened_clock_is_not_a_setup_receipt(self):
        receipt=self.receipt();receipt['status']='PASS'
        with self.assertRaises(ValueError):smoke.checked_smoke(receipt)
        receipt=self.receipt();receipt['lifetimes_seconds']['absolute_session']=8
        with self.assertRaises(ValueError):smoke.checked_smoke(receipt)

    def test_missing_duplicate_or_failed_setup_cannot_pass(self):
        for operation in ('missing','duplicate','failed'):
            receipt=self.receipt()
            if operation=='missing':receipt['checks'].pop(0)
            elif operation=='duplicate':receipt['checks'][1]=copy.deepcopy(receipt['checks'][0])
            else:receipt['checks'][0]['status']='FAIL'
            with self.assertRaises(ValueError):smoke.checked_smoke(receipt)

    def test_expiry_execution_cannot_be_smuggled_into_setup_only(self):
        for status in ('PASS','FAIL','INFRA_ERROR'):
            receipt=self.receipt();receipt['checks'][-1]['status']=status
            with self.assertRaises(ValueError):smoke.checked_smoke(receipt)

if __name__=='__main__':unittest.main()
