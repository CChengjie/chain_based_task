#!/usr/bin/env python3
"""Passive SYS connection-attempt observation. Raw packets stay in private scratch."""
import argparse
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import shlex
import socket
import struct
import subprocess
import time
import urllib.parse

IMAGE='city311-data03-network-probe'
# Retain parser errors and connection attempts while omitting valid non-SYN
# IPv4 TCP payloads outside Docker DNS. On live Linux any capture, BPF len is
# the network packet length (the synthetic cooked header is not included).
# Offline PCAP includes that header in its wire length and is not equivalent.
# The capture explicitly requires SLL2; link[10] preserves unknown types.
CAPTURE_FILTER = ('(ip or ip6) and (len < 40 or link[10] > 4 or ip6 or not ('
                  'ip[0] & 0xf0 == 0x40 and ip[0] & 0x0f >= 5 and '
                  'ip[2:2] >= ((ip[0] & 0x0f) << 2) + 20 and '
                  'len >= ip[2:2] and ip[6:2] & 0x3fff == 0 and tcp and '
                  'tcp[12] & 0xf0 >= 0x50 and '
                  '((tcp[12] & 0xf0) >> 2) <= ip[2:2] - ((ip[0] & 0x0f) << 2) and '
                  'tcp[tcpflags] & tcp-syn == 0 and not dst host 127.0.0.11))')
class ProbeError(RuntimeError): pass

def command(args, timeout=45):
    result=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
    if result.returncode:raise ProbeError('controlled Docker observation failed: '+args[1])
    return result.stdout.strip()

def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n')
def argv(value):return shlex.split(value) if isinstance(value,str) else value or []
def prefix(state):return ['docker','compose','--project-name',state['project'],'--file',state['compose']]

def application_image(app,project,images):
    # Compose includes depends_on images even when config is filtered to one
    # service. The explicit image, or Compose v2's build tag, selects this app.
    image=app.get('image') or project+'-application'
    if image not in images:raise ProbeError('application image could not be identified')
    return image

def effective_argv(app,config):
    entry=argv(app.get('entrypoint') if app.get('entrypoint') is not None else config.get('Entrypoint'))
    # A non-null Compose entrypoint also discards the image's default CMD.
    cmd=argv(app.get('command') if app.get('command') is not None else None if app.get('entrypoint') is not None else config.get('Cmd'))
    return entry+cmd

def verify_city_bindings(state):
    if not state.get('city_fixture'):return None
    result=json.loads(command(['python3',str(Path(__file__).with_name('bind_city_services.py')),
                               'verify','--state',state['city_fixture']]))['dependency_bindings']
    if state.get('dependency_bindings') is not None and state['dependency_bindings']!=result:
        raise ProbeError('owned City dependency binding changed during observation')
    return result


def target_addresses(host,port,state,container):
    bindings=state.get('dependency_bindings')
    if bindings:
        for item in bindings['services'].values():
            if host==item['hostname']:
                if port!=item['port']:raise ProbeError('City dependency port differs from verified binding')
                return [item['ipv4']]
    try:return [str(ipaddress.ip_address(host))]
    except ValueError:
        result=command(['docker','run','--rm','--network','container:'+container,'--entrypoint','getent',IMAGE,'hosts',host])
        return [line.split()[0] for line in result.splitlines()]


