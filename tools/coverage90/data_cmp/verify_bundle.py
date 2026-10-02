"""Verify native case fragment syntax/traceability; regenerate maintained exact matcher index."""
import json,pathlib,hashlib,re,subprocess,sys
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[2]
fail=[];summary={}
for name in ['DATA','CMP']:
 cases=json.loads((P/(name+'-cases.json')).read_text());links=json.loads((P/(name+'-locator-map.json')).read_text())['links'];assertions={};caseids=set()
 for c in cases['cases']:
  if c['id'] in caseids:fail.append('duplicate case '+c['id'])
  caseids.add(c['id'])
  for s in c['steps']:
   for q in s.get('requests',[s]):
    if q.get('request') and not q.get('assertions'):fail.append('request without observation '+c['id'])
    if 'poll_until' in q and set(q['poll_until'])!={'predicate','status','max_seconds'}:fail.append('invalid poll '+c['id'])
    for a in q.get('assertions',[]):
     if a['id'] in assertions:fail.append('duplicate assertion '+a['id'])
     assertions[a['id']]=a
     if 'predicate' in a['matcher']:
      t=subprocess.run(['jq','-n',a['matcher']['predicate']],capture_output=True,text=True)
      if 'syntax error' in t.stderr:fail.append('invalid predicate '+a['id']+': '+t.stderr)
 for l in links:
  if l['assertion_id'] not in assertions or l['case_id'] not in caseids:fail.append('dangling link '+str(l))
 for c in cases['cases']:
  for d in c.get('depends_on',[]):
   if d not in caseids:fail.append('unknown prerequisite '+c['id']+' '+d)
 src=ROOT/'specification-first/episodes'/('C311-REF-'+name)/'R/work-order.md';texts={};parent=None
 for line in src.read_text().splitlines():
  m=re.match(r'\*\*(\d+\.\d+)\*\*\s*(.*)',line)
  if m:parent=m[1];texts[parent]=m[2]
  m=re.match(r'\*\*\(([a-z])\)\*\*\s*(.*)',line)
  if m:texts[parent+'('+m[1]+')']=m[2]
 index={'schema':'source-predicate-index-v1','source':str(src.relative_to(ROOT)),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'semantic_completeness':'not_verified','items':[dict(l,source_text=texts.get(l['locator'],'Atomic source table row; see source.'),matcher=assertions[l['assertion_id']]['matcher'],contract=assertions[l['assertion_id']]['contract']) for l in links]}
 (P/(name+'-assertion-index.json')).write_text(json.dumps(index,indent=2,ensure_ascii=False)+'\n')
 lines=['# '+name+' CASE90 新增测试清单','','本清单列出具体判定及来源。登记测试不代表所有断言已执行，也不代表条款全部边界或产品已经通过。执行结论以本次运行报告为准。','','补充观察规则索引见 `evaluation-supplements/DATA-CMP-EVAL-002.md`。','','| Case | workorder 定位点 | 判断方式 | 具体判定 |','| --- | --- | --- | --- |']
 for c in cases['cases']:
  aa=[a for s in c['steps'] for q in s.get('requests',[s]) for a in q.get('assertions',[]) if any(ref.get('provisions') for ref in a.get('workorder_refs',[]))]
  refs=sorted({l['locator'] for l in links if l['case_id']==c['id']});types=sorted({a['contract'] for a in aa});ms=['`'+json.dumps(a['matcher'],ensure_ascii=False).replace('|','\\|')+'`' for a in aa]
  lines.append('| '+c['id']+' | '+', '.join(refs)+' | '+', '.join(types)+' | '+'<br>'.join(ms)+' |')
 (ROOT/'docs'/('DATA-CMP-CASE90-'+name+'.md')).write_text('\n'.join(lines)+'\n')
 summary[name]={'new_cases':len(caseids),'assertions':len(assertions),'direct_source_locators':len({l['locator'] for l in links}),'links':len(links),'source_sha256':index['sha256'],'static_gate':'PASS' if not fail else 'FAIL','runtime_status':'not_run_by_bundle_author'}
(P/'bundle-verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'summary':summary,'failures':fail},indent=2));sys.exit(1 if fail else 0)
