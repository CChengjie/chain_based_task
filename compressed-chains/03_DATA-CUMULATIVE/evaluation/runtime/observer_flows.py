"""Exact TCP ownership receipts from fixed evaluator namespace listeners."""
import ipaddress
import json
from pathlib import Path
import re
import subprocess

# Executed only in evaluator-owned helpers. Binding before connect records the
# source port even when the kernel refuses the connection. No payload is kept.
CONNECT_SOURCE = '''import ipaddress,json,socket,time
observer_flows=[]
def observer_connection(address,timeout=socket._GLOBAL_DEFAULT_TIMEOUT,source_address=None,**kwargs):
    host,port=address;ip=ipaddress.ip_address(host)
    if not ip.is_loopback or source_address is not None:
        raise ValueError('observer target must be numeric loopback')
    connection=socket.socket(socket.AF_INET6 if ip.version==6 else socket.AF_INET,socket.SOCK_STREAM)
    if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:connection.settimeout(timeout)
    connection.bind(('::1' if ip.version==6 else '127.0.0.1',0))
    source=connection.getsockname()
    flow={'source':source[0],'source_port':source[1],'destination':str(ip),'port':int(port)}
    flow['started_ns']=time.time_ns()
    try:
        connection.connect((host,port))
        return connection
    except BaseException:
        connection.close()
        raise
    finally:
        flow['ended_ns']=time.time_ns();observer_flows.append(flow)
socket.create_connection=observer_connection
'''


def _register(statepath, container, helper, observed):
    """Register trusted script output only against its current captured namespace."""
    statepath=Path(statepath)
    state=json.loads(statepath.read_text())
    # An isolated startup variant is outside the main application's capture.
    if state.get('container')!=container:return False
    if not state.get('monitor') or state.get('finished') or state.get('cleanup'):
        raise ValueError('observer flow has no active application capture')
    if (not re.fullmatch(r'(sys-shutdown|c311-startup)-observer-[a-f0-9]{32}',helper)
            or not re.fullmatch(r'net:\[[0-9]+\]',observed.get('namespace',''))
            or observed.get('namespace')!=state.get('application_namespace')):
        raise ValueError('observer flow namespace or helper identity mismatch')
    completed=subprocess.run(['docker','inspect',helper],capture_output=True,text=True,check=True,timeout=10)
    info=json.loads(completed.stdout)[0]
    if (info.get('Name')!='/'+helper or info.get('HostConfig',{}).get('NetworkMode')!='container:'+container
            or info.get('Config',{}).get('Image')!='python:3.12-alpine'
            or info.get('Config',{}).get('User')!='65534:65534'):
        raise ValueError('observer helper ownership could not be verified')
    flows=observed.get('observer_flows')
    if not isinstance(flows,list) or not flows:raise ValueError('observer connection receipts are missing')
    verified=[]
    for flow in flows:
        if (not isinstance(flow,dict) or set(flow)!={'source','source_port','destination','port','started_ns','ended_ns'}
                or not all(type(flow[key]) is int for key in ('source_port','port','started_ns','ended_ns'))
                or not 1<=flow['source_port']<=65535 or not 1<=flow['port']<=65535
                or not 0<flow['started_ns']<=flow['ended_ns']
                or flow['ended_ns']-flow['started_ns']>10_000_000_000
                or not ipaddress.ip_address(flow['source']).is_loopback
                or not ipaddress.ip_address(flow['destination']).is_loopback):
            raise ValueError('observer connection receipt is unreadable')
        verified.append({**flow,'helper':helper,'namespace':observed['namespace']})
    state.setdefault('observer_flows',[]).extend(verified)
    statepath.write_text(json.dumps(state,indent=2)+'\n')
    return True


def register(statepath, container, helper, observed):
    try:
        return _register(statepath,container,helper,observed)
    except (AttributeError,IndexError,KeyError,TypeError) as error:
        raise ValueError('observer ownership receipt has an unreadable shape') from error
