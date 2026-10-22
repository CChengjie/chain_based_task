"""Evaluator-only loopback traffic; export packet header counts, never payloads."""
import collections
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import time
import uuid

spec=importlib.util.spec_from_file_location('draft','/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/evaluation/review/network-bpf-live-length-review-20261014/executed-candidate.py')
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

def run(args,timeout=30):
    return subprocess.run(args,check=True,capture_output=True,text=True,timeout=timeout).stdout.strip()

PROGRAM='''import socket,threading
l=socket.socket();l.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);l.bind(('127.0.0.1',8765));l.listen()
def read():
 c,_=l.accept()
 while c.recv(65536):pass
 c.close()
t=threading.Thread(target=read);t.start();c=socket.create_connection(('127.0.0.1',8765))
for _ in range(256):c.sendall(b'X'*4096)
c.shutdown(socket.SHUT_WR);t.join();c.close();l.close()
'''

results=[];owned='c311-eval-live-length-'+uuid.uuid4().hex[:10]
with tempfile.TemporaryDirectory(prefix='sys-live-length-') as directory:
    root=Path(directory);root.chmod(0o777)
    try:
        run(['docker','run','-d','--name',owned,'--entrypoint','python3','python:3.12-alpine','-c','import time;time.sleep(180)'])
        filters={'v4':probe.CAPTURE_FILTER}
        for label,expression in filters.items():
            monitor=owned+'-observer';path=root/(label+'.pcap')
            try:
                run(['docker','run','-d','--name',monitor,'--network','container:'+owned,
                     '--cap-drop','ALL','--cap-add','NET_RAW','--cap-add','NET_ADMIN',
                     '--read-only','--mount',f'type=bind,src={root},dst=/capture',probe.IMAGE,
                     '--immediate-mode','-n','-i','any','-y','LINUX_SLL2','-B','16384','-s','65535','-w','/capture/'+path.name,expression])
                for _ in range(50):
                    logs=subprocess.run(['docker','logs',monitor],capture_output=True,text=True)
                    if 'listening on' in logs.stderr:break
                    time.sleep(.1)
                else:raise RuntimeError('observer readiness')
                run(['docker','exec',owned,'python3','-c',PROGRAM]);time.sleep(.2)
                run(['docker','kill','-s','SIGINT',monitor]);run(['docker','wait',monitor])
                logs=subprocess.run(['docker','logs',monitor],capture_output=True,text=True).stderr
                with path.open('rb') as source:
                    head=source.read(24);endian='<' if head[:4]==b'\xd4\xc3\xb2\xa1' else '>'
                    link=struct.unpack(endian+'I',head[20:])[0];counts=collections.Counter()
                    while record:=source.read(16):
                        _,_,captured,original=struct.unpack(endian+'IIII',record);packet=source.read(captured)
                        off=20 if link==276 else 16
                        ip=packet[off:];version=ip[0]>>4
                        total=struct.unpack('!H',ip[2:4])[0] if version==4 else 40+struct.unpack('!H',ip[4:6])[0]
                        flags=ip[(ip[0]&15)*4+13] if version==4 and ip[9]==6 else None
                        counts[(original,captured,version,total,flags)]+=1
                results.append({'filter':label,'expression':expression,'link':link,'statistics':logs,
                                'header_counts':[{'original':key[0],'captured':key[1],'ip_version':key[2],'ip_total':key[3],'tcp_flags':key[4],'count':value} for key,value in counts.items()]})
                print(label,sum(counts.values()),flush=True)
            finally:
                run(['docker','rm','-f',monitor]);path.unlink(missing_ok=True)
    finally:run(['docker','rm','-f',owned])
Path(__file__).with_name('live-results.json').write_text(json.dumps({'results':results,'cleanup':True,'raw_packets_removed':True,'candidate_sha256':hashlib.sha256(Path(probe.__file__).read_bytes()).hexdigest(),'experiment_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')