def prepare(compose,project,statepath,environment,city_fixture=None):
    if not re.fullmatch(r'c311-eval-[A-Za-z0-9_-]+',project):raise ProbeError('not an owned evaluation project')
    data=json.loads(compose.read_text());app=data['services']['application']
    images=command(['docker','compose','--project-name',project,'--file',str(compose),'config','--images','application']).splitlines()
    image=application_image(app,project,images)
    config=json.loads(command(['docker','image','inspect',image]))[0]['Config']
    effective_entrypoint=argv(app.get('entrypoint') if app.get('entrypoint') is not None else config.get('Entrypoint'))
    application_argv=effective_argv(app,config)
    if not application_argv:raise ProbeError('missing effective image command')
    scratch=statepath.parent/'network-probe';scratch.mkdir(mode=0o700)
    gate=scratch/'gate';gate.mkdir(mode=0o755)
    capture=scratch/'capture';capture.mkdir(mode=0o777);capture.chmod(0o777)
    copy=command(['docker','create',IMAGE])
    try:command(['docker','cp',copy+':/gate',str(gate/'gate')])
    finally:command(['docker','rm',copy])
    (gate/'gate').chmod(0o755)
    app['entrypoint']=['/evaluation-gate/gate']+effective_entrypoint
    app['command']=application_argv[len(effective_entrypoint):]
    app.setdefault('volumes',[]).append({'type':'bind','source':str(gate),'target':'/evaluation-gate','read_only':True})
    save(compose,data)
    targets=[]
    for name in ['DATABASE_URL','OIDC_ISSUER_URL','SAML_METADATA_URL']:
        url=urllib.parse.urlparse(environment[name]);targets.append((url.hostname,url.port or (5432 if name=='DATABASE_URL' else 443 if url.scheme=='https' else 80)))
    address=environment['MAIL_SMTP_ADDR'];host,port=address.rsplit(':',1);targets.append((host.strip('[]'),int(port)))
    state={'schema':'sys-passive-network-v1','project':project,'compose':str(compose),'scratch':str(scratch),'gate':str(gate),'capture_root':str(capture),'capture':str(capture),'targets':targets,'prepared_at':time.time(),'segments':[],'transitions':[],'exclusions':[]}
    if city_fixture:
        state['city_fixture']=str(Path(city_fixture).resolve())
        state['dependency_bindings']=verify_city_bindings(state)
    save(statepath,state)

def attach(statepath):
    state=json.loads(statepath.read_text())
    if (Path(state['gate'])/'open').exists():raise ProbeError('new application observation requires a closed startup gate')
    container=command(prefix(state)+['ps','-q','application'])
    info=json.loads(command(['docker','inspect',container]))[0]
    ips={v for network in info['NetworkSettings']['Networks'].values() for v in [network.get('IPAddress'),network.get('GlobalIPv6Address')] if v}
    ips.update(['127.0.0.1','::1'])
    verify_city_bindings(state)
    endpoints=set()
    for host,port in state['targets']:
        addresses=target_addresses(host,port,state,container)
        if not addresses:raise ProbeError('supplied dependency hostname could not be resolved')
        endpoints.update((ip,port) for ip in addresses)
    monitor=state['project']+'-network-observer-'+str(len(state.get('segments',[]))+1)
    capture=Path(state['capture_root'])/('segment-'+str(len(state.get('segments',[]))+1))
    capture.mkdir(mode=0o777);capture.chmod(0o777)
    state.update(monitor=monitor,capture=str(capture),capture_preparation={'status':'PENDING','segment':len(state.get('segments',[]))+1},application_ips=sorted(ips),allowed_endpoints=sorted(endpoints),container=container,container_started_at=info['State']['StartedAt'])
    save(statepath,state)
    # The same observer verifies its mounted path before exec. No failed launch
    # is retried, and a previous segment's deleted file is never reused.
    preparation='set -eu; umask 000; : > /capture/traffic.pcap; printf "%s\\n" capture-prepared-v1 >&2; exec tcpdump "$@"'
    command(['docker','run','-d','--name',monitor,'--network','container:'+container,'--cap-drop','ALL','--cap-add','NET_RAW','--cap-add','NET_ADMIN','--read-only','--pids-limit','32','--memory','128m','--mount',f'type=bind,src={capture},dst=/capture','--entrypoint','sh',IMAGE,'-c',preparation,'capture-observer','--immediate-mode','-n','-i','any','-y','LINUX_SLL2','-B','16384','-s','65535','-w','/capture/traffic.pcap',CAPTURE_FILTER])
    deadline=time.monotonic()+10
    while time.monotonic()<deadline:
        logs=subprocess.run(['docker','logs',monitor],capture_output=True,text=True,timeout=10)
        status=json.loads(command(['docker','inspect',monitor]))[0]['State']
        prepared='capture-prepared-v1' in logs.stderr
        ready='listening on' in logs.stderr
        if logs.returncode==0 and prepared and ready and status.get('Running'):
            state['capture_preparation']={'status':'PASS','segment':len(state.get('segments',[]))+1,'container_write_receipt':True,'tcpdump_ready':True}
            break
        if not status.get('Running'):
            state['observer_startup_error']={'kind':'observer_exited_before_readiness','exit_code':status.get('ExitCode'),'capture_prepared':prepared,'tcpdump_ready':ready}
            save(statepath,state)
            raise ProbeError('passive observer exited before capture readiness; startup gate remains closed')
        time.sleep(.1)
    else:
        state['observer_startup_error']={'kind':'capture_readiness_timeout'};save(statepath,state)
        raise ProbeError('passive observer did not become ready; startup gate remains closed')
    namespace=command(['docker','exec',monitor,'readlink','/proc/self/ns/net'])
    if not re.fullmatch(r'net:\[[0-9]+\]',namespace):raise ProbeError('application network namespace is unreadable')
    state['application_namespace']=namespace
    (Path(state['gate'])/'open').touch();state['gate_opened_at']=time.time();save(statepath,state)


