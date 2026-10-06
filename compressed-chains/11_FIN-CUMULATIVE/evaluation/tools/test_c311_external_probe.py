"""Real HTTP boundary regressions for the evaluator, never product-score evidence."""
import copy, importlib.util, json, pathlib, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
EVAL=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('c311_probe',EVAL/'runtime/late/c311_ops/probe.py');probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
class Journey(unittest.TestCase):
 def setUp(self):
  self.rows=[];self.duplicate=False;self.corrupt=False;self.record=None;self.mail_at=None;self.confirmed=None;self.audit_mode="valid";self.wrong_mail_key=False
  owner=self
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def respond(self,status,data):
    raw=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(raw)
   def do_GET(self):
    if self.path=='/map-observations':self.respond(200,{'items':owner.rows})
    elif self.path=='/api/v1/service-requests/actual-id':self.respond(200,owner.record)
    elif self.path=='/audit-filtered':
     if owner.audit_mode=='400':self.respond(400,{'error':'VALIDATION_ERROR'})
     elif owner.audit_mode=='empty':self.respond(200,{'items':[]})
     elif owner.audit_mode=='foreign':self.respond(200,{'items':[{'entity_id':'other-request','event_id':'actual-audit'}]})
     else:self.respond(200,{'items':[{'entity_id':'actual-id','event_id':'actual-audit'}]})
    elif self.path=='/mail-observations':self.respond(200,{'items':[{'subject':'Actual async message','delivery_key':'wrong-key' if owner.wrong_mail_key else 'actual-mail'}] if owner.mail_at and time.monotonic()>=owner.mail_at else []})
    elif self.path=='/api/v1/staff/mail/actual-mail':self.respond(200,{'delivery_id':'actual-mail','delivery_key':'actual-mail','delivery_state':'ACCEPTED' if time.monotonic()>=owner.mail_at else 'PENDING','subject':'Actual async message'})
    else:self.respond(404,{'error':'NOT_FOUND'})
   def do_POST(self):
    body=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or '{}')
    if self.path=='/api/v1/geocode':
     mapped={'address':'Provider canonical address','latitude':42.9,'longitude':-78.8,'precision_digits':4,'provider':'BENCHMARK_MAP'}
     owner.rows.extend([mapped.copy()]*(2 if owner.duplicate else 1));self.respond(200,mapped)
    elif self.path=='/api/v1/service-requests':
     owner.confirmed=copy.deepcopy(body);owner.record={'request_id':'actual-id','status':'SUBMITTED','location':copy.deepcopy(body['location'])}
     if owner.corrupt:owner.record['location']['latitude']=0
     self.respond(201,owner.record)
    elif self.path=='/api/v1/staff/mail':owner.mail_at=time.monotonic()+.3;self.respond(202,{'delivery_id':'actual-mail','delivery_state':'PENDING'})
    elif self.path=='/integrations/civicworks/events':
     if self.headers.get('X-CivicWorks-Signature')=='sha256='+'0'*64:self.respond(401,{'error':'INVALID_SIGNATURE'})
     elif body['version']<2:self.respond(409,{'error':'STALE_EVENT'})
     else:owner.record['status']='IN_PROGRESS';self.respond(200,{'status':'ACKNOWLEDGED'})
    elif self.path=='/consumer-test-only':self.respond(body['status'],{body['field']:body['outcome'],'execution_id':'local-test-only','accepted_at':'2026-10-05T00:00:00Z'})
    else:self.respond(404,{'error':'NOT_FOUND'})
  self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.base='http://127.0.0.1:'+str(self.server.server_port);self.temp=tempfile.TemporaryDirectory()
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join();self.temp.cleanup()
 def execute(self,fixture):
  p=pathlib.Path(self.temp.name)/'private-descriptor.json';p.write_text(json.dumps(fixture));p.chmod(0o600)
  step={'assertions':[{'id':'test.'+x} for x in ['mapping','civicworks','mail','outcomes']]}
  return probe.run('09_C311-CUMULATIVE:external-observation',step,{'env':{'LATE_C311_OPS_FIXTURE_JSON':str(p)}},self.base)['assertions']
 def mapping(self):
  return {'mapping_integration':{'fixture_base':self.base,'observation_path':'/map-observations','observation_headers':{},'entries_path':['items'],'product_path':'/api/v1/geocode','method':'POST','body':{'address':'user-entered'},'expected_mapping_fields':{'provider':'BENCHMARK_MAP','precision_digits':4},'expected_business_fields':{'address':'Provider canonical address'},'expected_durable_fields':{'status':'SUBMITTED','location':{'address':'Provider canonical address','latitude':42.9,'longitude':-78.8}},'confirmed_service_request':{'product_path':'/api/v1/service-requests','method':'POST','body':{'summary':'User explicitly confirms'},'headers':{},'location_from_mapping':True}}}
 def test_confirm_uses_actual_proposal_even_with_prior_identical_observation(self):
  self.rows=[{'address':'Provider canonical address','latitude':42.9,'longitude':-78.8,'precision_digits':4,'provider':'BENCHMARK_MAP'}]
  self.assertEqual(self.execute(self.mapping())['test.mapping']['status'],'PASS');self.assertEqual(self.confirmed['location'],self.record['location'])
 def test_two_new_side_effects_fail(self):
  self.duplicate=True;self.assertEqual(self.execute(self.mapping())['test.mapping']['status'],'FAIL')
 def test_wrong_durable_coordinates_fail(self):
  self.corrupt=True;self.assertEqual(self.execute(self.mapping())['test.mapping']['status'],'FAIL')
 def test_unconfirmed_proposal_cannot_pass(self):
  f=self.mapping();f['mapping_integration']['confirmed_service_request']['location_from_mapping']=False;self.assertEqual(self.execute(f)['test.mapping']['status'],'BLOCKED');self.assertIsNone(self.confirmed)
 def test_real_http_async_acceptance_is_waited_for(self):
  f={'mail_integration':{'fixture_base':self.base,'observation_path':'/mail-observations','observation_headers':{},'entries_path':['items'],'product_path':'/api/v1/staff/mail','method':'POST','body':{},'expected_product_status':202,'durable_id_field':'delivery_id','durable_record_path_template':'/api/v1/staff/mail/{id}','durable_poll_seconds':1,'expected_business_fields':{'subject':'Actual async message'},'expected_durable_fields':{'delivery_state':'ACCEPTED','subject':'Actual async message'}}}
  start=time.monotonic();self.assertEqual(self.execute(f)['test.mail']['status'],'PASS');self.assertGreaterEqual(time.monotonic()-start,.3)
  self.mail_at=None;self.wrong_mail_key=True;self.assertEqual(self.execute(f)['test.mail']['status'],'FAIL')
 def test_callback_cannot_pass_with_equal_error_empty_or_foreign_audit_responses(self):
  for mode in ['400','empty','foreign']:
   with self.subTest(mode=mode):
    self.audit_mode=mode;self.record={'request_id':'actual-id','status':'ASSIGNED'}
    fixture={'callback':{'record_path':'/api/v1/service-requests/actual-id','audit_path':'/audit-filtered','older_previous_status':'SUBMITTED','next_event':{'event_id':'unit-event','version':2,'status':'IN_PROGRESS'}},'webhook_secret':'unit-protocol-only'}
    p=pathlib.Path(self.temp.name)/'callback-private.json';p.write_text(json.dumps(fixture));p.chmod(0o600)
    step={'assertions':[{'id':'test.'+x} for x in ['signature','version','order','replay']]}
    r=probe.run('09_C311-CUMULATIVE:callback',step,{'env':{'LATE_C311_OPS_FIXTURE_JSON':str(p)}},self.base)['assertions']
    self.assertEqual(r['test.signature']['status'],'PASS');self.assertEqual(r['test.replay']['status'],'FAIL')
 def rows_for_catalog(self):
  catalog=json.loads((EVAL/'runtime/c311_named_outcomes.json').read_text());policies={r['id']:(r['expected_status'],r['outcome'],'error') for r in catalog['json_consumer_outcomes']}
  policies.update({r['id']:(r['smtp_reply'],str(r['smtp_reply']),'outcome') for r in catalog['smtp_protocol_outcomes']})
  policies.update({'mapping:SUCCESS':(200,'BENCHMARK_MAP','provider'),'civicworks:CREATED':(201,'ASSIGNED','status'),'civicworks:REPLAY':(200,'ASSIGNED','status'),'workflow:ACCEPTED':(202,None,'outcome'),'smtp:ACCEPTED':(250,'ACCEPTED','outcome')})
  return [{'name':name,'fixture_base':self.base,'control_path':'/consumer-test-only','method':'POST','headers':{},'body':{'status':code,'field':field,'outcome':outcome},'expected_status':code,'outcome':outcome,'outcome_field':field} for name,(code,outcome,field) in policies.items()]
 def test_self_consistent_catalog_missing_one_source_outcome_fails(self):
  rows=[r for r in self.rows_for_catalog() if not r['name'].startswith('smtp:')];f={'named_outcomes':rows,'named_outcome_catalog':[r['name'] for r in rows]};self.assertEqual(self.execute(f)['test.outcomes']['status'],'FAIL')
 def test_http_echo_cannot_substitute_for_smtp_protocol(self):
  rows=self.rows_for_catalog();self.assertEqual(self.execute({'named_outcomes':rows,'named_outcome_catalog':[r['name'] for r in rows]})['test.outcomes']['status'],'FAIL')
if __name__=='__main__':unittest.main()
