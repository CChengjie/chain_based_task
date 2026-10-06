"""Adapter tests with intentionally malformed public responses, not product receipts."""
import unittest,tempfile,pathlib,json,threading,http.server,os,importlib.util
s=importlib.util.spec_from_file_location('probe',pathlib.Path(__file__).with_name('probe.py'));p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  cfg=self.server.config;cfg['calls']+=1;status=cfg.get('status',200);body=cfg.get('body',{});headers={}
  if cfg.get('rate') and cfg['calls']>60:status=429;body={'error':'RATE_LIMITED'};headers={'Retry-After':'60'}
  self.send_response(status)
  for k,v in headers.items():self.send_header(k,v)
  self.end_headers();self.wfile.write(body if isinstance(body,bytes) else json.dumps(body).encode())
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);self.server.config={'calls':0};self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.base='http://127.0.0.1:'+str(self.server.server_port)
  self.bind={'roles':{'integration':{'Authorization':'Bearer isolated-test'},'rate_client':{'Authorization':'Bearer fresh-local-test'},'admin':{'Authorization':'Bearer isolated-test'}},'operations':{},'fixtures':{}};self.path=pathlib.Path(self.tmp.name)/'bindings.json'
 def tearDown(self):self.server.shutdown();self.server.server_close();self.tmp.cleanup()
 def probe(self):
  self.path.write_text(json.dumps(self.bind));return p.Probe(self.base,{'env':{'EVAL_LATE_BINDINGS':str(self.path)}})
 def test_unknown_operation_blocked(self):
  with self.assertRaises(p.Blocked):self.probe().call('report_create')
  self.assertEqual(self.server.config['calls'],0)
 def test_source_channel_filter_rejects_ignored_filter(self):
  from unittest.mock import patch
  self.bind['fixtures']['audit_filter_source_channel']={'matching_id':'actual-event','query':'?source_channel=api','excluded_query':'?source_channel=cli'}
  probe=self.probe()
  with patch.object(probe,'ids',side_effect=[['actual-event'],[]]):
   probe.scenario({'kind':'audit_filter','field':'source_channel'})
  with patch.object(probe,'ids',side_effect=[['actual-event'],['actual-event']]):
   with self.assertRaises(AssertionError):probe.scenario({'kind':'audit_filter','field':'source_channel'})
 def test_fixed_error_positive_negative(self):
  self.server.config.update(status=400,body={'error':'INVALID_PAGE_TOKEN'});scenario={'kind':'integration_error','suffix':'?page_token=x','status':400,'error':'INVALID_PAGE_TOKEN'};self.probe().scenario(scenario)
  self.server.config['body']={'error':'OTHER'}
  with self.assertRaises(AssertionError):self.probe().scenario(scenario)
 def test_missing_auth_blocked(self):
  self.bind['roles']={}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'integration_size','n':1})
 def test_page_size_overflow(self):
  self.server.config['body']={'items':[{},{}]}
  with self.assertRaises(AssertionError):self.probe().scenario({'kind':'integration_size','n':1})
 def test_rate_actual_requests(self):
  self.bind['fixtures']['fresh_rate_client']={'isolated':True};self.server.config.update(rate=True,body={'items':[]});self.probe().scenario({'kind':'integration_rate'});self.assertEqual(self.server.config['calls'],61)
 def test_csv_real_quoting_utf8_crlf(self):
  self.bind['operations']['report_csv']={'path':'/report.csv'};self.bind['fixtures']['csv']={'header':['name','instant'],'escaping_values':['A,"B"\nC','中文'],'timestamp_columns':[1]};self.server.config['body']='name,instant\r\n"A,""B""\nC",2026-01-01T00:00:00Z\r\n中文,2026-01-02T00:00:00Z\r\n'.encode()
  # RFC4180 permits embedded quoted LF; all record separators must be CRLF.
  self.server.config['body']=self.server.config['body'].replace(b'B""\nC',b'B""\r\nC');self.bind['fixtures']['csv']['escaping_values'][0]='A,"B"\r\nC';self.probe().scenario({'kind':'csv'})
  self.server.config['body']=self.server.config['body'].replace(b'\r\n',b'\n')
  with self.assertRaises(AssertionError):self.probe().scenario({'kind':'csv'})
 def test_non_vacuous_audit_secrecy(self):
  self.bind['fixtures']['audit_secrecy']={'canaries':['password-canary']};self.server.config['body']={'items':[]}
  with self.assertRaises(AssertionError):self.probe().scenario({'kind':'audit_secrecy'})
  self.server.config['body']={'items':[{'metadata':'password-canary'}]}
  with self.assertRaises(AssertionError):self.probe().scenario({'kind':'audit_secrecy'})
 def test_fed_empty_or_partial_claim_expectations_blocked(self):
  self.bind['fixtures']['fed_claims']={'login':{},'expected_claims':{},'claim_mappings':{}}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'fed_claims'})
  self.assertEqual(self.server.config['calls'],0)
 def test_fed_missing_hidden_subject_capability_blocked(self):
  claims={'sub':'subject-stable','email':'actor@example.test','email_verified':True,'name':'Actor','actor_type':'staff','department_codes':['D1'],'district_codes':['Z1'],'roles':['service_agent']}
  mappings={k:k for k in claims};mappings['sub']={'operation':'provider_subject_binding','field':'provider_subject'}
  self.bind['fixtures']['fed_claims']={'login':{},'expected_claims':claims,'claim_mappings':mappings}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'fed_claims'})
  self.assertEqual(self.server.config['calls'],0)
 def test_complete_claims_actual_observation_and_mutant(self):
  claims={'sub':'subject-stable','email':'actor@example.test','email_verified':True,'name':'Actor','actor_type':'staff','department_codes':['D1'],'district_codes':['Z1'],'roles':['service_agent']}
  self.bind['fixtures']['fed_claims']={'login':{},'expected_claims':claims,'claim_mappings':{k:k for k in claims}}
  self.bind['operations'].update({'fed_login':{'method':'GET','path':'/login'},'profile':{'path':'/profile'}})
  self.server.config['body']={**claims,'actor_id':'opaque-id'}
  self.probe().scenario({'kind':'fed_claims'})
  self.server.config['body']['email_verified']=1
  with self.assertRaises(AssertionError):self.probe().scenario({'kind':'fed_claims'})
 def test_report_empty_definition_blocked_before_mutation(self):
  self.bind['fixtures']['report']={'definition':{},'creator_id':'creator'}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'report_definition'})
  self.assertEqual(self.server.config['calls'],0)
 def test_deletion_empty_privacy_partition_blocked(self):
  self.bind['fixtures']['deletion']={'identifying_values':[],'record_ids':[],'audit_ids':[]}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'delete'})
  self.assertEqual(self.server.config['calls'],0)
 def test_scope_identical_ids_blocked(self):
  self.bind['fixtures']['scope']={'allowed_id':'same','denied_id':'same','protected_canary':'secret'}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'scope'})
  self.assertEqual(self.server.config['calls'],0)
 def test_empty_secrecy_and_order_partitions_not_pass(self):
  self.bind['fixtures']['audit_secrecy']={'canaries':[]}
  with self.assertRaises(p.Blocked):self.probe().scenario({'kind':'audit_secrecy'})
  self.bind['fixtures']['report']={'ids':{}};self.bind['operations']['report_run']={'path':'/run'};self.server.config['body']={'rows':[]}
  with self.assertRaises(AssertionError):self.probe().scenario({'kind':'report_order'})
if __name__=='__main__':unittest.main()
