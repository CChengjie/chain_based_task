#!/usr/bin/env python3
"""Real local HTTP exercises Keycloak merge semantics and mandatory readback."""
import importlib.util,json,pathlib,subprocess,sys,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'runtime/late/fed_rpt'))
spec=importlib.util.spec_from_file_location('restore_driver',ROOT/'runtime/late/fed_rpt/logout_driver.py');driver=importlib.util.module_from_spec(spec);spec.loader.exec_module(driver)
class RestorationTests(unittest.TestCase):
 def exercise(self,existing=False,ignore_restore=False,observe=True):
  original={'unrelated.retained':'keep'}
  if existing:original.update({'backchannel.logout.url':'http://owned.invalid/baseline','backchannel.logout.session.required':'false','backchannel.logout.revoke.offline.tokens':'true'})
  state={'client':{'id':'client-1','attributes':dict(original)},'puts':[],'session':True,'readbacks':0}
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*_):pass
   def reply(self,status,body=None):self.send_response(status);self.end_headers();self.wfile.write(json.dumps(body).encode() if body is not None else b'')
   def do_GET(self):
    path=self.path.split('?')[0]
    if path.endswith('/clients'):self.reply(200,[state['client']])
    elif path.endswith('/clients/client-1'):state['readbacks']+=1;self.reply(200,state['client'])
    elif path.endswith('/users'):self.reply(200,[{'id':'user-1','username':'owned-user'}])
    elif path.endswith('/users/user-1/sessions'):self.reply(200,[{'id':'session-1'}] if state['session'] else [])
    else:self.reply(404)
   def do_PUT(self):
    body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));state['puts'].append(body)
    if not(ignore_restore and len(state['puts'])==2):
     for k,v in body.get('attributes',{}).items():
      if v is None:state['client']['attributes'].pop(k,None)
      else:state['client']['attributes'][k]=v
    self.reply(204)
   def do_DELETE(self):state['session']=False;self.reply(204)
  server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  context={'network_project':'owned','network':'owned-default','identity_origin':'http://127.0.0.1:'+str(server.server_port),'identity_admin':{'username':'control','password':'private-control'},'env':{'OIDC_CLIENT_ID':'owned-client'}}
  def docker(args,**kw):
   if args[1]=='ps':out='owned-container\n'
   elif args[1]=='inspect':out=json.dumps([{'Config':{'Labels':{'com.docker.compose.project':'owned','com.docker.compose.service':'app'}},'State':{'Running':True},'NetworkSettings':{'Networks':{'owned-default':{'IPAddress':'127.0.0.1'}}}}])
   else:out=json.dumps({'method':'POST','path':'/api/v1/auth/oidc/backchannel-logout','status':200})
   return subprocess.CompletedProcess(args,0,stdout=out,stderr='')
  observations=[]
  try:
   with patch.object(driver,'owned_context',return_value=context),patch.object(driver,'provider_json',return_value={'access_token':'private-control'}),patch.object(driver.subprocess,'run',side_effect=docker):
    if ignore_restore:
     with self.assertRaisesRegex(AssertionError,'readback did not restore baseline'):driver.logout('http://127.0.0.1','unused','owned-user','app','owned',observations.append if observe else None)
    else:
     result=driver.logout('http://127.0.0.1','unused','owned-user','app','owned',observations.append if observe else None);self.assertEqual(result[0],204);self.assertEqual(state['client']['attributes'],original)
   self.assertGreaterEqual(state['readbacks'],2)
   if not existing:self.assertTrue(all(state['puts'][1]['attributes'][k] is None for k in ('backchannel.logout.url','backchannel.logout.session.required','backchannel.logout.revoke.offline.tokens')))
   if observe:self.assertEqual(next(x['restored'] for x in observations if x.get('kind')=='callback_configuration_restored'),not ignore_restore)
   self.assertNotIn('private-control',json.dumps(observations))
  finally:server.shutdown();server.server_close();thread.join(timeout=2)
 def test_absent_keys_explicitly_removed(self):self.exercise()
 def test_existing_values_and_unrelated_attributes_retained(self):self.exercise(existing=True)
 def test_successful_put_but_bad_readback_cannot_pass(self):self.exercise(ignore_restore=True)
 def test_readback_enforced_even_without_observer(self):self.exercise(ignore_restore=True,observe=False)
if __name__=='__main__':unittest.main()