DNS_RESOLVERS={'127.0.0.11'}


def dns_questions(data):
    if len(data)<12:raise ProbeError('short DNS header')
    flags,questions=struct.unpack('!HH',data[2:6])
    if flags&0x8000:raise ProbeError('DNS response was sent as an outbound query')
    if flags&0x7800 or not 1<=questions<=16:raise ProbeError('unsupported DNS query')
    result=[];index=12
    for _ in range(questions):
        labels=[]
        while True:
            if index>=len(data):raise ProbeError('truncated DNS question')
            count=data[index];index+=1
            if count==0:break
            if count>63 or index+count>len(data):raise ProbeError('unsupported/truncated DNS label')
            try:labels.append(data[index:index+count].decode('ascii').lower())
            except UnicodeDecodeError:raise ProbeError('non-ASCII DNS label')
            index+=count
        if index+4>len(data):raise ProbeError('truncated DNS question type')
        kind,domain=struct.unpack('!HH',data[index:index+4]);index+=4
        result.append({'hostname':'.'.join(labels),'query_type':kind,'query_class':domain})
    return result


def network_packet(packet,link):
    # Linux cooked metadata distinguishes outbound traffic even if an address was
    # added after attach, including IPv6 and link-local addresses. Loopback is
    # captured as HOST on Linux, so its direction needs transport inspection.
    if link==276:
        if len(packet)<20:raise ProbeError('short SLL2 header')
        proto,_,interface,hardware,kind,_,_=struct.unpack('!HHIHBB8s',packet[:20]);payload=packet[20:]
    elif link==113:
        if len(packet)<16:raise ProbeError('short SLL header')
        kind,hardware,_,_,proto=struct.unpack('!HHH8sH',packet[:16]);payload=packet[16:]
    else:raise ProbeError('capture must provide Linux cooked packet direction')
    if kind not in (0,1,2,3,4):raise ProbeError('unknown packet direction')
    direction='loopback' if hardware==772 else 'outbound' if kind==4 else 'inbound'
    if proto not in (0x0800,0x86dd):raise ProbeError('filtered IP capture has an unsupported encapsulation')
    if direction=='inbound':return None
    if proto==0x0800:
        if len(payload)<20 or payload[0]>>4!=4:raise ProbeError('invalid IPv4 header')
        off=(payload[0]&15)*4;total=struct.unpack('!H',payload[2:4])[0]
        if off<20 or total<off or len(payload)<total:raise ProbeError('truncated IPv4 packet')
        if struct.unpack('!H',payload[6:8])[0]&0x3fff:raise ProbeError('fragmented IPv4 traffic requires reassembly')
        protocol=payload[9];src=socket.inet_ntop(socket.AF_INET,payload[12:16]);dst=socket.inet_ntop(socket.AF_INET,payload[16:20])
    else:
        if len(payload)<40 or payload[0]>>4!=6:raise ProbeError('invalid IPv6 header')
        total=40+struct.unpack('!H',payload[4:6])[0]
        if len(payload)<total:raise ProbeError('truncated IPv6 packet')
        off=40;protocol=payload[6];src=socket.inet_ntop(socket.AF_INET6,payload[8:24]);dst=socket.inet_ntop(socket.AF_INET6,payload[24:40])
        count=0
        while protocol in (0,43,44,51,60):
            count+=1
            if count>16 or off+8>total:raise ProbeError('invalid IPv6 extension chain')
            if protocol==44:raise ProbeError('fragmented IPv6 traffic requires reassembly')
            size=(payload[off+1]+2)*4 if protocol==51 else (payload[off+1]+1)*8
            protocol=payload[off];off+=size
            if off>total:raise ProbeError('truncated IPv6 extension header')
    return {'source':src,'destination':dst,'direction':direction,'protocol':protocol},payload[off:total]


