import json,os,tempfile,subprocess,threading,http.server,hashlib,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];adapter=ROOT/'tools/coverage90/late/web/browser_adapter.mjs';cases=json.loads((ROOT/'tools/coverage90/late/web/bundle.json').read_text())['cases'];env=dict(os.environ)
body=''
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(body.encode())
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)
rows=[]
for cid,html,expect in [
 ('late-web-shell','<html lang="en"><main><h1>Hello</h1><button>Action</button></main></html>','PASS'),
 ('late-web-shell','<html lang="en"><p>No application landmark</p></html>','FAIL'),
 ('late-web-labels','<html lang="en"><main><label for="email">Email</label><input id="email"></main></html>','PASS'),
 ('late-web-labels','<html lang="en"><main><input id="email"></main></html>','FAIL'),
 ('late-web-viewport-360','<html lang="en"><style>*{box-sizing:border-box}body{margin:0}main{max-width:100%}</style><main><h1>Hello</h1><button>Action</button></main></html>','PASS'),
 ('late-web-viewport-360','<html lang="en"><main style="width:900px"><h1>Hello</h1><button>Action</button></main></html>','FAIL'),
 ('late-web-brand-publication','''<html lang="en"><main><div id=pub>old</div><button id=edit onclick="document.querySelector('#pub').textContent='new'">Edit draft</button><button id=publish>Publish</button></main></html>''','FAIL'),
 ('late-web-brand-publication','''<html lang="en"><main><div id=pub>old</div><button id=edit>Edit draft</button><button id=publish onclick="document.querySelector('#pub').textContent='new'">Publish</button></main></html>''','BLOCKED')]:
 body=html;step=next(c for c in cases if c['id']==cid)['steps'][0]
 with tempfile.TemporaryDirectory() as tmp:
  st=Path(tmp)/'step.json';ct=Path(tmp)/'ctx.json';st.write_text(json.dumps(step));ct.write_text('{}')
  runenv=dict(env)
  if cid=='late-web-brand-publication':
   fixture={'accounts':{'admin':{'actions':[]}},'publication':{'branding':{'setup':[],'restore':[{'action':'click','selector':'#missing-restorer'}],'public_read_actions':[],'public_selector':'#pub','edit_actions':[{'action':'click','selector':'#edit'}],'publish_actions':[{'action':'click','selector':'#publish'}],'new_value':'new'}}}
   profile=Path(tmp)/'profile.json';profile.write_text(json.dumps(fixture));runenv['EVAL_WEB_UI_PROFILE']=str(profile)
  p=subprocess.run(['node',str(adapter),'--base-url',base,'--scenario',step['scenario'],'--step-json',str(st),'--context-json',str(ct)],capture_output=True,text=True,env=runenv,timeout=30);r=json.loads(p.stdout);actual=next(iter(r['assertions'].values()))['status'];rows.append({'case':cid,'fixture_html':html,'fixture_sha256':hashlib.sha256(html.encode()).hexdigest(),'fixture_expected':expect,'actual':actual,'matched':expect==actual and (cid!='late-web-brand-publication' or r['restoration']['status']=='FAIL'),'result':r});print(cid,expect,actual,flush=True)
server.shutdown();out=ROOT/'tools/coverage90/late/web/adapter-calibration.json';out.write_text(json.dumps({'schema':'web-adapter-targeted-fixture-calibration-v1','scope':'synthetic positive/negative fixtures, not candidate product','generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'adapter_sha256':hashlib.sha256(adapter.read_bytes()).hexdigest(),'bundle_sha256':hashlib.sha256((ROOT/'tools/coverage90/late/web/bundle.json').read_bytes()).hexdigest(),'results':rows},indent=2)+'\n');assert all(r['matched'] for r in rows)
