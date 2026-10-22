#!/usr/bin/env python3
"""Run only the bundled DATA probe, with fixed per-group wall-time budgets."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

GROUPS=('all','gateway','lists','events','sink','integration','import','cli')
BUDGETS={group:3600 if group=='import' else 900 for group in GROUPS if group!='all'}
BUDGETS['all']=sum(BUDGETS.values())

def parse_args(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',required=True)
    parser.add_argument('--context-json',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--group',choices=GROUPS,default='all')
    return parser.parse_args(argv)

def command(args):
    return [sys.executable,str(Path(__file__).resolve().with_name('data_probe.py')),
            '--base-url',args.base_url,'--context-json',str(args.context_json),'--output',str(args.output),'--group',args.group]

def main(argv=None):
    args=parse_args(argv)
    budget=BUDGETS[args.group]
    print('[data] '+args.group+'; observer budget '+str(budget)+'s',file=sys.stderr,flush=True)
    process=subprocess.Popen(command(args),start_new_session=True)
    try:return process.wait(timeout=budget)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid,signal.SIGTERM)
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid,signal.SIGKILL);process.wait(timeout=5)
        args.output.write_text(json.dumps({'schema':'data-probe-timeout-v1','status':'INFRA_ERROR','checks':[],
            'coverage_gaps':['DATA '+args.group+' observation exceeded the fixed '+str(budget)+' second budget; completion unverified']})+'\n')
        return 20

if __name__=='__main__':sys.exit(main())
