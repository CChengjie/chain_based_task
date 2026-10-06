#!/usr/bin/env python3
"""Only dispose registered child deployments owned by this evaluator run."""
import argparse,json,re,subprocess
from pathlib import Path

def commands(work,owner):
    work=work.resolve();registry=work/'ops-owned-projects.json'
    if not registry.exists():return []
    if registry.is_symlink():raise ValueError('owned registry cannot be symlink')
    rows=json.loads(registry.read_text())
    if not isinstance(rows,list) or len(rows)>16:raise ValueError('invalid owned registry')
    result=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!= {'project','compose_file'}:raise ValueError('invalid registry row')
        project=row['project'];path=Path(row['compose_file'])
        if not isinstance(project,str) or not re.fullmatch(re.escape(owner)+r'-restore(?:-negative|-[a-f0-9]{10})',project):raise ValueError('foreign owned project rejected')
        if path.is_symlink() or path.resolve().parent!=work or path.name!=project+'.json' or not path.is_file():raise ValueError('foreign owned compose path rejected')
        if not isinstance(json.loads(path.read_text()).get('services'),dict):raise ValueError('owned compose services missing')
        command=['docker','compose','-p',project,'-f',str(path),'down','--volumes','--remove-orphans']
        if command not in result:result.append(command)
    return result

def cleanup(work,owner):
    rows=[];failed=False
    for command in commands(work,owner):
        try:code=subprocess.run(command,capture_output=True,timeout=30).returncode
        except subprocess.TimeoutExpired:code=124
        rows.append({'project':command[3],'exit_code':code});failed|=code!=0
    return rows,failed

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work-dir',type=Path,required=True);p.add_argument('--owner',required=True);a=p.parse_args()
    try:rows,failed=cleanup(a.work_dir,a.owner);print(json.dumps({'schema':'ops-owned-cleanup-v1','projects':rows}));raise SystemExit(1 if failed else 0)
    except (ValueError,OSError,TypeError) as e:print(json.dumps({'schema':'ops-owned-cleanup-v1','status':'invalid_registry','reason':type(e).__name__}));raise SystemExit(2)
