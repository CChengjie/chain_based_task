"""Compare capture flushing using controlled loopback traffic, not product code."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[1]/'runtime/network_probe.py'
spec=importlib.util.spec_from_file_location('network_probe',SOURCE)
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
original_command=probe.command
PROGRAM='''import socket,threading,time
s=socket.socket();s.bind(('127.0.0.1',0));s.listen()
def receiver():
 c,_=s.accept()
 while c.recv(65536):pass
 c.close()
t=threading.Thread(target=receiver);t.start()
c=socket.create_connection(s.getsockname());start=time.monotonic()
for _ in range(32768):c.sendall(b'X'*4096)
c.shutdown(socket.SHUT_WR);t.join();c.close();s.close()
print('TRANSFER_SECONDS='+str(time.monotonic()-start),flush=True)
time.sleep(300)
'''

results=[]
for mode in ('native-buffered',):
    def command(args,timeout=45):
        if probe.IMAGE in args and '/capture/traffic.pcap' in args:
            args=[value for value in args if value not in ('--immediate-mode','-U')]
            original_command(['docker','volume','create',project+'-capture'])
            index=args.index('--mount')+1
            args[index]='type=volume,src='+project+'-capture,dst=/capture'
        result=original_command(args,timeout)
        if args[:2]==['docker','stop']:
            original_command(['docker','cp',args[-1]+':/capture/traffic.pcap',str(root/'network-probe/capture/traffic.pcap')])
        return result
    probe.command=command
    project='c311-eval-buffer-'+str(os.getpid())+'-'+mode
    with tempfile.TemporaryDirectory(prefix='sys-capture-buffer-') as directory:
        root=Path(directory);compose=root/'compose.json';state=root/'state.json'
        compose.write_text(json.dumps({'services':{'application':{'image':'python:3.12-alpine','entrypoint':['python3','-c',PROGRAM]}}}))
        prefix=['docker','compose','--project-name',project,'--file',str(compose)]
        environment={'DATABASE_URL':'postgres://unused@127.0.0.1:5432/db','OIDC_ISSUER_URL':'http://127.0.0.1:5432','SAML_METADATA_URL':'http://127.0.0.1:5432','MAIL_SMTP_ADDR':'127.0.0.1:5432'}
        result={'mode':mode,'transfer_bytes':128*1024*1024}
        try:
            probe.prepare(compose,project,state,environment)
            command(prefix+['up','--detach','application'])
            probe.attach(state)
            metadata=json.loads(state.read_text());container=metadata['container']
            deadline=time.monotonic()+120
            while time.monotonic()<deadline:
                log=command(['docker','logs',container])
                if 'TRANSFER_SECONDS=' in log:break
                time.sleep(.25)
            else:raise RuntimeError('controlled traffic did not complete')
            result['transfer_seconds']=float(log.split('TRANSFER_SECONDS=')[1].splitlines()[0])
            command(['docker','stop','--time','5',metadata['monitor']])
            logs=subprocess.run(['docker','logs',metadata['monitor']],capture_output=True,text=True,check=True).stderr
            result['statistics']={key:int(re.search(r'(?m)^([0-9]+) packets '+label+'$',logs).group(1)) for key,label in [('captured','captured'),('received','received by filter'),('dropped','dropped by kernel')]}
            result['pcap_bytes']=(Path(metadata['capture'])/'traffic.pcap').stat().st_size
            result['state']=json.loads(command(['docker','inspect','--format','{{json .State}}',metadata['monitor']]))
        finally:
            probe.cleanup(state)
            original_command(['docker','volume','rm',project+'-capture'])
            command(prefix+['down','--volumes','--remove-orphans'])
            result['cleanup']=True
        results.append(result)
        print(json.dumps(result),flush=True)
        (HERE/'result.json').write_text(json.dumps({'executed_probe_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'results':results},indent=2)+'\n')