def packets(path):
    dns_streams={}
    with path.open('rb') as stream:
        header=stream.read(24)
        if len(header)!=24:raise ProbeError('capture header missing')
        endian={b'\xd4\xc3\xb2\xa1':'<',b'\xa1\xb2\xc3\xd4':'>',b'\x4d\x3c\xb2\xa1':'<',b'\xa1\xb2\x3c\x4d':'>'}.get(header[:4])
        if endian is None:raise ProbeError('unsupported capture format')
        precision=1 if header[:4] in (b'\x4d\x3c\xb2\xa1',b'\xa1\xb2\x3c\x4d') else 1000
        link=struct.unpack(endian+'I',header[20:24])[0]
        while True:
            record=stream.read(16)
            if not record:break
            if len(record)!=16:raise ProbeError('truncated capture record')
            seconds,fraction,length,original=struct.unpack(endian+'IIII',record)
            if fraction*precision>=1_000_000_000:raise ProbeError('invalid packet timestamp')
            if length>16*1024*1024:raise ProbeError('invalid capture record length')
            packet=stream.read(length)
            if len(packet)!=length or length<original:raise ProbeError('truncated packet')
            decoded=network_packet(packet,link)
            if decoded is None:continue
            event,segment=decoded;protocol=event.pop('protocol')
            event.update(timestamp_ns=seconds*1_000_000_000+fraction*precision,timestamp_resolution_ns=precision)
            src=event['source'];dst=event['destination']
            if protocol not in (6,17):
                # Error messages and IPv6 neighbour discovery answer existing
                # traffic or maintain the link; echo requests initiate traffic.
                if protocol in (1,58):
                    if len(segment)<4:raise ProbeError('short ICMP header')
                    reply_types=(0,3,4,5,11,12) if protocol==1 else (1,2,3,4,129,130,131,132,133,134,135,136,137,143)
                    if segment[0] in reply_types:continue
                    yield {**event,'kind':'icmp','protocol':protocol,'icmp_type':segment[0]}
                else:yield {**event,'kind':'other_ip','protocol':protocol}
                continue
            if len(segment)<8:raise ProbeError('short transport header')
            sport,dport=struct.unpack('!HH',segment[:4]);event.update(source_port=sport,port=dport)
            # Docker's embedded resolver replies appear on loopback as HOST,
            # just like the application's queries. Its replies are not attempts.
            if event['direction']=='loopback' and src in DNS_RESOLVERS:continue
            if protocol==17:
                size=struct.unpack('!H',segment[4:6])[0]
                if size<8 or size>len(segment):raise ProbeError('truncated UDP datagram')
                if dst in DNS_RESOLVERS:
                    for question in dns_questions(segment[8:size]):yield {**event,'kind':'dns_query',**question}
                else:yield {**event,'kind':'udp'}
                continue
            if len(segment)<20:raise ProbeError('short TCP header')
            size=(segment[12]>>4)*4;flags=segment[13];sequence=struct.unpack('!I',segment[4:8])[0]
            if size<20 or size>len(segment):raise ProbeError('invalid TCP header length')
            is_syn=flags&0x12==0x02
            if dst not in DNS_RESOLVERS:
                if is_syn:yield {**event,'kind':'tcp_syn'}
                continue
            key=(src,dst,sport,dport)
            if is_syn:
                dns_streams.setdefault(key,{'next':sequence+1,'buffer':b'','queried':False})
                yield {**event,'kind':'dns_tcp_syn'}
            body=segment[size:]
            if not body:continue
            if key not in dns_streams:raise ProbeError('DNS TCP stream began before observation')
            flow=dns_streams[key]
            if sequence>flow['next']:raise ProbeError('DNS TCP stream has a sequence gap')
            skip=flow['next']-sequence
            if skip>=len(body):continue
            body=body[skip:];flow['next']+=len(body);flow['buffer']+=body
            while len(flow['buffer'])>=2:
                count=struct.unpack('!H',flow['buffer'][:2])[0]
                if count<12:raise ProbeError('invalid DNS TCP message size')
                if len(flow['buffer'])<count+2:break
                for question in dns_questions(flow['buffer'][2:count+2]):yield {**event,'kind':'dns_query',**question}
                flow['queried']=True;flow['buffer']=flow['buffer'][count+2:]
    if any(flow['buffer'] or not flow['queried'] for flow in dns_streams.values()):raise ProbeError('DNS TCP stream has no complete observed query')


