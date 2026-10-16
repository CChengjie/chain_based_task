#!/usr/bin/env python3
"""Real Docker IPv6-only and loopback positives for the namespace observer."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
import startup_listener as probe

SERVER='''import http.server,socket,sys
host=sys.argv[1]
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        self.send_response(200 if self.path=='/healthz' else 404);self.end_headers();self.wfile.write(b'ok')
class Server(http.server.HTTPServer):
    address_family=socket.AF_INET6 if ':' in host else socket.AF_INET
    def server_bind(self):
        if self.address_family==socket.AF_INET6:self.socket.setsockopt(socket.IPPROTO_IPV6,socket.IPV6_V6ONLY,1)
        super().server_bind()
server=Server((host,8080),Handler)
print('ready',flush=True);server.serve_forever()
'''
IPV4_CHECK='''import json,socket
try:
    socket.create_connection(('127.0.0.1',8080),1).close();refused=False
except ConnectionRefusedError:refused=True
print(json.dumps({'ipv4_refused':refused}))
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    project='c311-eval-bind-smoke-'+uuid.uuid4().hex[:12]
    result={'schema':'sys-startup-listener-smoke-v1','helper_sha256':hashlib.sha256(Path(probe.__file__).read_bytes()).hexdigest(),
            'server_sha256':hashlib.sha256(SERVER.encode()).hexdigest(),'cases':[],'cleanup':True,'status':'INFRA_ERROR',
            'boundary':'Evaluator observation calibration only; this server is not a candidate product or requirement certification.'}
    (args.output/'executed-smoke.py').write_bytes(Path(__file__).read_bytes())
    (args.output/'executed-listener.py').write_bytes(Path(probe.__file__).read_bytes())
    try:
        for label,address,host in (('ipv6-only','[::]:8080','::'),('ipv6-loopback','[::1]:8080','::1'),('ipv4-loopback','127.0.0.1:8080','127.0.0.1')):
            name=project+'-'+label
            item={'case':label,'address':address,'cleanup':False}
            result['cases'].append(item)
            try:
                launch=subprocess.run(['docker','run','-d','--pull=never','--name',name,'--label','com.docker.compose.project='+project,
                                       '--read-only','--cap-drop','ALL','--pids-limit','32','--memory','128m','--cpus','0.5',
                                       '--entrypoint','python3',probe.IMAGE,'-u','-c',SERVER,host],capture_output=True,text=True,check=True,timeout=30)
                container=launch.stdout.strip()
                deadline=time.monotonic()+10
                while time.monotonic()<deadline:
                    logs=subprocess.run(['docker','logs',name],capture_output=True,text=True,check=True,timeout=5)
                    if 'ready' in logs.stdout:break
                    time.sleep(.2)
                else:raise RuntimeError('synthetic HTTP server did not start')
                if ':' in host:
                    ipv4=subprocess.run(['docker','exec',name,'python3','-c',IPV4_CHECK],capture_output=True,text=True,check=True,timeout=5)
                    item['ipv4_control']=json.loads(ipv4.stdout)
                    if not item['ipv4_control']['ipv4_refused']:raise RuntimeError('server is not IPv6-only')
                item['observation']=probe.observe(container,project,address,10)
                item['status']='PASS' if (item['observation']['status']=='OBSERVED' and item['observation']['listener_open'] and
                                          item['observation']['ready'] and item['observation']['cleanup']) else 'FAIL'
            except Exception as error:
                item.update(status='INFRA_ERROR',detail=type(error).__name__)
            finally:
                removed=subprocess.run(['docker','rm','-f',name],capture_output=True,text=True,timeout=15)
                item['cleanup']=removed.returncode==0 or 'No such container' in removed.stderr
        result['cleanup']=all(item['cleanup'] for item in result['cases'])
        result['status']='PASS' if result['cleanup'] and all(item['status']=='PASS' for item in result['cases']) else 'INFRA_ERROR'
    finally:
        (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'cases':len(result['cases']),'cleanup':result['cleanup']}))
    return 0 if result['status']=='PASS' else 20


if __name__=='__main__':sys.exit(main())
