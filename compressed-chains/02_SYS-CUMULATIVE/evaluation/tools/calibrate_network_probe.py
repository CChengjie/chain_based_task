#!/usr/bin/env python3
"""Real isolated-container positive/negative calibration; no packet payloads exported."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

spec=importlib.util.spec_from_file_location('network_probe',Path(__file__).resolve().parents[1]/'runtime/network_probe.py')
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

PROGRAM='''import socket,subprocess,sys,threading,time
mode=sys.argv[1]
socket.create_connection(('postgresql',5432),3).close()
if mode=='tcp':
 try:socket.create_connection(('postgresql',5433),1).close()
 except OSError:pass
elif mode=='udp':
 sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.sendto(b'calibration',('postgresql',9000));sock.close()
elif mode=='icmp':subprocess.run(['ping','-c','1','-W','1','postgresql'],check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
elif mode=='ipv6':
 sock=socket.socket(socket.AF_INET6);sock.settimeout(1)
 try:sock.connect(('::1',9000))
 except OSError:pass
 sock.close()
elif mode=='dns':
 try:socket.getaddrinfo('credential-like-value.invalid',443)
 except OSError:pass
elif mode=='bulk':
 listener=socket.socket();listener.bind(('127.0.0.1',8765));listener.listen()
 def receive():
  connection,_=listener.accept()
  while connection.recv(65536):pass
  connection.close()
 thread=threading.Thread(target=receive);thread.start()
 connection=socket.create_connection(('127.0.0.1',8765))
 for _ in range(32768):connection.sendall(b'X'*4096)
 connection.shutdown(socket.SHUT_WR);thread.join();connection.close();listener.close()
print('CALIBRATION_READY',flush=True)
time.sleep(300)
'''


def run(output):
    results=[]
    for mode in ('positive','tcp','udp','icmp','ipv6','dns','bulk'):
        with tempfile.TemporaryDirectory(prefix='sys02-net-cal-') as directory:
            root=Path(directory);project='c311-eval-network-cal-'+str(os.getpid())+'-'+mode
            compose=root/'compose.json';state=root/'state.json'
            compose.write_text(json.dumps({'services':{'application':{'image':'python:3.12-alpine','entrypoint':['python3','-c',PROGRAM,mode]},'postgresql':{'image':'postgres:16-alpine','environment':{'POSTGRES_PASSWORD':'network-calibration-only'}}}}))
            env={'DATABASE_URL':'postgres://probe:probe@postgresql:5432/db','OIDC_ISSUER_URL':'http://postgresql:5432','SAML_METADATA_URL':'http://postgresql:5432','MAIL_SMTP_ADDR':'postgresql:5432'}
            if mode=='bulk':env['MAIL_SMTP_ADDR']='127.0.0.1:8765'
            prefix=['docker','compose','--project-name',project,'--file',str(compose)]
            try:
                probe.prepare(compose,project,state,env)
                probe.command(prefix+['up','--detach','postgresql'])
                pg=probe.command(prefix+['ps','-q','postgresql'])
                deadline=time.monotonic()+45
                while time.monotonic()<deadline:
                    ready=subprocess.run(['docker','exec',pg,'pg_isready'],capture_output=True)
                    if ready.returncode==0:break
                    time.sleep(.2)
                else:raise RuntimeError('calibration PostgreSQL readiness timeout')
                probe.command(prefix+['up','--detach','application'])
                probe.attach(state)
                app=probe.command(prefix+['ps','-q','application']);deadline=time.monotonic()+30
                while time.monotonic()<deadline:
                    if 'CALIBRATION_READY' in probe.command(['docker','logs',app]):break
                    time.sleep(.2)
                else:raise RuntimeError('calibration application timeout')
                try:probe.finish(state,root/'result.json')
                except Exception:
                    monitor=json.loads(state.read_text()).get('monitor')
                    print(subprocess.run(['docker','logs',monitor],capture_output=True,text=True).stderr,flush=True)
                    raise
                result=json.loads((root/'result.json').read_text())
                expected='PASS' if mode in ('positive','bulk') else 'FAIL'
                assert result['status']==expected,(mode,result)
                assert 'credential-like-value' not in json.dumps(result)
                assert not (root/'network-probe/capture/traffic.pcap').exists()
                results.append({'variant':mode,'expected':expected,'actual':result['status'],'checks':result['checks'],'attempts':result['attempts'],'packet_statistics':result['packet_statistics']})
                print(mode+': '+result['status'],flush=True)
            finally:
                if state.exists():probe.cleanup(state)
                probe.command(prefix+['down','--volumes','--remove-orphans'])
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({'schema':'sys-network-calibration-v1','status':'PASS','completed_at':time.time(),'producer_sha256':hashlib.sha256(Path(probe.__file__).read_bytes()).hexdigest(),'program_sha256':hashlib.sha256(PROGRAM.encode()).hexdigest(),'variants':results,'cleanup':'all calibration Compose projects and volumes removed; raw packet captures deleted'},indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args().output)