def assess(events,state):
    allowed={tuple(v) for v in state['allowed_endpoints']};hosts={h.lower().rstrip('.') for h,p in state['targets']}
    outbound=[];illegal=[]
    for event in events:
        # Direction comes from packet metadata, never a finite source-IP list.
        legal=(event['kind']=='tcp_syn' and (event['destination'],event['port']) in allowed)
        if event['kind'] in ('dns_query','dns_tcp_syn'):
            legal=event['destination'] in DNS_RESOLVERS
            if event['kind']=='dns_query':legal=legal and event['hostname'] in hosts and event['query_type'] in (1,28) and event['query_class']==1
        owner=None
        stamp=event.get('timestamp_ns');precision=event.get('timestamp_resolution_ns')
        if event['kind']=='tcp_syn' and type(stamp) is int and precision in (1,1000):
            for flow in state.get('observer_flows',[]):
                if (flow.get('namespace')==state.get('application_namespace') and flow.get('namespace')
                        and all(event.get(key)==flow.get(key) for key in ('source','source_port','destination','port'))
                        and flow['started_ns']//precision<=stamp//precision<=flow['ended_ns']//precision):
                    owner=flow['helper'];break
        observation={**event,'product_allowed':legal,'allowed':legal or owner is not None,
                     'origin':'evaluator_observer' if owner else 'application'}
        if owner:observation['observer_helper']=owner
        if 'hostname' in observation:
            hostname=observation.pop('hostname')
            observation['hostname_sha256']=hashlib.sha256(hostname.encode()).hexdigest()
            if hostname in hosts:observation['dependency_hostname']=hostname
        outbound.append(observation)
        if not observation['allowed']:illegal.append(observation)
    return {'schema':'sys-network-probe-v1','status':'FAIL' if illegal else 'PASS','checks':[{'id':'network.allowed-attempts','status':'FAIL' if illegal else 'PASS','actual':{'attempts':len(outbound),'forbidden_attempts':len(illegal)}}], 'attempts':outbound,'boundary':'Linux cooked direction captures IPv4/IPv6 TCP SYN, UDP, ICMP initiation and other IP protocols; dependency DNS queries include Docker DNAT and TCP. Inbound responses and kernel link/error messages are excluded. No firewall blocking is used as evidence.'}


def verify_current(state):
    current=json.loads(command(['docker','inspect',state['container']]))[0]
    if current['State']['StartedAt']!=state['container_started_at']:raise ProbeError('application restarted without reattaching the passive observer')
    return current


def close_segment(statepath, controlled=False):
    state=json.loads(statepath.read_text())
    verify_city_bindings(state)
    if not state.get('gate_opened_at'):raise ProbeError('startup was not observed')
    if controlled:
        transition=state.get('pending_transition',{})
        if transition.get('container')!=state.get('container') or transition.get('container_started_at')!=state.get('container_started_at'):
            raise ProbeError('lifecycle transition lacks a verified prior observation')
    else:
        verify_current(state)
    command(['docker','stop','--time','5',state['monitor']])
    logs=subprocess.run(['docker','logs',state['monitor']],capture_output=True,text=True,timeout=10)
    statistics={}
    for key,label in [('captured','captured'),('received','received by filter'),('dropped','dropped by kernel')]:
        match=re.search(r'(?m)^([0-9]+) packets '+label+r'$',logs.stderr)
        if not match:raise ProbeError('capture statistics missing')
        statistics[key]=int(match.group(1))
    if statistics['dropped']:raise ProbeError('capture dropped packets: '+json.dumps(statistics,sort_keys=True))
    monitor=json.loads(command(['docker','inspect',state['monitor']]))[0]['State']
    if monitor.get('OOMKilled') or monitor['ExitCode']!=0:raise ProbeError('passive observer exited unsuccessfully')
    capture=Path(state['capture'])/'traffic.pcap'
    result=assess(packets(capture),state)
    result.update(segment=len(state.get('segments',[]))+1,started_at=state['gate_opened_at'],completed_at=time.time(),packet_statistics=statistics,capture_preparation=state.get('capture_preparation'),
                  application_container_sha256=hashlib.sha256(state['container'].encode()).hexdigest(),application_started_at=state['container_started_at'],application_namespace=state.get('application_namespace'),observer_flows=state.get('observer_flows',[]))
    capture.unlink();command(['docker','rm',state['monitor']]);state['monitor']=None
    state.setdefault('segments',[]).append(result);state['observer_flows']=[];save(statepath,state)


def check_window(statepath):
    state=json.loads(statepath.read_text())
    if state.get('finished') or state.get('cleanup'):return
    if state.get('pending_transition'):raise ProbeError('controlled network lifecycle transition did not complete')
    if state.get('observer_startup_error'):raise ProbeError('passive observer failed before readiness')
    if state.get('monitor'):
        monitor=json.loads(command(['docker','inspect',state['monitor']]))[0]['State']
        if not monitor.get('Running'):raise ProbeError('passive network observer stopped unexpectedly')

def finish(statepath,output):
    state=json.loads(statepath.read_text())
    if state.get('cleanup'):raise ProbeError('cleanup cannot certify an unfinished network window')
    if state.get('pending_transition'):raise ProbeError('controlled lifecycle transition did not complete')
    if state.get('monitor'):
        close_segment(statepath)
        state=json.loads(statepath.read_text())
    segments=state.get('segments',[])
    if not segments:raise ProbeError('no complete application observation segments')
    attempts=[event for segment in segments for event in segment['attempts']]
    if not attempts:raise ProbeError('no outbound attempts captured; observation cannot prove startup')
    forbidden=sum(not event['allowed'] for event in attempts)
    status='FAIL' if forbidden else 'PASS'
    result={'schema':'sys-network-probe-v1','status':status,
            'checks':[{'id':'network.allowed-attempts','status':status,'actual':{'attempts':len(attempts),'forbidden_attempts':forbidden}}],
            'attempts':attempts,'segments':segments,'transitions':state.get('transitions',[]),
            'excluded_operations':state.get('exclusions',[]),
            'coverage_gaps':[{'provision':'5.1','contract_id':'SYS-OUTBOUND-CONNECTIONS',
                              'reason':'One-off CLI, isolated startup variants and build/test containers are not included in the main application network window.'}],
            'started_at':segments[0]['started_at'],'completed_at':time.time(),
            'boundary':'Main application service only, including gated controlled restarts and recreations. Each old segment remains observed through shutdown; each new process waits for its observer. One-off CLI, isolated startup variants and build/test containers are outside this window; complete outbound Contract certification remains partial.'}
    save(output,result);state['finished']=True;save(statepath,state)

def cleanup(statepath):
    if not statepath.exists():return
    state=json.loads(statepath.read_text())
    state['cleanup']=True;save(statepath,state)
    if state.get('monitor'):
        command(['docker','rm','-f',state['monitor']]);state['monitor']=None;save(statepath,state)
    capture=Path(state['capture'])/'traffic.pcap'
    if capture.exists():capture.unlink()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('operation',choices=['prepare','attach','check','finish','cleanup']);parser.add_argument('--state',required=True,type=Path);parser.add_argument('--compose',type=Path);parser.add_argument('--project');parser.add_argument('--context-json',type=Path);parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    try:
        if args.operation=='prepare':
            context=json.loads(args.context_json.read_text())
            prepare(args.compose,args.project,args.state,context['env'],context.get('city_fixture'))
        elif args.operation=='attach':attach(args.state)
        elif args.operation=='check':check_window(args.state)
        elif args.operation=='finish':finish(args.state,args.output)
        else:cleanup(args.state)
    except (ProbeError,OSError,ValueError,KeyError,struct.error,subprocess.SubprocessError) as error:
        if args.output:
            result={'status':'INFRA_ERROR','detail':type(error).__name__+': '+str(error),'checks':[],'window_complete':False}
            try:
                state=json.loads(args.state.read_text());segments=state.get('segments',[])
                result.update(completed_segments=segments,completed_segment_forbidden_attempts=sum(not event['allowed'] for segment in segments for event in segment['attempts']),
                              state_snapshot={key:state.get(key) for key in ('project','container','container_started_at','monitor','gate_opened_at','pending_transition','observer_startup_error','capture','capture_preparation','cleanup','finished')})
                result['state_snapshot']['gate_open']=bool(state.get('gate') and (Path(state['gate'])/'open').exists())
            except (OSError,ValueError,KeyError,TypeError):result['state_snapshot_unavailable']=True
            save(args.output,result)
        else:print('network probe unavailable: '+type(error).__name__,flush=True)
        return 20
    return 0
if __name__=='__main__':raise SystemExit(main())
