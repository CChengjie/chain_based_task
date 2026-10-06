#!/usr/bin/env python3
"""Clock evidence comes from deployment/process observations, never product timestamps."""
import argparse,json,re,subprocess,time
from datetime import datetime,timezone
from fractions import Fraction
from pathlib import Path
from rfc3339 import rfc3339_instant
TOLERANCE=Fraction(5)
def expected_clock(inspected,wall):
 state=inspected.get('State',{})
 if state.get('Status')!='running':raise ValueError('clock fixture application is not running')
 env=dict(x.split('=',1) for x in inspected.get('Config',{}).get('Env',[]) if '=' in x)
 baseline=env.get('BENCHMARK_NOW','')
 if not baseline:return wall,'host_wall_clock'
 launched=rfc3339_instant(state['StartedAt'])
 if wall<launched:raise ValueError('host wall clock before process launch; cannot bind elapsed time')
 return rfc3339_instant(baseline)+wall-launched,'controlled_runtime_benchmark'
def observe(compose,app):
 ids=subprocess.run(compose+['ps','-q',app],capture_output=True,text=True,check=True,timeout=10).stdout.split()
 if len(ids)!=1:raise ValueError('exactly one runtime application container required')
 inspected=json.loads(subprocess.run(['docker','inspect',ids[0]],capture_output=True,text=True,check=True,timeout=10).stdout)
 if len(inspected)!=1:raise ValueError('runtime application observation unavailable')
 value,mode=expected_clock(inspected[0],rfc3339_instant(datetime.now(timezone.utc).isoformat()))
 return value,mode,ids[0]
def snapshot(saved,key,phase,compose,app):
 if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*',key):raise ValueError('unsafe clock fixture key')
 value,mode,container=observe(compose,app);path=saved/('save-'+key)
 previous=json.loads(path.read_text()) if path.is_file() else None
 if phase=='after' and previous is None:raise ValueError('request-start clock observation unavailable')
 if phase=='before' and previous:return previous
 lower=value-TOLERANCE if previous is None else Fraction(previous['lower'])
 # A mid-case clock-mode/container transition cannot silently enlarge bounds.
 if previous and (previous['container']!=container or previous['mode']!=mode):raise ValueError('clock fixture process/mode changed during observed scenario')
 result={'schema':'runtime-business-clock-bounds-v1','mode':mode,'container':container,'lower':str(lower),'upper':str(value+TOLERANCE),'tolerance_seconds':5}
 path.write_text(json.dumps(result)+'\n');return result
def validate(response,fixture,fields):
 if not fields or any(not isinstance(field,str) or not field for field in fields):raise ValueError('nonempty timestamp fields required')
 if fixture.get('schema')!='runtime-business-clock-bounds-v1':raise ValueError('invalid clock bounds provenance')
 lower,upper=Fraction(fixture['lower']),Fraction(fixture['upper'])
 if lower>upper:raise ValueError('inverted clock observation bounds')
 try:values=[rfc3339_instant(response[field]) for field in fields]
 except (KeyError,TypeError,ValueError):return {'valid':False,'reason':'required product timestamp missing or invalid','mode':fixture['mode'],'fields':fields}
 return {'valid':all(lower<=value<=upper for value in values) and values==sorted(values),'mode':fixture['mode'],'fields':fields,'lower':str(lower),'upper':str(upper),'observed':[str(x) for x in values]}
def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
 s=sub.add_parser('snapshot');s.add_argument('--saved-dir',type=Path,required=True);s.add_argument('--key',required=True);s.add_argument('--phase',choices=['before','after'],required=True);s.add_argument('--project',required=True);s.add_argument('--compose',required=True);s.add_argument('--app',required=True)
 c=sub.add_parser('check');c.add_argument('--response',type=Path,required=True);c.add_argument('--fixture',type=Path,required=True);c.add_argument('--fields',required=True)
 a=p.parse_args()
 if a.action=='snapshot':print(json.dumps(snapshot(a.saved_dir,a.key,a.phase,['docker','compose','--project-name',a.project,'--file',a.compose],a.app)))
 else:
  response=json.loads(a.response.read_text());result=validate(response,json.loads(a.fixture.read_text()),a.fields.split(','));print(json.dumps({'product':response,'business_clock_fixture':result}))
if __name__=='__main__':main()
