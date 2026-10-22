#!/usr/bin/env python3
"""Observe an owned application's HTTP listener inside its network namespace."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.parse
import uuid
from observer_flows import CONNECT_SOURCE, register

IMAGE = 'python:3.12-alpine'
HEALTH_PATH = '/healthz'
SCRIPT = CONNECT_SOURCE + '''
import http.client,json,os,sys,time
host,port,mode,limit=sys.argv[1:];port=int(port);limit=int(limit)
started=time.monotonic();deadline=started+limit;next_progress=started+30
listener=False;ready=False;status=None;attempts=0
while time.monotonic()<deadline:
    connection=http.client.HTTPConnection(host,port,timeout=min(2,max(.05,deadline-time.monotonic())))
    attempts+=1
    try:
        connection.request('GET','/healthz')
        response=connection.getresponse();status=response.status
        listener=listener or 100<=status<=599;ready=200<=status<300
        if listener and (mode=='any-http' or ready):break
    except (OSError,http.client.HTTPException):pass
    finally:connection.close()
    if time.monotonic()>=next_progress:
        print('[evaluation] namespace startup listener waiting; elapsed %ds; HTTP timeout 2s; total budget %ds'%(time.monotonic()-started,limit),file=sys.stderr,flush=True)
        next_progress=time.monotonic()+30
    time.sleep(min(.25,max(0,deadline-time.monotonic())))
print(json.dumps({'status':'OBSERVED','listener_open':listener,'ready':ready,'http_status':status,'attempts':attempts,'elapsed_seconds':round(time.monotonic()-started,3),'namespace':os.readlink('/proc/self/ns/net'),'observer_flows':observer_flows}))
'''


def target(address):
    parsed = urllib.parse.urlsplit('//' + address)
    host, port = parsed.hostname, parsed.port
    if parsed.path or parsed.query or parsed.fragment or parsed.username or not port or not 1 <= port <= 65535:
        raise ValueError('unsupported local bind address')
    if host not in (None, '', '0.0.0.0', '127.0.0.1', 'localhost', '::', '::1'):
        raise ValueError('unsupported local bind address')
    return ('::1' if host in ('::', '::1') else '127.0.0.1'), port


def observe(container, project, address, timeout=120, any_http=False, network_state=None):
    host, port = target(address)
    if not re.fullmatch(r'[a-f0-9]{12,64}', container) or not re.fullmatch(r'c311-eval-[a-z0-9-]+', project):
        raise ValueError('observer requires an evaluator-owned container')
    if not 1 <= timeout <= 600:
        raise ValueError('startup observation timeout is outside its supported range')
    name = 'c311-startup-observer-' + uuid.uuid4().hex
    receipt = {'schema':'sys-startup-listener-v1','status':'INFRA_ERROR','listener_open':False,
               'ready':False,'cleanup':False,'health_path':HEALTH_PATH,'target_host':host,
               'target_port':port,'timeout_seconds':timeout,'helper':name}
    launched = False
    try:
        inspected = subprocess.run(['docker','inspect',container],capture_output=True,text=True,check=True,timeout=15)
        labels = json.loads(inspected.stdout)[0].get('Config',{}).get('Labels',{}) or {}
        if labels.get('com.docker.compose.project') != project:
            raise ValueError('application container does not belong to this evaluation')
        launched = True  # Also clean up an ambiguous Docker launch outcome.
        command = ['docker','run','--pull=never','--name',name,'--network','container:'+container,
                   '--read-only','--user','65534:65534','--cap-drop','ALL','--security-opt','no-new-privileges',
                   '--pids-limit','32','--memory','128m','--cpus','0.5','--entrypoint','python3',IMAGE,
                   '-c',SCRIPT,host,str(port),'any-http' if any_http else 'ready',str(timeout)]
        # Stderr contains only evaluator-generated progress, never product bytes.
        completed = subprocess.run(command,stdout=subprocess.PIPE,text=True,check=True,timeout=timeout+35)
        observed = json.loads(completed.stdout)
        if (observed.get('status') != 'OBSERVED' or type(observed.get('listener_open')) is not bool or
                type(observed.get('ready')) is not bool or not isinstance(observed.get('namespace'),str)):
            raise ValueError('namespace observer returned an unreadable receipt')
        receipt.update(observed)
        if network_state is not None:
            receipt['network_attribution_registered']=register(network_state,container,name,observed)
    except (OSError,ValueError,IndexError,subprocess.SubprocessError) as error:
        receipt.update(status='INFRA_ERROR',detail='namespace startup observation unavailable: '+type(error).__name__)
    finally:
        if launched:
            try:
                removed = subprocess.run(['docker','rm','-f',name],capture_output=True,text=True,timeout=15)
                receipt['cleanup'] = removed.returncode == 0 or 'No such container' in removed.stderr
            except (OSError,subprocess.SubprocessError):
                receipt['cleanup'] = False
        else:
            receipt['cleanup'] = True
        if not receipt['cleanup']:
            receipt.update(status='INFRA_ERROR',detail='namespace startup observer cleanup failed')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--container',required=True)
    parser.add_argument('--project',required=True)
    parser.add_argument('--address',required=True)
    parser.add_argument('--timeout',type=int,default=120)
    parser.add_argument('--any-http',action='store_true')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--network-state',type=Path)
    args = parser.parse_args()
    try:
        receipt = observe(args.container,args.project,args.address,args.timeout,args.any_http,args.network_state)
    except ValueError:
        receipt = {'schema':'sys-startup-listener-v1','status':'INFRA_ERROR','listener_open':False,'ready':False,
                   'cleanup':True,'detail':'unsupported namespace startup observer inputs'}
    args.output.write_text(json.dumps(receipt,indent=2)+'\n')
    return 20 if receipt['status']=='INFRA_ERROR' else 0


if __name__=='__main__':sys.exit(main())
