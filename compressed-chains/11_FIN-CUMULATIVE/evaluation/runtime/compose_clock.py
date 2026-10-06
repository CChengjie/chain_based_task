#!/usr/bin/env python3
"""Forward fixed Docker Compose commands, advancing only an owned benchmark clock.

BENCHMARK_NOW is a business-clock RFC3339 value. The elapsed interval is measured
using the host's monotonic clock, never by subtracting wall-clock timestamps.
The initial baseline and monotonic origin are supplied once by run.sh. Candidate
source files and dedicated startup-variant overrides are never edited here.
"""
import argparse,json,math,os,re,stat,subprocess,sys,tempfile,time
from datetime import datetime,timedelta,timezone
from pathlib import Path
RFC3339=re.compile(r'^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})$')
class OwnershipError(ValueError):pass

def shared_monotonic():
 # Python 3.9 on macOS may use a process-relative monotonic origin. The
 # explicit POSIX clock is shared by the parent runner and every helper.
 if hasattr(time,'clock_gettime') and hasattr(time,'CLOCK_MONOTONIC'):
  return time.clock_gettime(time.CLOCK_MONOTONIC)
 if sys.platform=='darwin' and sys.version_info<(3,10):
  raise RuntimeError('a cross-process monotonic clock requires CLOCK_MONOTONIC or Python >= 3.10 on macOS')
 if sys.version_info<(3,5):raise RuntimeError('unsupported cross-process monotonic runtime')
 return time.monotonic()

def instant(value):
 if not isinstance(value,str) or not RFC3339.fullmatch(value):raise ValueError('not an explicit-offset RFC3339 instant')
 # Python 3.9 accepts only selected fractional widths. Normalize a valid
 # RFC3339 fraction to six digits, rounding upward so a persisted nanosecond
 # high-water mark can never be interpreted as an earlier microsecond.
 match=re.search(r'\.(\d+)',value)
 projected=value
 round_up=False
 if match:
  fraction=match.group(1)
  projected=value[:match.start(1)]+(fraction+'000000')[:6]+value[match.end(1):]
  round_up=len(fraction)>6 and any(d!='0' for d in fraction[6:])
 result=datetime.fromisoformat(projected.upper().replace('Z','+00:00')).astimezone(timezone.utc)
 return result+timedelta(microseconds=1) if round_up else result

def checked_file(path,owned_root):
 path=Path(path).absolute();root=Path(owned_root).absolute()
 if root.is_symlink() or '..' in root.parts:raise OwnershipError('owned root must be a real directory without parent traversal')
 if not root.is_dir():raise OwnershipError('owned root is not a directory')
 if root==path:raise OwnershipError('compose file must be below the owned root')
 try:relative=path.relative_to(root)
 except ValueError:raise OwnershipError('compose file is outside runner-owned work directory')
 if '..' in relative.parts:raise OwnershipError('compose file contains parent traversal')
 current=root
 for part in path.relative_to(root).parts:
  current=current/part
  if current.is_symlink():raise OwnershipError('compose path contains a symlink')
 info=path.lstat()
 if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.getuid():raise OwnershipError('compose file must be an owned ordinary file with one hard link')
 return path,info

def anchor_path(owned_root):
 root=Path(owned_root).absolute()
 path=root/'.coverage90-clock-anchor.json'
 if path.exists() or path.is_symlink():checked_file(path,root)
 return path

def atomic_owned_json(path,document,mode=0o600):
 fd,tmp=tempfile.mkstemp(prefix='.coverage90-clock-',suffix='.json',dir=path.parent)
 try:
  os.fchmod(fd,mode)
  with os.fdopen(fd,'w') as stream:json.dump(document,stream);stream.write('\n');stream.flush();os.fsync(stream.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)

