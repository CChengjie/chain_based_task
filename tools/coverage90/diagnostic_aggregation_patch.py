#!/usr/bin/env python3
"""Fix diagnostic omission/aggregation; replay preserved evidence without product calls."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def patch_runner(text):
    old='$case.steps[]? | .assertions[]? |'
    new='$case.steps | .. | objects | .assertions? // empty | .[] |'
    if old in text:
        text=text.replace(old,new,1)
    elif new not in text:
        raise ValueError('diagnostic omission anchor absent')
    # An omitted assertion or an unmet fixture is unmeasured, never a failure.
    text=text.replace('any($checks[];.status=="BLOCKED" or .status=="SKIPPED")',
                      'any($checks[];.status=="BLOCKED" or .status=="SKIPPED" or .status=="NOT_EVALUATED")')
    text=text.replace('any($observables[].assertion_results[];.status=="BLOCKED") or ($prefix!=',
                      'any($observables[].assertion_results[];.status=="BLOCKED" or .status=="SKIPPED" or .status=="NOT_EVALUATED") or ($prefix!=')
    # CMP/AUT give real failures precedence; preserve that behavior while
    # recognising omissions before their old final fallback to FAIL.
    text=text.replace('then "FAIL" elif any($checks[];.status=="SKIPPED"',
                      'then "FAIL" elif any($checks[];.status=="NOT_EVALUATED") then "NOT_EVALUATED" elif any($checks[];.status=="SKIPPED"')
    text=text.replace('then "FAIL" elif any($observables[].assertion_results[];.status=="SKIPPED"',
                      'then "FAIL" elif any($observables[].assertion_results[];.status=="NOT_EVALUATED") then "NOT_EVALUATED" elif any($observables[].assertion_results[];.status=="SKIPPED"')
    # AUT's lookup must retain explicit omission receipts even though they
    # are intentionally not applicable product observations.
    text=text.replace('.applicable==true or (.status=="SKIPPED"',
                      '.applicable==true or .status=="NOT_EVALUATED" or (.status=="SKIPPED"')
    # The fallback also references this jq variable; previously it was unbound.
    anchor='jq -n --slurpfile cases "$assertion_array_file" --arg version "$RUNNER_VERSION"'
    replacement='jq -n --slurpfile cases "$assertion_array_file" --arg case_prefix "${EVAL_CASE_PREFIX:-}" --arg version "$RUNNER_VERSION"'
    if anchor in text:text=text.replace(anchor,replacement,1)
    elif 'case_prefix:$case_prefix' in text and replacement not in text:
        raise ValueError('fallback jq anchor absent')
    return text


def declared(case):
    def walk(value):
        if isinstance(value,dict):
            yield from value.get('assertions',[])
            for key,item in value.items():
                if key!='assertions':yield from walk(item)
        elif isinstance(value,list):
            for item in value:yield from walk(item)
    yield from walk(case['steps'])


def replay(runner, cases_path, projection, evidence, output):
    """Derive aggregation from unchanged runtime results plus omission declarations."""
    text=patch_runner(runner.read_text())
    case_data=json.loads(cases_path.read_text())
    selection=json.loads((evidence/'case-selection.json').read_text())
    selected=set(selection['selected_case_ids'])
    raw_path=evidence/'assertions.jsonl'
    raw=[json.loads(line) for line in raw_path.read_text().splitlines()]
    recorded={item['assertion_id'] for item in raw}
    declared_ids={a['id'] for c in case_data['cases'] for a in declared(c)}
    declared_ids.update(json.loads(projection.read_text())['controls']['assertion_ids'])
    if not recorded<=declared_ids:raise ValueError('runtime evidence contains unregistered assertions')
    derived=list(raw); additions=[]; selected_missing=[]
    for case in case_data['cases']:
        for assertion in declared(case):
            aid=assertion['id']
            if aid in recorded:continue
            if case['id'] in selected:
                selected_missing.append(aid);continue
            additions.append(aid)
            derived.append({'assertion_id':aid,'case_id':case['id'],
                            'status':'NOT_EVALUATED','applicable':False,
                            'reason':'derived omission declaration: excluded exact case; no product execution'})
    if selected_missing:raise ValueError('selected runtime assertions missing: '+','.join(selected_missing))
    output.mkdir(parents=True,exist_ok=True)
    array=output/'assertions-derived.json'
    array.write_text(json.dumps(derived,ensure_ascii=False,indent=2)+'\n')
    start=text.index('    contract_json="$(jq -n')
    query=text[text.index("'\n",start)+2:text.index("\n    ' 2>/dev/null)",start)]
    if '($assertions[0]) as $assertions' not in query:
        array=output/'assertions-derived.jsonl'
        array.write_text(''.join(json.dumps(item,ensure_ascii=False)+'\n' for item in derived))
    result=subprocess.run(['jq','-n','--slurpfile','projection',str(projection),
                           '--slurpfile','assertions',str(array),'--arg','prefix','',
                           '--argjson','valid','true',query],capture_output=True,text=True)
    if result.returncode:raise ValueError(result.stderr)
    contracts=json.loads(result.stdout)
    missing=[a['assertion_id'] for c in contracts for o in c['observables']
             for a in o['assertion_results'] if a['status']=='MISSING']
    if missing:raise ValueError('projection assertions missing: '+','.join(missing))
    from collections import Counter
    result_data={'status':'DIAGNOSTIC_DERIVED_AGGREGATION','execution_scope':'diagnostic_subset',
                 'full_evidence':False,'release_eligible':False,'score':None,'assertion_score':None,
                 'source_runtime_summary':str((evidence/'summary.json').resolve()),
                 'original_status':json.loads((evidence/'summary.json').read_text()),
                 'source_bindings':{str(p.resolve()):digest(p) for p in [runner,cases_path,projection,raw_path]},
                 'patched_runner_sha256':hashlib.sha256(text.encode()).hexdigest(),
                 'selected_case_ids':sorted(selected),'added_omission_ids':additions,
                 'runtime_assertion_statuses':dict(Counter(a['status'] for a in raw if a['status']!='NOT_EVALUATED')),
                 'runtime_applicable_assertion_statuses':dict(Counter(a['status'] for a in raw if a.get('applicable'))),
                 'derived_assertion_statuses':dict(Counter(a['status'] for a in derived)),
                 'contract_observation_statuses':dict(Counter(c['observed_status'] for c in contracts)),
                 'contracts':contracts,'limitations':['Offline aggregation repair only; no additional product request executed.',
                 'Missing excluded nested declarations become NOT_EVALUATED only; recorded observations unchanged.',
                 'Partial contract semantics and omitted cases remain unverified.']}
    (output/'summary-derived.json').write_text(json.dumps(result_data,ensure_ascii=False,indent=2)+'\n')
    return {k:result_data[k] for k in ['status','runtime_assertion_statuses','derived_assertion_statuses','contract_observation_statuses']}|{'added_omissions':len(additions)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(dest='command',required=True)
    install=sub.add_parser('install');install.add_argument('runner',type=Path,nargs='+')
    derive=sub.add_parser('replay')
    for name in ['runner','cases','projection','evidence','output']:derive.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    if args.command=='install':
        for path in args.runner:path.write_text(patch_runner(path.read_text()))
    else:print(json.dumps(replay(args.runner,args.cases,args.projection,args.evidence,args.output),indent=2))
