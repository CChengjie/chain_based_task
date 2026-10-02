import base64,unittest
from fixture_payload import generate,MARKER
class PayloadTests(unittest.TestCase):
    def test_actual_decoded_bytes_are_one_above_limit(self):
        result=generate({'values':{'file':MARKER}},1024)
        self.assertEqual(len(base64.b64decode(result['values']['file'])),1025)
    def test_missing_marker_and_invalid_limit_rejected(self):
        for body,limit in [({},1),({'f':MARKER},0),({'f':MARKER},26214401)]:
            with self.assertRaises(ValueError):generate(body,limit)
if __name__=='__main__':unittest.main()
