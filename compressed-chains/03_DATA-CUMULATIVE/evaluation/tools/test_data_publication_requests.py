import json
from pathlib import Path
import re
import unittest

E=Path(__file__).resolve().parents[1]


class DataPublicationRequestsTests(unittest.TestCase):
    def test_success_uses_current_version_after_each_draft_and_negative_remains_missing(self):
        cases=json.loads((E/'config/cases.json').read_text())['cases']
        for case in cases:
            if not case['id'].startswith('cov90-sys-publication-'):continue
            version=1;saved={}
            for step in case['steps']:
                request=step['request'];ids=[a['id'] for a in step['assertions']]
                for capture in step.get('captures',[]):
                    if capture['path']=='.version':saved[capture['key']]=version
                header=request.get('headers',{}).get('If-Match')
                if any('missing-ifmatch' in identifier for identifier in ids):
                    self.assertIsNone(header)
                elif request['method'] in ('PATCH','POST') and not request['path'].endswith('/preview') and not any('stale-ifmatch' in identifier for identifier in ids):
                    match=re.fullmatch(r'"\{\{saved\.([^}]+)\}\}"',header or '')
                    self.assertIsNotNone(match,(case['id'],ids,header))
                    self.assertEqual(saved[match[1]],version,(case['id'],ids))
                    version+=1


if __name__=='__main__':unittest.main()