def adopt_host_clock(path,app,owned_root,now_wall=None,now_monotonic=None):
 # Called only after a successful intentional empty-clock variant. The wall
 # reading establishes one new anchor; all subsequent progression is monotonic.
 checked_file(path,owned_root)
 wall=datetime.now(timezone.utc) if now_wall is None else instant(now_wall)
 mono=shared_monotonic() if now_monotonic is None else float(now_monotonic)
 if not math.isfinite(mono) or mono<0:raise ValueError('invalid monotonic anchor')
 ledger=anchor_path(owned_root)
 anchor={'schema':'owned-clock-mode-transition-v1','app':app,'reason':'successful_explicit_empty_benchmark_variant',
         'benchmark_base':wall.isoformat(timespec='microseconds').replace('+00:00','Z'),'started_at_monotonic':mono}
 atomic_owned_json(ledger,anchor)
 return {'status':'host_clock_adopted',**anchor}

def elapsed_baseline(app,benchmark_base,started_at_monotonic,owned_root,now_monotonic):
 original=(instant(benchmark_base),float(started_at_monotonic),'initial_controlled_anchor')
 anchors=[original]
 ledger=anchor_path(owned_root)
 if ledger.exists():
  anchor=json.loads(ledger.read_text())
  if anchor.get('schema')!='owned-clock-mode-transition-v1' or anchor.get('app')!=app:raise OwnershipError('clock ledger binding mismatch')
  anchors.append((instant(anchor['benchmark_base']),float(anchor['started_at_monotonic']),'explicit_empty_variant_host_anchor'))
 for _,start,_ in anchors:
  if not math.isfinite(start) or start<0 or now_monotonic<start:raise ValueError('monotonic anchor/elapsed interval invalid')
 # Retain the original controlled anchor as well: a deliberately future
 # benchmark may already have stored readings later than the host clock.
 return max(anchors,key=lambda anchor:anchor[0]+timedelta(seconds=now_monotonic-anchor[1]))

