#!/usr/bin/env python3
"""Publish version-checked diagnostic receipts separately from definition coverage."""
import hashlib,json
from pathlib import Path
from build import ROOT
OUT=ROOT/'docs/evaluation-results/late-coverage90'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 diagnostic=json.loads((OUT/'diagnostic-summary.json').read_text())
 runs=[]
 for run in diagnostic['runs']:
  e=ROOT/'compressed-chains'/run['task_id']/'evaluation'
  assert all(sha(e/f)==h for f,h in run['definition_sha256'].items()),'stale diagnostic '+run['task_id']
  assert run['candidate_unchanged'],'candidate mutated'
  run={**run};s=ROOT/run['summary'];obj=json.loads(s.read_text());run['summary_sha256']=sha(s)
  rows=[json.loads(x) for x in (s.parent/'assertions.jsonl').read_text().splitlines()]
  run['blocked_reasons']=[{'assertion_id':r['assertion_id'],'status':r['status'],'reason':r.get('reason')} for r in rows if r.get('case_id') in run['selected_cases'] and r['status'] in ['SKIPPED','BLOCKED','ERROR']]
  run['first_failure']=obj.get('first_failure')
  run['diagnostic_original_status']=obj.get('diagnostic_original_status',obj.get('status'))
  scan=s.parent/'sentinel-scan.json';run['sentinel_raw_hit_count']=json.loads(scan.read_text()).get('raw_hit_count') if scan.exists() else None
  run['harness_aggregation_error']=bool(obj.get('error')) or (obj.get('first_failure') or {}).get('assertion_id')=='evaluator.aggregation'
  runs.append(run)
 web=json.loads((ROOT/'tools/coverage90/late/web/product-diagnostic.json').read_text())
 for run in web['runs']:
  e=ROOT/'compressed-chains/08_WEB-CUMULATIVE/evaluation'
  assert all(sha(e/f)==h for f,h in run['definition_sha256'].items()),'stale WEB diagnostic'
  assert sha(ROOT/run['summary'])==run['summary_sha256'],'altered WEB receipt'
  assert run['candidate_unchanged'],'WEB candidate mutated'
 output={'schema':'late-evaluator-diagnostic-summary-v1','scope':'small current native subsets only; not full calibration or product pass rate','definition_coverage_report':'summary.json','runs':runs,'web':web,'limitations':['Draft accepted-predecessor/runtime inputs are not frozen; compressed candidates are not certified cumulative lineage.','Main source direct case association is not full semantic closure or annex coverage.','Missing fixture receipts stay BLOCKED (legacy runner stores them as SKIPPED).','Inherited CMP source direct association is 88.93%; current and cumulative acceptance rates exceed 90%.']}
 (OUT/'runtime-summary.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
 lines=['# 06–10 运行诊断','','当前版本的小子集诊断；不能作为全量通过率。覆盖定义报告见 [summary.md](summary.md)。','','| 节点 | 候选 | 选定断言 | 清理 |','|---|---|---|---|']
 for r in runs:lines.append(f"| {r['task_id']} | {r['candidate_role']} | {json.dumps(r['assertion_counts_selected'])} | {r['cleanup_status']} |")
 for r in web['runs']:lines.append(f"| 08_WEB-CUMULATIVE | {r.get('candidate',r.get('candidate_role'))} | {json.dumps(r.get('selected_assertion_counts',{}))} | {r['cleanup_status']} |")
 lines+=['','UTC公开help接口与交付说明在旧候选中不满足，保留真实FAIL。FED/RPT需要浏览器会话或报表角色/操作映射，C311/OPS需要客户业务、备份/恢复等夹具；缺少能力逐断言BLOCKED，旧runner记录为SKIPPED。WEB保留真实浏览器正负结果。具体原因、版本hash和证据路径见 [runtime-summary.json](runtime-summary.json)。','','评测器内部context秘密扫描误报已修复；响应、日志与receipt扫描回归通过。历史环境错误与临时重建读取错误单独留存，不当作产品失败。全量产品评测、完整语义闭包及附约原子覆盖尚未认证。']
 (OUT/'runtime-summary.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main()
