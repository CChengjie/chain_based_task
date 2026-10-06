#!/usr/bin/env python3
"""Build provisional late-stage workorder evaluators, never candidate/pass lineage."""
import argparse, copy, hashlib, json, re, shutil, subprocess, sys
from collections import defaultdict
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools/coverage90'))
from integrate import assertions, isolate_destructive_cases
BASE=Path(__file__).resolve().parent
TASKS=['06_FED-CUMULATIVE','07_RPT-CUMULATIVE','08_WEB-CUMULATIVE','09_C311-CUMULATIVE','10_OPS-CUMULATIVE']
def read(p):return json.loads(p.read_text())
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(path):
    lines=path.read_text().splitlines(keepends=True);rows={};current=None;table=False;first=False
    for n,line in enumerate(lines,1):
        m=re.match(r'^\*\*(\d+\.\d+(?:\([a-z]\))?)\*\*',line)
        if m:
            current=m[1];rows[current]={'line':n};table='Each row is independently addressable' in line;first=table;continue
        if table and current and line.startswith('|'):
            if first:first=False;continue
            cells=[c.strip() for c in line.split('|') if c.strip()]
            if len(cells)<2 or re.fullmatch('-+',cells[0]) or cells[0] in ['Input','Family','Vocabulary']:continue
            rows[current+'['+cells[0].replace('`','')+']']={'line':n}
        m=re.match(r'^\*\*\(([a-z])\)\*\*',line)
        if m and current:rows[current+'('+m[1]+')']={'line':n}
    starts=sorted({r['line'] for r in rows.values()})
    for loc,row in rows.items():
        row['end_line']=next((n-1 for n in starts if n>row['line']),len(lines));row['text']=''.join(lines[row['line']-1:row['end_line']]);row['text_sha256']=hashlib.sha256(row['text'].encode()).hexdigest()
    return rows