def advance(path,app,benchmark_base,started_at_monotonic,owned_root,now_monotonic=None):
 path,before=checked_file(path,owned_root)
 raw=path.read_bytes();document=json.loads(raw)
 environment=document.get('services',{}).get(app,{}).get('environment',{})
 if not isinstance(environment,dict):return {'status':'unchanged','reason':'environment is not a resolved mapping'}
 if 'BENCHMARK_NOW' not in environment:return {'status':'unchanged','reason':'BENCHMARK_NOW absent'}
 original=environment['BENCHMARK_NOW']
 try:current=instant(original)
 except (ValueError,TypeError):return {'status':'unchanged','reason':'BENCHMARK_NOW malformed; product validation must observe original input'}
 now=shared_monotonic() if now_monotonic is None else float(now_monotonic)
 try:baseline,start,anchor_source=elapsed_baseline(app,benchmark_base,started_at_monotonic,owned_root,now)
 except (ValueError,TypeError):raise ValueError('benchmark anchor must be explicit-offset RFC3339 with a monotonic origin')
 if not math.isfinite(start) or not math.isfinite(now) or start<0 or now<start:raise ValueError('monotonic origin/elapsed interval invalid')
 advanced=max(current,baseline+timedelta(seconds=now-start+2))
 if advanced==current:return {'status':'unchanged','reason':'current valid clock already at or ahead of elapsed baseline','value':original}
 environment['BENCHMARK_NOW']=advanced.isoformat(timespec='microseconds').replace('+00:00','Z')
 output=(json.dumps(document,indent=2,ensure_ascii=False)+'\n').encode()
 # Replace only our own working copy and refuse a changed file between read/write.
 again=path.lstat()
 if (again.st_ino,again.st_dev,again.st_mtime_ns,again.st_size)!=(before.st_ino,before.st_dev,before.st_mtime_ns,before.st_size):raise OwnershipError('working compose changed during clock preparation')
 fd,tmp=tempfile.mkstemp(prefix='.coverage90-clock-',suffix='.json',dir=path.parent)
 try:
  os.fchmod(fd,stat.S_IMODE(before.st_mode))
  with os.fdopen(fd,'wb') as stream:stream.write(output);stream.flush();os.fsync(stream.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return {'status':'advanced','anchor_source':anchor_source,'elapsed_monotonic_seconds':now-start,'previous':original,'value':environment['BENCHMARK_NOW']}

def should_advance(command,app):
 if not command:return False
 if command[0]=='run':
  # Only the owned SYS HTTPS cookie fixture shares durable state and needs
  # a fresh monotonic baseline. Intentional startup variants remain untouched.
  try: name=command[command.index('--name')+1]
  except (ValueError,IndexError):return False
  return bool(re.fullmatch(r'sys-https-cookie-[0-9a-f]{16}',name)) and command[-1]==app and '--no-deps' in command
 if command[0] not in ('start','restart','up'):return False
 # No implicit startup_variant "run" handling: its intentional clock override
 # remains under that case's control. A command without services affects all.
 values=[];skip=False
 argument_options={'--scale','--timeout','-t','--wait-timeout','--exit-code-from','--attach','--no-attach','--pull'}
 for token in command[1:]:
  if skip:skip=False;continue
  if token in argument_options:skip=True;continue
  if token.startswith('-'):continue
  values.append(token)
 return not values or app in values

def compose_commands(command,app,document):
 # Docker Compose restart/start retains an old container environment. Once a
 # clock is advanced, recreate only the owned app so that the process actually
 # receives it. Other services keep the requested operation.
 if not command or command[0] not in ('start','restart') or not should_advance(command,app):return [command]
 services=[];skip=False
 for token in command[1:]:
  if skip:skip=False;continue
  if token in ('--timeout','-t'):skip=True;continue
  if token.startswith('-'):continue
  services.append(token)
 others=[v for v in (services or document.get('services',{}).keys()) if v!=app]
 commands=[]
 if others:commands.append([command[0],*others])
 commands.append(['up','--detach','--force-recreate','--no-deps',app])
 return commands

def main():
 if sys.argv[1:]==['--read-monotonic']:
  try:print(shared_monotonic());return 0
  except RuntimeError as error:print('compose clock runtime unsupported: '+str(error),file=sys.stderr);return 30
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',required=True);p.add_argument('--file',type=Path,required=True);p.add_argument('--app',required=True);p.add_argument('--benchmark-base',required=True);p.add_argument('--started-at-monotonic',type=float,required=True);p.add_argument('--owned-root',type=Path,required=True);p.add_argument('--advance-only',action='store_true');p.add_argument('--adopt-host-clock',action='store_true');p.add_argument('command',nargs=argparse.REMAINDER);args=p.parse_args()
 command=args.command
 if command and command[0]=='--':command=command[1:]
 if not args.advance_only and not args.adopt_host_clock and not command:p.error('a compose command is required unless --advance-only is used')
 try:
  checked_file(args.file,args.owned_root)
  if args.adopt_host_clock:
   print(json.dumps(adopt_host_clock(args.file,args.app,args.owned_root)));return 0
  if not args.advance_only and command and command[0] in ('start','restart','up','run') and should_advance(command,args.app):
   stopped=subprocess.run(['docker','compose','--project-name',args.project,'--file',str(args.file),'stop',args.app])
   if stopped.returncode:return stopped.returncode
  if args.advance_only or should_advance(command,args.app):
   result=advance(args.file,args.app,args.benchmark_base,args.started_at_monotonic,args.owned_root)
   if args.advance_only:print(json.dumps(result));return 0
 except (OSError,ValueError,RuntimeError,json.JSONDecodeError) as error:
  print('compose clock preparation failed: '+str(error),file=sys.stderr);return 30
 # Preserve Compose stdout exactly: SYS bodies parse config/log output.
 try:
  document=json.loads(args.file.read_text())
  for operation in compose_commands(command,args.app,document):
   result=subprocess.run(['docker','compose','--project-name',args.project,'--file',str(args.file),*operation])
   if result.returncode:return result.returncode
  return 0
 except OSError as error:
  print('compose invocation failed: '+str(error),file=sys.stderr);return 30
if __name__=='__main__':sys.exit(main())
