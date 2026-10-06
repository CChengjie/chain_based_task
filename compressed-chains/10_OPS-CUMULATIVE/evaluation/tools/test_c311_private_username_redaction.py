#!/usr/bin/env python3
"""Run actual shell redactors on Compose credential metadata; no product score credit."""
import json, pathlib, re, subprocess, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]

class PrivateUsernameRedaction(unittest.TestCase):
 def redact(self, function, value):
  source=(ROOT/'run.sh').read_text()
  match=re.search(r'^'+re.escape(function)+r'\(\) \{\n[\s\S]*?^\}',source,re.M)
  self.assertIsNotNone(match)
  return subprocess.run(['bash','-c',match.group(0)+'\n'+function],input=value,text=True,capture_output=True,check=True).stdout
 def test_actual_compose_json_masks_only_private_fixture_username(self):
  value={'services':{'c311-customer-mock':{'environment':{'C311_SMTP_FAULT_USERNAME':'owned-smtp-regression-private-user','MAIL_SMTP_USERNAME':'owned-city-private-user','C311_SMTP_FAULT_PASSWORD':'owned-smtp-regression-private-password','BENCHMARK_RUN_ID':'owned-run'}}},'username':'resident-business-name','metrics_username':'published-metrics-identifier','record':{'username':'staff-business-name'}}
  result=json.loads(self.redact('redact_json',json.dumps(value)))
  environment=result['services']['c311-customer-mock']['environment']
  self.assertEqual(environment['C311_SMTP_FAULT_USERNAME'],'<REDACTED>')
  self.assertEqual(environment['MAIL_SMTP_USERNAME'],'<REDACTED>')
  self.assertEqual(environment['C311_SMTP_FAULT_PASSWORD'],'<REDACTED>')
  self.assertEqual(environment['BENCHMARK_RUN_ID'],'owned-run')
  self.assertEqual(result['username'],'resident-business-name')
  self.assertEqual(result['metrics_username'],'published-metrics-identifier')
  self.assertEqual(result['record']['username'],'staff-business-name')
 def test_actual_text_redactor_masks_json_and_environment_assignment(self):
  value='{"C311_SMTP_FAULT_USERNAME":"owned-smtp-regression-private-user","username":"resident-business-name"}\nC311_SMTP_FAULT_USERNAME=owned-smtp-regression-private-user\nMAIL_SMTP_USERNAME=owned-city-private-user\nusername=resident-business-name\n'
  result=self.redact('redact',value)
  self.assertNotIn('owned-smtp-regression-private-user',result)
  self.assertNotIn('owned-city-private-user',result)
  self.assertIn('"username":"resident-business-name"',result)
  self.assertIn('username=resident-business-name',result)
 def test_omission_json_keeps_case_identity_and_business_username(self):
  value={'assertion_id':'late-current.case','case_id':'late-current','C311_SMTP_FAULT_USERNAME':'owned-smtp-regression-private-user','MAIL_SMTP_USERNAME':'owned-city-private-user','username':'resident-business-name'}
  result=json.loads(self.redact('redact_omission_json',json.dumps(value)))
  self.assertEqual(result['assertion_id'],value['assertion_id']);self.assertEqual(result['case_id'],value['case_id'])
  self.assertEqual(result['MAIL_SMTP_USERNAME'],'<REDACTED>');self.assertEqual(result['C311_SMTP_FAULT_USERNAME'],'<REDACTED>');self.assertEqual(result['username'],'resident-business-name')

if __name__=='__main__':unittest.main()
