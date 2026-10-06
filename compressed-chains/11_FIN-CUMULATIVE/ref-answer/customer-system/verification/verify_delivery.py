#!/usr/bin/env python3
"""Read actual public product surfaces after deterministic generated-artifact checks."""
import argparse,json,pathlib,subprocess,sys,urllib.request,urllib.error,urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--base-url',required=True);a=p.parse_args();url=urllib.parse.urlsplit(a.base_url)
 if url.scheme not in ['http','https'] or not url.netloc or url.username or url.password:print('{"status":"FAIL","reason":"valid public base URL required"}');return 1
 checked=subprocess.run([str(ROOT/'generate'),'--check'],cwd=ROOT,capture_output=True,timeout=180)
 if checked.returncode:print('{"status":"FAIL","reason":"generated delivery verification failed"}');return 1
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}));observations=[]
 def get(path):
  with opener.open(a.base_url.rstrip('/')+path,timeout=5) as r:
   if r.status!=200:raise RuntimeError('public operation failed')
   return json.load(r)
 try:
  health=get('/healthz');observations.append({'operation':'health','passed':health.get('status')=='ok' and health.get('database')=='ok'})
  api=json.loads((ROOT/'generated/public-api.json').read_text());observations.append({'operation':'api_document','passed':get('/api/docs')==api})
  vocab=json.loads((ROOT/'generated/controlled-vocabularies.json').read_text());observations.append({'operation':'controlled_vocabularies','passed':get('/api/v1/public/vocabularies?language=EN')=={'language':'EN','vocabularies':vocab}})
  helpcat=json.loads((ROOT/'generated/contextual-help-catalogue.json').read_text())
  for alias,key in helpcat['contexts'].items():
   value=get('/api/v1/public/help/'+urllib.parse.quote(alias));observations.append({'operation':'contextual_help:'+alias,'passed':value.get('context_key')==key and bool(value.get('content'))})
  good=all(x['passed'] for x in observations);print(json.dumps({'status':'PASS' if good else 'FAIL','public_observations':observations,'nested_operation_schemas_certified':False}));return 0 if good else 1
 except (OSError,ValueError,urllib.error.URLError,RuntimeError):print(json.dumps({'status':'FAIL','reason':'public delivery outcome unavailable or inconsistent','public_observations':observations}));return 1
if __name__=='__main__':sys.exit(main())
