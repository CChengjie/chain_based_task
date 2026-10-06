import importlib.util,json,pathlib,shutil,sys,tempfile,threading,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
source=pathlib.Path(__file__).resolve().parents[1]/'runtime'
with tempfile.TemporaryDirectory() as directory:
 runtime=pathlib.Path(directory)/'runtime';dst=runtime/'late/fed_rpt';dst.mkdir(parents=True)
 shutil.copy(source/'late/fed_rpt/probe.py',dst/'probe.py')
 for name in ['fed-scenarios.json','rpt-scenarios.json']:shutil.copy(source/'late/fed_rpt'/name,dst/name)
 for name in ['response_pagination.py','rfc3339.py']:shutil.copy(source/name,runtime/name)
 spec=importlib.util.spec_from_file_location('paged_fixture_probe',dst/'probe.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 queries=[];count=1001
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_GET(self):
   global count
   query=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query);queries.append(query)
   size=int(query.get('page_size',['50'])[0]);offset=int(query.get('page_token',['0'])[0]);end=min(offset+size,count)
   body={'items':[{'event_id':f'AE-{i:06d}'} for i in range(offset,end)],'next_page_token':str(end) if end<count else None}
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(body).encode())
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 try:
  p=module.Probe(f'http://127.0.0.1:{server.server_port}',{});p.bind={'roles':{'admin':{'X-Session':'local-test-session'}},'operations':{'audit':{'path':'/audit?actor_id=owner','full_pagination':True,'item_id_field':'event_id'}},'fixtures':{}}
  result=p.ok('audit',query='?source_channel=api');assert len(result[1]['items'])==1001;assert len(queries)==11
  assert all(q['page_size']==['100'] and q['actor_id']==['owner'] and q['source_channel']==['api'] for q in queries)
  queries.clear();p.bind['operations']['audit']['path']='/audit?page_size=40'
  try:p.ok('audit');raise AssertionError('explicit bounded low page_size unexpectedly passed')
  except AssertionError as e:assert 'page budget exhausted' in str(e)
  count=2001;queries.clear();p.bind['operations']['audit']['path']='/audit'
  try:p.ok('audit');raise AssertionError('nonterminal >2000 items unexpectedly passed')
  except AssertionError as e:assert 'page budget exhausted' in str(e)
  print(json.dumps({'default_100_preserves_both_queries_and_finishes_1001_rows':'PASS','explicit_page_size_preserved_with_strict_page_budget':'PASS','2001_rows_nonterminal_is_failure':'PASS','budgets':'20pages/2000items/60seconds'},indent=2))
 finally:server.shutdown();server.server_close();thread.join(timeout=2)
