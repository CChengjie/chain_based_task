#!/usr/bin/env python3
"""Exercise jq against real observed validation shapes and negative controls."""
import json,subprocess,unittest
OLD='.error == "VALIDATION_ERROR" and .errors|any(.code=="OUT_OF_RANGE" or .code=="INVALID_FORMAT")'
NEW='.error == "VALIDATION_ERROR" and (.errors|any(.code=="OUT_OF_RANGE" or .code=="INVALID_FORMAT"))'
def matches(predicate,body):
 return subprocess.run(['jq','-e',predicate],input=json.dumps(body),text=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
class Tests(unittest.TestCase):
 def test_observed_out_of_range_and_format(self):
  for code in ['OUT_OF_RANGE','INVALID_FORMAT']:
   body={'error':'VALIDATION_ERROR','errors':[{'code':code,'field':''}],'parameter':'?page_size','retryable':False}
   self.assertFalse(matches(OLD,body));self.assertTrue(matches(NEW,body))
 def test_wrong_error_code_and_empty_errors_still_rejected(self):
  for body in [{'error':'FORBIDDEN','errors':[{'code':'OUT_OF_RANGE'}]}, {'error':'VALIDATION_ERROR','errors':[{'code':'REQUIRED'}]}, {'error':'VALIDATION_ERROR','errors':[]}, {'error':'VALIDATION_ERROR','errors':None}]:
   self.assertFalse(matches(NEW,body))
if __name__=='__main__':unittest.main()
