import unittest,subprocess,tempfile,pathlib,json,socket,time,shutil,base64
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Transport(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory(); cls.root=pathlib.Path(cls.t.name);shutil.copy(ROOT/'run.sh',cls.root/'run.sh');subprocess.check_call(['go','build','-o',str(cls.root/'formfile'),str(ROOT/'fixtures/http-transport/formfile.go')])
  cls.source=(cls.root/'run.sh').read_text();s=socket.socket();s.bind(('127.0.0.1',0));cls.port=s.getsockname()[1];s.close();cls.p=subprocess.Popen([str(cls.root/'formfile'),f'127.0.0.1:{cls.port}'])
  for _ in range(100):
   try:socket.create_connection(('127.0.0.1',cls.port),.1).close();break
   except OSError:time.sleep(.1)
 @classmethod
 def tearDownClass(cls):cls.p.terminate();cls.p.wait();cls.t.cleanup()
 def request(self,r):
  source=self.source;extract=source[source.index('    # Sentinel protects'):source.index('    local body_saved_key')];fixture=source[source.index('    fixture="$(jq -r'):source.index('    if [[ "$body" ==')];expand=source[source.index('    if [[ -n "$body" ]]; then\n      body="$(expand_runtime_value'):source.index('    last_request_body_json')];args=source[source.index('    if [[ -n "$body_file" || -n "$body" ]]; then'):source.index('    status=000',source.index('    if [[ -n "$body_file" || -n "$body" ]]; then'))]
  f=self.root/'step.json';f.write_text(json.dumps({'request':r}));script='''set -e
step="$(cat "$1")"
work_dir="$2"
sequence=1
body_file=
EVAL_ROOT="$2"
expand_runtime_value(){ printf '%s' "$1"; }
'''+extract+fixture+expand+'''set -- -sS
while IFS=$'\t' read -r n v; do set -- "$@" --header "$n: $v"; done < <(jq -r '.request.headers // {} | to_entries[] | [.key,.value]|@tsv' <<< "$step")
'''+args+f'curl "$@" http://127.0.0.1:{self.port}'+r.get('path','/')+'\n'
  return json.loads(subprocess.check_output(['bash','-c',script,'test',str(f),str(self.root)]))
 def test_multipart_final_crlf(self):
  j=json.loads((ROOT/'config/cases.json').read_text());r=next(x for x in j['cases'] if x['id']=='cov90-sys-attachment-jpeg')['steps'][0]['request'];d=self.request(r);self.assertEqual(d['body'],'Cov90 bytes');self.assertEqual(len(d['headers']['Content-Type']),1)
 def test_explicit_case_insensitive_header(self):
  r={'body':'--b\r\nContent-Disposition: form-data; name="file"; filename="x"\r\n\r\nx\r\n--b--\r\n','headers':{'content-type':'multipart/form-data; boundary=b'}};d=self.request(r);self.assertEqual(d['body'],'x');self.assertEqual(d['headers']['Content-Type'],['multipart/form-data; boundary=b'])
 def test_fixture_raw_bytes_and_media(self):
  body=b'raw\x00bytes\r\n\n';(self.root/'raw.bin').write_bytes(body)
  d=self.request({'path':'/raw','body_fixture':'raw.bin','headers':{'Content-Type':'application/octet-stream'}})
  self.assertEqual(base64.b64decode(d['raw_base64']),body);self.assertEqual(d['headers']['Content-Type'],['application/octet-stream'])
if __name__=='__main__':unittest.main()
