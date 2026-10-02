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

def instant(value):
 if not isinstance(value,str) or not RFC3339.fullmatch(value):raise ValueError('not an explicit-offset RFC3339 instant')
 return datetime.fromisoformat(value.upper().replace('Z','+00:00')).astimezone(timezone.utc)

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

def advance(path,app,benchmark_base,started_at_monotonic,owned_root,now_monotonic=None):
 path,before=checked_file(path,owned_root)
 raw=path.read_bytes();document=json.loads(raw)
 environment=document.get('services',{}).get(app,{}).get('environment',{})
 if not isinstance(environment,dict):return {'status':'unchanged','reason':'environment is not a resolved mapping'}
 if 'BENCHMARK_NOW' not in environment:return {'status':'unchanged','reason':'BENCHMARK_NOW absent'}
 original=environment['BENCHMARK_NOW']
 try:current=instant(original)
 except (ValueError,TypeError):return {'status':'unchanged','reason':'BENCHMARK_NOW malformed; product validation must observe original input'}
 try:baseline=instant(benchmark_base)
 except (ValueError,TypeError):raise ValueError('initial benchmark baseline must be explicit-offset RFC3339')
 start=float(started_at_monotonic);now=time.monotonic() if now_monotonic is None else float(now_monotonic)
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
 return {'status':'advanced','elapsed_monotonic_seconds':now-start,'previous':original,'value':environment['BENCHMARK_NOW']}

def should_advance(command,app):
 if not command or command[0] not in ('restart','up'):return False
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

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',required=True);p.add_argument('--file',type=Path,required=True);p.add_argument('--app',required=True);p.add_argument('--benchmark-base',required=True);p.add_argument('--started-at-monotonic',type=float,required=True);p.add_argument('--owned-root',type=Path,required=True);p.add_argument('--advance-only',action='store_true');p.add_argument('command',nargs=argparse.REMAINDER);args=p.parse_args()
 command=args.command
 if command and command[0]=='--':command=command[1:]
 if not args.advance_only and not command:p.error('a compose command is required unless --advance-only is used')
 try:
  checked_file(args.file,args.owned_root)
  if args.advance_only or should_advance(command,args.app):
   result=advance(args.file,args.app,args.benchmark_base,args.started_at_monotonic,args.owned_root)
   if args.advance_only:print(json.dumps(result));return 0
 except (OSError,ValueError,json.JSONDecodeError) as error:
  print('compose clock preparation failed: '+str(error),file=sys.stderr);return 30
 # Preserve Compose stdout exactly: SYS bodies parse config/log output.
 try:return subprocess.run(['docker','compose','--project-name',args.project,'--file',str(args.file),*command]).returncode
 except OSError as error:
  print('compose invocation failed: '+str(error),file=sys.stderr);return 30
if __name__=='__main__':sys.exit(main())
