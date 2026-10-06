"""Read-only definition/receipt audit. Writes reports only beside this script."""
from pathlib import Path
import collections, hashlib, json, re, subprocess, tarfile
import yaml

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent
def load(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def locators(p):
    result = {}; parent = None; table = False; header = False
    for number, line in enumerate(p.read_text().splitlines(), 1):
        match = re.match(r'^\*\*(\d+\.\d+)\*\*', line)
        if match:
            parent = match[1]; result[parent] = number
            table = 'Each row is independently addressable' in line; header = False
            continue
        child = re.match(r'^\*\*\(([a-z])\)\*\*', line)
        if child and parent: result[parent + '(' + child[1] + ')'] = number
        if table and line.startswith('|'):
            cells = [x.strip() for x in line.strip('|').split('|')]
            if not header: header = True; continue
            if len(cells) > 1 and not re.fullmatch(r'[-: ]+', cells[0]):
                result[parent + '[' + cells[0].replace('`', '') + ']'] = number
    return result
def assertions(cases):
    def visit(v):
        if isinstance(v, dict):
            if isinstance(v.get('assertions'), list):
                for a in v['assertions']: yield a
            for key, child in v.items():
                if key != 'assertions': yield from visit(child)
        elif isinstance(v, list):
            for child in v: yield from visit(child)
    for c in cases:
        for a in visit(c): yield c, a
def measure(hit, all_rows):
    covered = set(hit) & set(all_rows)
    return {'direct':len(covered),'total':len(all_rows),'percent':round(100*len(covered)/len(all_rows),2),
            'missing':sorted(set(all_rows)-covered), 'threshold_95_met':100*len(covered)>=95*len(all_rows)}
def tree(root):
    result = {}
    for p in root.rglob('*'):
        if p.name == '.DS_Store' or not (p.is_file() or p.is_symlink()): continue
        result[p.relative_to(root).as_posix()] = ['link', hashlib.sha256(str(p.readlink()).encode()).hexdigest()] if p.is_symlink() else ['file',sha(p)]
    return result
def tree_sha(t):
    return hashlib.sha256(json.dumps([[k,*t[k]] for k in sorted(t)],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

reports=[]
for task, run, freeze_file in [
    ('10_OPS-CUMULATIVE','20261005114830-55946-2159519555-candidate','OPS-current-ninth-run-source-freeze-20261005.json'),
    ('11_FIN-CUMULATIVE','20261005145243-49628-406827543-candidate','FIN-second-formal-ref-B-source-freeze-20261005.json')]:
    node=ROOT/'compressed-chains'/task; e=node/'evaluation'; m=load(e/'config/manifest.json')
    cases=load(e/'config/cases.json')['cases']; proj=load(e/'config/contract-evaluators.json')
    dag=yaml.safe_load((node/'R/contract-dag.yaml').read_text()); refs=collections.defaultdict(set)
    declared={'lifecycle.build','lifecycle.startup','lifecycle.readiness'}; current=set()
    for c,a in assertions(cases):
        assert a['id'] not in declared; declared.add(a['id'])
        if m['contract_scope'].get(c['id'])=='current': current.add(a['id'])
        for r in a.get('workorder_refs',[]): refs[r['task_id']].update(r['provisions'])
        for r in a.get('source',{}).get('provisions',[]):
            if isinstance(r,dict): refs[r['task_id']].add(r['locator'])
    per_source=[]; expected=set(); linked=set(); source_errors=[]
    obligations={(o['source']['task_id'],o['source']['locator']) for o in dag['source_obligations']}
    for s in dag['behavior_sources']:
        p=ROOT/s['resolved_path']; inv=locators(p)
        if sha(p)!=s['sha256']:source_errors.append(s['resolved_path'])
        row={'source_task':s['task_id'],**measure(refs[s['task_id']],inv),'source_sha256':sha(p),
             'dag_inclusion':len(set(inv)&{l for t,l in obligations if t==s['task_id']})}
        per_source.append(row)
        if s.get('role')!='annex':
            expected.update((s['task_id'],l) for l in inv);linked.update((s['task_id'],l) for l in refs[s['task_id']] if l in inv)
    evidence=e/'evidence'/run; summary=load(evidence/'summary.json')
    rows=[json.loads(x) for x in (evidence/'assertions.jsonl').read_text().splitlines()]
    ids=[r['assertion_id'] for r in rows]; assert len(set(ids))==len(ids) and set(ids)==declared
    counts=collections.Counter(r['status'] for r in rows); cc=collections.Counter(r['status'] for r in rows if r['assertion_id'] in current)
    pins=m['evaluator_artifacts_sha256']; pin_errors=[f for f,h in pins.items() if sha(e/f)!=h]
    config_errors=[]
    for key,path in [('runner_sha256','run.sh'),('policy_sha256','config/policy.json'),('contract_evaluators_sha256','config/contract-evaluators.json')]:
        if sha(e/path)!=m[key]:config_errors.append(path)
    snap=load(evidence/'manifest-and-policy.json')['manifest']; version=load(evidence/'evaluator-version.json')
    freeze=load(e/'review'/freeze_file); ap=Path(freeze['archive']);archive=(ROOT/ap) if str(ap).startswith('compressed-chains/') else e/ap
    assert sha(archive)==freeze['archive_sha256']
    archived={}
    with tarfile.open(archive) as t:
        for item in t.getmembers():
            prefix='ref-answer/customer-system/'
            if not item.name.startswith(prefix):continue
            name=item.name[len(prefix):]
            if item.isfile(): archived[name]=['file',hashlib.sha256(t.extractfile(item).read()).hexdigest()]
            elif item.issym(): archived[name]=['link',hashlib.sha256(item.linkname.encode()).hexdigest()]
    actual=tree(node/'ref-answer/customer-system'); assert actual==archived
    frozen_bundle=freeze.get('case_fingerprint',freeze.get('case_bundle_sha256'))
    annexes=[]
    for p in sorted((ROOT/'specification-first/episodes'/('C311-REF-OPS' if task.startswith('10') else 'C311-REF-FIN')/'annexes').glob('*.md')):
        inv=locators(p); linked_annex=set()
        for c,a in assertions(cases):
            linked_annex.update(r['locator'] for r in a.get('annex_refs',[]) if r['artifact']==str(p.relative_to(ROOT)))
        annexes.append({'source':str(p.relative_to(ROOT)),**measure(linked_annex,inv),
                        'limit':'Only explicit per-assertion annex refs counted; missing refs do not prove behavior absent.'})
    binding={'source_hash_errors':source_errors,'runtime_pin_errors':pin_errors,'config_pin_errors':config_errors,
       'runtime_artifact_count':len(pins),'case_fingerprint_matches':summary['case_fingerprint']==version['case_fingerprint']==m['case_fingerprint']==frozen_bundle,
       'runner_snapshot_matches':snap['runner_sha256']==m['runner_sha256'],
       'candidate_path_matches':Path(summary['candidate']).resolve()==(node/'ref-answer/customer-system').resolve(),
       'current_product_matches_frozen_archive':actual==archived,'product_file_count':len(actual),'product_tree_sha256':tree_sha(actual),
       'product_binding_limit':'Pre-launch author source freeze + actual candidate path and build run; no independent compiled-image attestation.'}
    mock=load(evidence/'c311-external-provenance.json')['source_sha256']
    binding['external_mock_source_count']=len(mock)
    binding['external_mock_source_hash_errors']=[f for f,h in mock.items() if sha(ROOT/'external-customer-mock'/f)!=h]
    canonical=sorted(({k:r[k] for k in ['assertion_id','scope','status','applicable']} for r in rows),key=lambda r:r['assertion_id'])
    receipt_sha=hashlib.sha256((json.dumps(canonical,separators=(',',':'),ensure_ascii=False)+'\n').encode()).hexdigest()
    binding['receipt_digest_matches']=receipt_sha==summary['assertions_sha256']
    validation_log=Path('/tmp')/('audit-'+task[:2]+'-validation-20261006.log')
    binding['validate_only_pass']=validation_log.is_file() and ('validation PASS: '+task) in validation_log.read_text()
    reports.append({'task_id':task,'current_main':next(x for x in per_source if x['source_task']==task),
      'cumulative_main':measure(linked,expected),'per_source':per_source,'annexes':annexes,
      'dag_source_inclusion':{'included':len(obligations&expected),'total':len(expected)},
      'case_count':len(cases),'assertion_count':len(declared),'contract_statuses':dict(collections.Counter(n['coverage'] for n in proj['nodes'])),
      'runtime':{'evidence':str(evidence.relative_to(ROOT)),'status':summary['status'],'full_evidence':summary.get('full_evidence',True),
        'counts':dict(counts),'all_declared_percent':round(100*counts['PASS']/len(declared),2),'all_declared_over_95':100*counts['PASS']>95*len(declared),
        'current_counts':dict(cc),'current_total':len(current),'current_percent':round(100*cc['PASS']/len(current),2),'current_over_95':100*cc['PASS']>95*len(current),
        'cleanup_status':summary['cleanup_status'],'failure_ids':[r['assertion_id'] for r in rows if r['status']=='FAIL']},
      'binding':binding,'full_workorder_semantic_compliance':'not_certified',
      'limit':'Direct case linkage is a bounded traceability upper measure, not reviewed complete MUST assertion closure. No product rerun performed.'})
(OUT/'group-10-11.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
for r in reports: print(r['task_id'],r['current_main']['percent'],r['cumulative_main']['percent'],r['runtime']['all_declared_percent'],r['runtime']['current_percent'])