def runner(text):
    text=text.replace('[[ "$TASK_ID" == 05_AUT-CUMULATIVE ]]','[[ "$TASK_ID" =~ ^(05_AUT|06_FED|07_RPT|08_WEB|09_C311|10_OPS)-CUMULATIVE$ ]]')
    text=text.replace('["active","partial","deferred"]','["active","partial","deferred","planned","not_applicable"]')
    text=text.replace('if .coverage=="deferred" then','if (.coverage|IN("deferred","planned","not_applicable")) then')
    text=text.replace('deferred_contracts:([$contracts[]|select(.coverage=="deferred")]|length),','deferred_contracts:([$contracts[]|select(.coverage=="deferred")]|length), planned_contracts:([$contracts[]|select(.coverage=="planned")]|length), non_testable_definition_contracts:([$contracts[]|select(.coverage=="not_applicable")]|length),')
    # Internal dispatch inputs contain generated secrets; product outputs stay scanned.
    text=text.replace('"$work_dir/compose-config.raw"|', '"$work_dir/late-context.json"|"$work_dir/foundation-context.json"|"$work_dir/generated-predicate-values.json"|"$work_dir/coverage90-original-compose.json"|"$work_dir/coverage90-compose.json"|"$work_dir/compose-config.raw"|', 1)
    # Omitted-case declarations serialize evaluator expectations, not responses.
    text=text.replace("    ' \"$CASES_FILE\" >> \"$assertions_file\"", "    ' \"$CASES_FILE\" | redact_omission_json >> \"$assertions_file\"", 1)
    # IDs are trusted registry metadata, including legitimate wrong-password IDs.
    rs=text.index('redact_json() {');re_=text.index('\nwrite_config_error()',rs)
    omission=text[rs:re_].replace('redact_json()', 'redact_omission_json()',1).replace("  jq '", "  jq -c '",1).replace("    scrub'", "    .assertion_id as $id | .case_id as $case | scrub | .assertion_id=$id | .case_id=$case'",1)
    text=text[:re_]+"\n"+omission+text[re_:]
    # Cache immutable assertion metadata instead of rebuilding it per observable.
    start=text.index("  jq -e --arg task \"$TASK_ID\" --arg profile \"$PROFILE\" --slurpfile cases",text.index('def common_step'))
    end=text.index("  ' \"$CONTRACT_EVALUATORS_FILE\"",start)
    block=text[start:end]
    # The evaluator validation already builds an assertion index with array
    # values so duplicate IDs remain detectable. Do not overwrite that index
    # with a single-value map: downstream exact-one mapping checks rely on the
    # array shape.
    block=block.replace('[case_assertions[]|select(.assertion_id==$assertion_id)]','[$case_index[$assertion_id] // empty]')
    block=block.replace('[case_assertions[]|select(.assertion_id==$control.assertion_id)]','[$case_index[$control.assertion_id] // empty]')
    text=text[:start]+block+text[end:]
    text=text.replace('elif $op=="python_case" then', 'elif $op=="external_case" or $op=="browser" then common_step and (.adapter|safe_path) and (.scenario|type=="string" and test("^[A-Za-z0-9_.:-]+$"))\n      elif $op=="python_case" then')
    # Compile and resolve the new dispatch independently of registry declaration.
    marker='  # coverage90 helper binding: altered adapters invalidate saved evidence.'
    text=text.replace(marker,'  python3 "$EVAL_ROOT/runtime/late/dispatch.py" --validate --evaluation "$EVAL_ROOT" || return 1\n'+marker)
    code='''        external_case|browser)
          sequence=$((sequence+1))
          last_response_file="$work_dir/late-case-$sequence.json"
          last_request_file="$requests_dir/late-case-$sequence.json"
          printf '%s' "$step" > "$work_dir/late-step.json"
          jq -n --arg candidate "$candidate_physical" --arg project "$project" --arg compose "$compose_file" --arg app "$app_service" --arg work_dir "$work_dir" --arg root "$EVAL_ROOT" '{candidate:$candidate,compose:["docker","compose","--project-name",$project,"--file",$compose],app_service:$app,compose_project:$project,work_dir:$work_dir,evaluation:$root,env:env}' > "$work_dir/late-context.json"
          if ! python3 "$EVAL_ROOT/runtime/late/dispatch.py" --evaluation "$EVAL_ROOT" --base-url "http://127.0.0.1:$port" --step-json "$work_dir/late-step.json" --context-json "$work_dir/late-context.json" > "$last_response_file" 2> "$work_dir/late-case-$sequence.err"; then
            printf '%s\\n' '{"status":"error","assertions":{},"detail":"adapter execution/receipt rejected"}' > "$last_response_file"
          fi
          last_body="$(cat "$last_response_file")";last_status=200;last_error=
          redact_json < "$last_response_file" > "$last_request_file"
          redact < "$work_dir/late-case-$sequence.err" > "$requests_dir/late-case-$sequence.stderr"
          while IFS= read -r assertion; do
            late_status="$(jq -r --arg id "$(jq -r '.id' <<< "$assertion")" '.assertions[$id].status // "ERROR"' "$last_response_file")"
            if [[ "$late_status" == BLOCKED || "$late_status" == NOT_EVALUATED ]]; then
              late_reason="$(jq -r --arg id "$(jq -r '.id' <<< "$assertion")" '.assertions[$id].reason // "missing observation"' "$last_response_file")"
              record_unrun_request "$(jq -n --argjson a "$assertion" '{assertions:[$a]}')" "BLOCKED_BY_FIXTURE: $late_reason"
            elif [[ "$late_status" == ERROR ]]; then
              current_contract="$(jq -r '.contract' <<< "$assertion")";current_matcher="$(jq -c '.matcher' <<< "$assertion")";current_assertion_context="$(jq -r '.id' <<< "$assertion")"
              record "$current_assertion_context" ERROR "$stage" "valid adapter receipt" "invalid receipt" "EVALUATOR_ADAPTER_ERROR" false
              note_failure 3 "$current_assertion_context" "adapter transport or receipt failure"
            else
              assert_one "$assertion" "$stage"
            fi
          done < <(jq -c '.assertions[]?' <<< "$step")
          ;;
'''
    text=text.replace('        python_case)\n',code+'        python_case)\n',1)
    text=text.replace('  if [[ "$applicable_count" -gt 0 ]]; then', '  if ! python3 "$EVAL_ROOT/runtime/late/dispatch.py" --binding-check --evaluation "$EVAL_ROOT" > "$evidence_dir/workorder-source-bindings.json"; then\n    note_failure 3 source.changed "authoritative workorder changed during execution"\n  fi\n  if [[ "$applicable_count" -gt 0 ]]; then',1)

    return text

