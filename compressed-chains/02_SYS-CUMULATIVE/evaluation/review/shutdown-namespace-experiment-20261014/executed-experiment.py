#!/usr/bin/env python3
import argparse,hashlib,json,os,socket,subprocess,time,uuid
from pathlib import Path

APP = r'''import os,signal,socket,threading,time
mode=os.environ.get('EXPERIMENT_MODE','normal')
if mode=='ignores-term':signal.signal(signal.SIGTERM,signal.SIG_IGN)
else:signal.signal(signal.SIGTERM,lambda *_:os._exit(0))
server=socket.socket();server.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);server.bind(('0.0.0.0',8080));server.listen()
print('READY',flush=True)
def serve(connection):
 try:
  connection.recv(2048)
  connection.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK')
 finally:connection.close()
while True:
 connection,_=server.accept();threading.Thread(target=serve,args=(connection,),daemon=True).start()
'''
OBSERVER = r'''import json,socket,sys,time
started=time.monotonic();host=sys.argv[1];port=int(sys.argv[2]);result={}
try:
 connection=socket.create_connection((host,port),timeout=.5)
except ConnectionRefusedError:result={'refused':True,'reason':'connection_refused'}
except ConnectionResetError:result={'refused':True,'reason':'connection_reset'}
except TimeoutError:result={'refused':False,'reason':'connect_timeout'}
except OSError as error:result={'refused':None,'reason':'observation_error','error_type':type(error).__name__}
else:
 try:
  connection.settimeout(.5);connection.sendall(b'GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n');received=connection.recv(2048)
  result={'refused':received==b'','reason':'eof' if received==b'' else 'response_received','received_bytes':len(received),'status_line':received.split(b'\r\n')[0].decode('ascii','replace') if received else ''}
 except (ConnectionResetError,BrokenPipeError):result={'refused':True,'reason':'connection_reset'}
 except TimeoutError:result={'refused':False,'reason':'read_timeout'}
 except OSError as error:result={'refused':None,'reason':'observation_error','error_type':type(error).__name__}
 finally:connection.close()
result['seconds']=round(time.monotonic()-started,6)
print(json.dumps(result))
'''

def run(args,timeout=30,check=True):
 p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 if check and p.returncode:raise RuntimeError('controlled command failed: '+args[0]+' '+args[1]+': '+p.stderr[:300])
 return p

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
 args.output.mkdir(exist_ok=False)
 (args.output/'executed-experiment.py').write_text(Path(__file__).read_text())
 image='sha256:c3d81d25b3154142b0b42eb1e61300024426268edeb5b5a26dd7ddf64d9daf28'
 prefix='sys-ns-exp-'+uuid.uuid4().hex[:12];network=prefix+'-network'
 results={'schema':'shutdown-network-namespace-experiment-v1','image':image,'controlled_fixture_only':True,'source_product_and_evaluator_unchanged':True,'scenarios':[],'cleanup':{}}
 resources=[]
 try:
  run(['docker','network','create',network])
  for mode in ('normal','ignores-term'):
   app=prefix+'-'+mode;helper=app+'-observer';resources += [app,helper]
   common=['--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--memory=128m','--cpus=0.5','--pids-limit=64']
   run(['docker','run','-d','--name',app,'--network',network,'-p','127.0.0.1::8080',*common,'-e','EXPERIMENT_MODE='+mode,image,'python','-u','-c',APP])
   deadline=time.monotonic()+15
   while 'READY' not in run(['docker','logs',app]).stdout:
    if time.monotonic()>deadline:raise RuntimeError('controlled fixture startup timeout')
    time.sleep(.1)
   cid=run(['docker','inspect','-f','{{.Id}}',app]).stdout.strip()
   port=int(run(['docker','port',app,'8080/tcp']).stdout.strip().rsplit(':',1)[1])
   run(['docker','run','-d','--name',helper,'--network','container:'+cid,*common,image,'python','-c','import time;time.sleep(600)'])
   ns_script='import os;print(os.readlink("/proc/self/ns/net"))'
   app_ns=run(['docker','exec',app,'python','-c',ns_script]).stdout.strip()
   helper_ns=run(['docker','exec',helper,'python','-c',ns_script]).stdout.strip()
   row={'mode':mode,'application':app,'helper':helper,'app_namespace_before':app_ns,'helper_namespace_before':helper_ns,'namespace_identical':app_ns==helper_ns}
   row['before_helper']=json.loads(run(['docker','exec',helper,'python','-c',OBSERVER,'127.0.0.1','8080']).stdout)
   row['before_host']=json.loads(run(['python3','-c',OBSERVER,'127.0.0.1',str(port)]).stdout)
   assert row['namespace_identical'] and row['before_helper']['reason']=='response_received' and row['before_host']['reason']=='response_received'
   run(['docker','kill','--signal=SIGTERM',app]);time.sleep(.2)
   if mode=='normal':run(['docker','wait',app],timeout=5)
   row['application_running_after_signal']=run(['docker','inspect','-f','{{.State.Running}}',app]).stdout.strip()=='true'
   row['after_host']=json.loads(run(['python3','-c',OBSERVER,'127.0.0.1',str(port)]).stdout)
   row['after_helper']=json.loads(run(['docker','exec',helper,'python','-c',OBSERVER,'127.0.0.1','8080']).stdout)
   row['helper_namespace_after']=run(['docker','exec',helper,'python','-c',ns_script]).stdout.strip()
   row['namespace_retained_after_app_exit']=row['helper_namespace_after']==app_ns
   row['expected_pass']=not row['application_running_after_signal'] and row['after_helper']['refused'] is True if mode=='normal' else row['application_running_after_signal'] and row['after_helper']['refused'] is False
   results['scenarios'].append(row)
   (args.output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
   for name in (helper,app):
    removed=run(['docker','rm','-f',name],check=False)
    results['cleanup'][name]=removed.returncode==0
    resources.remove(name)
  results['status']='PASS' if all(r['expected_pass'] and r['namespace_retained_after_app_exit'] for r in results['scenarios']) else 'FAIL'
 except Exception as error:
  results['status']='EXPERIMENT_ERROR';results['error']=type(error).__name__+': '+str(error)
 finally:
  for name in reversed(resources):results['cleanup'][name]=run(['docker','rm','-f',name],check=False).returncode==0
  results['cleanup'][network]=run(['docker','network','rm',network],check=False).returncode==0
  results['cleanup_success']=all(results['cleanup'].values())
  (args.output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps({'status':results['status'],'cleanup':results['cleanup_success'],'scenarios':[{'mode':r['mode'],'helper_after':r['after_helper'],'host_after':r['after_host'],'namespace_retained':r['namespace_retained_after_app_exit']} for r in results['scenarios']]}))
 return 0 if results['status']=='PASS' and results['cleanup_success'] else 1
if __name__=='__main__':raise SystemExit(main())
