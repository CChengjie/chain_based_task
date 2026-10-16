#!/usr/bin/env python3
"""Run two sequential complete candidates with frozen inputs and real lifetimes.

No case selection, clock override, release mode, product repair, or automatic
retry is performed. A failed run stops the pair and preserves all evidence.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
E=Path(__file__).resolve().parents[1]
TASK=E.parent

class RunInterrupted(KeyboardInterrupt):
    def __init__(self, signum):
        self.signum=signum
        super().__init__('complete candidate interrupted')

def interrupt(signum, frame):
    raise RunInterrupted(signum)

def stop_candidate(process):
    """Signal only the new session we own, then allow run.sh to clean up."""
    result={'process_reaped':False,'group_exited':False,'forced_kill':False}
    def wait_group(deadline):
        while True:
            try:os.killpg(process.pid,0)
            except ProcessLookupError:return True
            remaining=deadline-time.monotonic()
            if remaining<=0:return False
            time.sleep(min(.1,remaining))
    try:
        deadline=time.monotonic()+60
        try:os.killpg(process.pid,signal.SIGTERM)
        except ProcessLookupError:pass
        try:
            process.wait(timeout=max(0,deadline-time.monotonic()))
            result['process_reaped']=True
            result['group_exited']=wait_group(deadline)
        except subprocess.TimeoutExpired:pass
        if not result['process_reaped'] or not result['group_exited']:
            result['forced_kill']=True
            deadline=time.monotonic()+10
            try:os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            process.wait(timeout=max(0,deadline-time.monotonic()))
            result['process_reaped']=True
            result['group_exited']=wait_group(deadline)
        result['exit_code']=process.returncode
    except (OSError,subprocess.SubprocessError) as error:
        result['error']=type(error).__name__
    return result

def interruption_result(root, number, started, error, cleanup):
    summaries=list(root.glob('*-candidate/summary.json'))
    summary={}
    if len(summaries)==1:
        try:summary=json.loads(summaries[0].read_text())
        except (OSError,ValueError):pass
    return {'round':number,'status':'INTERRUPTED' if isinstance(error,KeyboardInterrupt) else 'RUNNER_ERROR',
            'signal':getattr(error,'signum',signal.SIGINT if isinstance(error,KeyboardInterrupt) else None),
            'error':type(error).__name__,'elapsed_seconds':round(time.monotonic()-started,3),
            'summary':str(summaries[0]) if len(summaries)==1 else None,
            'cleanup_status':summary.get('cleanup_status'),'runner_cleanup':cleanup,
            'real_lifetimes_complete':False}

def acceptance_checks(summary):
    """Require actual execution, including partial assertions and cleanup."""
    cases=summary.get('cases',[])
    applicable=[row for row in cases if row.get('applicable') is True]
    active=[row for row in summary.get('contracts',[])
            if row.get('coverage')=='active' and row.get('applicability','applicable')=='applicable']
    return {
        'cleanup_complete':type(summary.get('cleanup_status')) is int and summary['cleanup_status']==0,
        'source_bindings_unchanged':summary.get('candidate_source_unchanged') is True and summary.get('evaluator_source_unchanged') is True,
        'all_applicable_assertions_passed':bool(applicable) and all(row.get('status')=='PASS' for row in applicable)
            and len(applicable)==summary.get('applicable_assertions')
            and len(applicable)==summary.get('passed_assertions') and summary.get('failed_assertions')==0,
        'all_active_contracts_executed':bool(active) and all(row.get('status')=='PASS' and row.get('observed_status')=='PASS' for row in active)
            and len(active)==summary.get('contract_counts',{}).get('executed')
            and len(active)==summary.get('contract_counts',{}).get('passed'),
    }

def frozen_inputs(candidate):
    manifest=json.loads((E/'config/manifest.json').read_text())
    files=[Path(__file__).resolve(),E/'run.sh',*sorted((E/'config').glob('*.json')),
           *(E/path for path in manifest['evaluator_artifacts_sha256']),TASK/'R/work-order.md',TASK/'R/contract-dag.yaml']
    sources=json.loads((TASK/'input-sources.json').read_text())
    files += [TASK/'input-sources.json',TASK/'B/constraints.md',TASK/'B/customer-context.md',TASK/'B/current-system.md']
    files += [TASK/item['path'] for item in [sources['normative_work_order'],*sources['inputs']]]
    files += [path for path in sorted(candidate.rglob('*')) if path.is_file() and path.name!='.DS_Store' and '__pycache__' not in path.parts and '.git' not in path.parts]
    return {str(path.relative_to(TASK)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    candidate=TASK/'ref-answer/customer-system';initial=frozen_inputs(candidate)
    (output/'frozen-inputs.json').write_text(json.dumps(initial,indent=2)+'\n')
    env=os.environ.copy()
    if any(env.get(key) for key in ('EVAL_CASE_IDS','C311_BENCHMARK_NOW','EVAL_CLOCK_SCALE')):
        raise ValueError('diagnostic selection or clock overrides must be unset')
    env.pop('EVIDENCE_ROOT',None)
    results=[];previous=None
    for number in (1,2):
        if frozen_inputs(candidate)!=initial:raise ValueError('product or evaluator changed before full run')
        root=output/('round-'+str(number));root.mkdir();env['EVIDENCE_ROOT']=str(root)
        started=time.monotonic();log_path=root/'runner.log'
        print('Starting complete candidate round '+str(number)+'; real 8-hour lifetime checks enabled.',flush=True)
        process=awake=None
        previous_handlers={signum:signal.signal(signum,interrupt) for signum in (signal.SIGINT,signal.SIGTERM)}
        try:
            with log_path.open('w') as log:
                process=subprocess.Popen(['bash','./run.sh','--candidate',str(candidate)],cwd=E,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
                # Avoid host sleep while this explicitly requested long evaluation runs.
                awake=subprocess.Popen(['caffeinate','-i','-w',str(process.pid)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) if sys.platform=='darwin' else None
                while process.poll() is None:
                    if time.monotonic()-started>12*3600:
                        raise TimeoutError('complete candidate exceeded 12-hour bound')
                    time.sleep(30)
                code=process.returncode
        except BaseException as error:
            # A second terminal signal must not interrupt owned-resource cleanup.
            for signum in previous_handlers:signal.signal(signum,signal.SIG_IGN)
            cleanup=stop_candidate(process) if process is not None else {'process_reaped':True,'group_exited':True,'forced_kill':False,'not_started':True}
            result=interruption_result(root,number,started,error,cleanup)
            results.append(result)
            (root/'interruption.json').write_text(json.dumps(result,indent=2)+'\n')
            (output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
            print(json.dumps(result),flush=True)
            raise
        finally:
            try:
                if awake and awake.poll() is None:
                    awake.terminate()
                    try:awake.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        awake.kill();awake.wait(timeout=10)
            finally:
                for signum,handler in previous_handlers.items():signal.signal(signum,handler)
        summaries=list(root.glob('*-candidate/summary.json'))
        if len(summaries)!=1:raise ValueError('round does not contain exactly one candidate summary')
        summary=json.loads(summaries[0].read_text())
        long_receipts=[]
        for path in (summaries[0].parent/'requests').glob('sys-probe-*.json'):
            receipt=json.loads(path.read_text())
            if receipt.get('schema')=='sys-long-horizon-v1':long_receipts.append(receipt)
        real_lifetimes=(len(long_receipts)==1 and long_receipts[0].get('status')=='PASS'
                        and long_receipts[0].get('elapsed_seconds',0)>=8*3600)
        stable=[{key:item.get(key) for key in ('contract_id','status','observed_status','score','applicability','coverage')} for item in summary.get('contracts',[])]
        result={'round':number,'exit_code':code,'elapsed_seconds':round(time.monotonic()-started,3),'summary':str(summaries[0]),'status':summary.get('status'),'score':summary.get('score'),'assertion_score':summary.get('assertion_score'),'real_lifetimes_complete':real_lifetimes,'inputs_unchanged':frozen_inputs(candidate)==initial,'stable_contract_results_match_prior':None if previous is None else stable==previous,**acceptance_checks(summary)}
        results.append(result);(output/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(result),flush=True)
        if code!=0 or result['status']!='PASS' or not result['inputs_unchanged']:raise RuntimeError('candidate round did not pass unchanged; retained for diagnosis')
        if result['score']!=100 or result['assertion_score']!=100 or not real_lifetimes:raise RuntimeError('complete score or real-lifetime acceptance criteria not met')
        if not all(acceptance_checks(summary).values()):raise RuntimeError('assertion, active execution, cleanup or source binding acceptance failed')
        if previous is not None and stable!=previous:raise RuntimeError('Contract outcomes changed between complete runs')
        previous=stable
    print('Both complete candidate rounds passed with identical frozen inputs and stable Contract outcomes.',flush=True)
if __name__=='__main__':main()