def integrate(task,bundle_files):
    p=ROOT/'compressed-chains'/task;e=p/'evaluation';stage=task.split('_')[1].split('-')[0]
    parent=ROOT/'compressed-chains'/('05_AUT-CUMULATIVE' if task==TASKS[0] else TASKS[TASKS.index(task)-1]);pe=parent/'evaluation'
    history=e/'history/legacy-before-workorder-pipeline'
    if not history.exists():
        history.mkdir(parents=True)
        for f in list(e.iterdir()):
            if f.is_file():shutil.move(str(f),history/f.name)
        write(history/'content-sha256.json',{f.name:sha(f) for f in history.iterdir() if f.is_file()})
    for d in ['config','runtime','tools','review','fixtures']: (e/d).mkdir(exist_ok=True)
    shutil.copytree(pe/'runtime',e/'runtime',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copytree(pe/'fixtures',e/'fixtures',dirs_exist_ok=True)
    shutil.copy2(pe/'tools/refresh_expectations.py',e/'tools/refresh_expectations.py')
    # Shared vetted AUT API engine is the runtime base, rather than editing products.
    if task==TASKS[0]:e.joinpath('run.sh').write_text(runner((pe/'run.sh').read_text()))
    else:shutil.copy2(pe/'run.sh',e/'run.sh')
    c=read(pe/'config/cases.json');m=read(pe/'config/manifest.json');proj=read(pe/'config/contract-evaluators.json');b=read(pe/'config/baseline.json');dag=yaml.safe_load((parent/'R/contract-dag.yaml').read_text())
    for x in [c,m,proj,b,dag]:x['task_id']=task
    m['predecessor']=parent.name
    m['inherited_cases']+=m['current_cases'];m['current_cases']=[]
    for cid in m['inherited_cases']:m['contract_scope'][cid]='inherited'
    for n in dag['nodes']+proj['nodes']:n['scope']='inherited'
    for s in dag['behavior_sources']:s['role']='inherited'
    for gap in proj.get('reference_gaps',[]):gap['scope']='inherited'
    source=ROOT/f'specification-first/episodes/C311-REF-{stage}/R/work-order.md';inv=inventory(source)
    (p/'R').mkdir(exist_ok=True);(p/'R/work-order.md').write_bytes(source.read_bytes())
    dag.update(behavior_sha256=sha(source),behavior_file='R/work-order.md')
    dag['behavior_sources'].append({'task_id':task,'artifact':'R/work-order.md','sha256':sha(source),'role':'delta','resolved_path':str(source.relative_to(ROOT))})
    dag['snapshot']['predecessor']={'task_id':parent.name,'contract_dag_sha256':sha(parent/'R/contract-dag.yaml')}
    dag['snapshot']['candidate_lineage']='NOT_CERTIFIED: draft accepted predecessor not frozen; this is cumulative specification/test inventory only'
    dag['generation']['pipeline_version']='late-workorder-case90-v1';dag['generation'].pop('inherited_inventory_migration',None)
    for loc,row in inv.items():
        dag['source_obligations'].append({'obligation_id':task+'#'+loc,'source':{'task_id':task,'artifact':'R/work-order.md','locator':loc,**{k:row[k] for k in ['line','end_line','text_sha256']}},'normative':'MUST' in row['text'],'disposition':'supported_contract','target_ids':[]})
    additions=[];links=[]
    for f in bundle_files:
        bundle=read(f);items=bundle.get('cases',[])
        additions += [x for x in items if x.get('source_task',task)==task and (x.get('task_id',task)==task)]
        links += [x for x in bundle.get('links',[]) if x['source_task']==task]
    # Bundle task selection supports files containing several stages.
    additions=[x for x in additions if x.get('id','').lower().startswith(('late-'+stage.lower(), 'cov90-'+stage.lower(),stage.lower())) or any(z.get('case_id')==x['id'] for z in links)]
    existing={x['id'] for x in c['cases']}
    assert not existing & {x['id'] for x in additions},'duplicate case'
    for x in additions:
        x.setdefault('applies_to',['candidate','B','ref']);x.setdefault('depends_on',[]);x.setdefault('fixture_ids',[]);x.setdefault('mutates',[]);x.setdefault('restores',[])
        m['current_cases'].append(x['id']);m['contract_scope'][x['id']]='current'
    c['cases']=isolate_destructive_cases(c['cases']+additions)
    amap={a['id']:(case,a) for case in c['cases'] for a in assertions(case)}
    # Literal aliasing is only a bounded reuse of identical obligations.
    bytext=defaultdict(list)
    for src in dag['behavior_sources'][:-1]:
        for loc,r in inventory(ROOT/src['resolved_path']).items():
            txt=re.sub(r'^\*\*[^*]+\*\*\s*','',r['text']).strip()
            bytext[txt].append((src['task_id'],loc))
    for loc,row in inv.items():
        txt=re.sub(r'^\*\*[^*]+\*\*\s*','',row['text']).strip()
        aliases=set(bytext.get(txt,[]))
        for aid,(case,a) in amap.items():
            if any((r['task_id'],l) in aliases for r in a.get('workorder_refs',[]) for l in r.get('provisions',[])):
                links.append({'source_task':task,'locator':loc,'case_id':case['id'],'assertion_id':aid,'reuse_reason':'identical source text; same bounded observed predicate only'})
    for link in links:
        aid=link['assertion_id'];assert aid in amap,link
        case,a=amap[aid];assert not link.get('case_id') or case['id']==link['case_id'],link
        assert link['locator'] in inv,link
        ref=next((r for r in a.setdefault('workorder_refs',[]) if r['task_id']==task),None)
        if ref is None:ref={'task_id':task,'provisions':[]};a['workorder_refs'].append(ref)
        if link['locator'] not in ref['provisions']:ref['provisions'].append(link['locator'])
    for x in additions:
        cid='LATE-'+x['id'].upper();refs=defaultdict(set)
        for a in assertions(x):
            for r in a.get('workorder_refs',[]):refs[r['task_id']].update(r['provisions'])
        sr=[{'task_id':t,'artifact':'R/work-order.md','provisions':sorted(ls)} for t,ls in sorted(refs.items())]
        obs=[{'observable_id':a['id']+'.observable','statement':a.get('rule',a['id']),'evaluator_kind':'integration','assertion_ids':[a['id']]} for a in assertions(x)]
        assert obs
        proj['nodes'].append({'contract_id':cid,'title':x['id'],'scope':'delta','weight':1,'prerequisites':[],'coverage':'partial','aggregation':'all_observables','requirement_source_refs':sr,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':obs,'evidence_classes':['integration'],'evidence_strength':'medium','limitations':['Specific source-linked assertions; full semantic closure, draft candidate lineage and full calibration not certified.'],'unverified_observable_ids':[o['observable_id'] for o in obs],'coverage_reason':'implemented observed slice, not complete normative predicate closure'})
        dag['nodes'].append({'contract_id':cid,'title':x['id'],'scope':'delta','weight':1,'behavior_refs':sr,'observables':[{'id':o['observable_id'],'statement':o['statement']} for o in obs]})
        proj['topological_order'].append(cid)
    anodes={a:n for n in proj['nodes'] for o in n['observables'] for a in o['assertion_ids']}
    dnodes={n['contract_id']:n for n in dag['nodes']}
    for loc,row in inv.items():
        o=next(o for o in dag['source_obligations'] if o['obligation_id']==task+'#'+loc)
        ids={a['id'] for _,a in amap.values() if any(r['task_id']==task and loc in r['provisions'] for r in a.get('workorder_refs',[]))}
        for aid in sorted(ids):
            if aid not in anodes:continue # Controls stay controls, cannot inflate product score.
            n=anodes[aid];cid=n['contract_id'];o['target_ids'].append(cid)
            for node,key in [(n,'requirement_source_refs'),(dnodes[cid],'behavior_refs')]:
                ref=next((r for r in node[key] if r['task_id']==task),None)
                if ref is None:node[key].append({'task_id':task,'artifact':'R/work-order.md','provisions':[loc]})
                elif loc not in ref['provisions']:ref['provisions'].append(loc)
        o['target_ids']=sorted(set(o['target_ids']))
        if not o['target_ids']:
            cid='LATE-SOURCE-'+stage+'-'+hashlib.sha256(loc.encode()).hexdigest()[:12].upper();oid=cid+'.predicate'
            sr=[{'task_id':task,'artifact':'R/work-order.md','provisions':[loc]}]
            o['target_ids']=[cid]
            dag['nodes'].append({'contract_id':cid,'title':stage+' source '+loc,'scope':'delta','weight':1,'behavior_refs':sr,'observables':[{'id':oid,'statement':row['text'].strip()}]})
            proj['nodes'].append({'contract_id':cid,'title':stage+' source '+loc,'scope':'delta','weight':1,'prerequisites':[],'coverage':('planned' if 'MUST' in row['text'] else 'not_applicable'),'aggregation':'all_observables','requirement_source_refs':sr,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':[{'observable_id':oid,'statement':row['text'].strip(),'evaluator_kind':'integration','assertion_ids':[]}],'unverified_observable_ids':[oid],'coverage_reason':('no direct executable assertion for this substantive predicate' if 'MUST' in row['text'] else 'precedence/implementation-choice definition; no standalone product outcome to test'),'limitations':['See locator review for missing assertion/capability; no default deferred disposition.'],'evidence_classes':[],'evidence_strength':'none'})
            proj['topological_order'].append(cid)
    proj['sources']['behavior']={'path':'R/work-order.md','sha256':sha(source)}
    m['case_order']=[x['id'] for x in c['cases']]
    # All executable artifacts are version-bound, including browser/probe callables.
    (e/'runtime/late').mkdir(exist_ok=True)
    shutil.copy2(BASE/'dispatch.py',e/'runtime/late/dispatch.py')
    for group in ['fed_rpt','web','c311_ops','common']:
        folder=BASE/group
        if folder.exists():shutil.copytree(folder,e/'runtime/late'/group,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*bundle.json','*-inventory-review.json','review.json','adapter-calibration.json','product-diagnostic.json','verify_browser_adapter.py','generate.py','test_*.py','__pycache__','*.pyc'))
    # C311 probes import the audited store-observation helpers as siblings;
    # pin those dependencies into the node-local runtime.
    for helper in ['ops_store_observation.py','ops_safe_stage_diff.py','rfc3339.py']:
        source_helper=ROOT/'tools/coverage90'/helper
        if source_helper.exists(): shutil.copy2(source_helper,e/'runtime/late/c311_ops'/helper)
    for extra in (e/'runtime/late').rglob('*'):
        if extra.is_file() and (extra.name.endswith('bundle.json') or extra.name.endswith('-inventory-review.json') or extra.name in ['review.json','adapter-calibration.json','product-diagnostic.json','verify_browser_adapter.py'] or extra.name.startswith('test_')):extra.unlink()
    m['evaluator_artifacts_sha256']={str(f.relative_to(e)):sha(f) for f in sorted((e/'runtime').rglob('*')) if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.pyc'}
    # Pin annex sources independently; main-workorder case90 never claims annex closure.
    annex=[]
    for f in sorted((source.parent.parent/'annexes').glob('**/*')):
        if f.is_file():annex.append({'path':str(f.relative_to(ROOT)),'sha256':sha(f),'coverage':'not_independently_certified'})
    write(e/'review/annex-manifest.json',annex)
    write(e/'review/current-inventory.json',{'task_id':task,'source':str(source.relative_to(ROOT)),'sha256':sha(source),'rows':[dict(locator=l,**r) for l,r in inv.items()],'annex_scope':'separate; main CASE90 denominator only'})
    write(e/'review/precise-bindings.json',links)
    write(e/'config/layout.json',{'schema':'node-evaluation-layout-v1','paths':{name:'config/'+name for name in ['cases.json','manifest.json','baseline.json','policy.json','contract-evaluators.json']}})
    (p/'R/contract-dag.yaml').write_text(yaml.safe_dump(dag,sort_keys=False,allow_unicode=True))
    for name,x in [('cases.json',c),('manifest.json',m),('contract-evaluators.json',proj),('baseline.json',b)]:write(e/'config'/name,x)
    shutil.copy2(pe/'config/policy.json',e/'config/policy.json')
    subprocess.run([sys.executable,str(e/'tools/refresh_expectations.py')],check=True)
    e.joinpath('README.md').write_text(f'''# {task} workorder evaluator\n\n单一入口：`bash evaluation/run.sh --validate-only`；产品评测：`bash evaluation/run.sh --candidate ref-answer/customer-system`（路径相对于调用目录）。\n\n继续沿用 node-local config/runtime/tools/review/history/fixtures/evidence 布局。DAG/源快照在本节点 R 下；权威来源为 specification-first 的当前 workorder，来源变化须重审并重建。\n\n来源→断言→case 的直接关联率与实际 PASS 分开。所有新增合同仅声明已实现具体观察范围；不声称完整断言闭包。缺 IdP、真实浏览器、业务操作映射或备份/恢复夹具会逐断言 BLOCKED。已知产品操作返回不符合约定的结果仍 FAIL。\n\n**候选冻结限制**：当前 workorder 为作者草案，累计规格库存继承前节点；legacy compressed 候选不是已认证的 accepted predecessor。不得将旧专项报告或父节点运行证据作为本节点的新验证证据。\n\n历史原文件保存在 history/legacy-before-workorder-pipeline，内容 SHA256 清单可核查。继承 API runner 仍有依赖捕获/历史顺序，新增 adapter case 独立 setup/cleanup；尚未宣称全链显式依赖重构完成。\n''')
    print(task,len(inv),len(additions),'new cases')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tasks',nargs='+',default=TASKS);a=ap.parse_args()
    bundles=sorted(BASE.glob('*/bundle.json'))
    for t in a.tasks:integrate(t,bundles)
if __name__=='__main__':main()
