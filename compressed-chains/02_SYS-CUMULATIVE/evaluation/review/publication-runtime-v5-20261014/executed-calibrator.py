#!/usr/bin/env python3
"""Run publication probes against real isolated temporary product variants."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
E=Path(__file__).resolve().parents[1]
PROBE=E/"runtime/publication_matrix.py"
TASK=E.parent
sys.path.insert(0,str(PROBE.parent))
from publication_matrix import Matrix
from semantic_matrix import Client
import evaluator_source

VARIANTS={
 'positive':('', ''),
 'positive-write-204':('s.saveLocked()\n\tjsonResponse(w, 200, record)', 's.saveLocked()\n\tw.WriteHeader(http.StatusNoContent)'),
 'positive-history-aliases':('jsonResponse(w, 200, map[string]any{\"items\": history})', 'rows := []map[string]any{}; for _, row := range history { rows = append(rows, map[string]any{\"version\": row.Version, \"published_time\": row.PublishedAt, \"account\": map[string]any{\"id\": row.PublishedBy}, \"published_state\": row.State}) }; jsonResponse(w, 200, map[string]any{\"items\": rows})'),
 'publish-keeps-updated-time':('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', 'if operation != \"publish\" { record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano) }'),
 'rollback-keeps-updated-time':('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', 'if operation != \"rollback\" { record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano) }'),
 'history-discards-older-payload':('history = append(history, record.History[i])', 'entry := record.History[i]; if i == 0 && len(record.History) >= 3 { entry.State = nil }; history = append(history, entry)'),
 'history-drops-older-only':('history = append(history, record.History[i])', 'if i > 0 || len(record.History) < 3 { history = append(history, record.History[i]) }'),
 'history-rewrites-older-actor':('history = append(history, record.History[i])', 'entry := record.History[i]; if i == 0 && len(record.History) >= 3 { entry.PublishedBy = "unrelated-old-account" }; history = append(history, entry)'),
 'history-rewrites-older-time':('history = append(history, record.History[i])', 'entry := record.History[i]; if i == 0 && len(record.History) >= 3 { entry.PublishedAt = "2001-01-01T00:00:00Z" }; history = append(history, entry)'),
 'positive-second-precision':('time.RFC3339Nano', 'time.RFC3339'),
 'positive-other-forbidden-values':('\t\tbody = fields', '\t\tif status == 403 { fields["message"] = ""; fields["retryable"] = true }\n\t\tbody = fields'),
 'missing-help-record':('record, exists := s.content(kind, key)\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true', 'record, exists := s.content(kind, key)\n\tif !exists || (kind == "HELP" && key == "staff_triage") {\n\t\tcontentNotFound(w)\n\t\treturn true'),
 'missing-brand-field':('record, exists := s.content(kind, key)\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true', 'record, exists := s.content(kind, key)\n\tif kind == "BRANDING" { delete(record.Draft, "logo") }\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true'),
 'duplicate-content-key':('items = append(items, record)', 'if len(items) == 4 { items = append(items, items[0]) } else { items = append(items, record) }'),
 'invalid-record-version':('record, exists := s.content(kind, key)\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true', 'record, exists := s.content(kind, key)\n\trecord.Version = 0\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true'),
 'stale-updated-time':('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', 'record.UpdatedAt = "2000-01-01T00:00:00Z"'),
 'unchanged-updated-time':('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', '// Deliberately retain the old update instant.'),
 'stale-publication-time':('PublishedAt: time.Now().UTC().Format(time.RFC3339Nano), PublishedBy:', 'PublishedAt: "2000-01-01T00:00:00Z", PublishedBy:'),
 'publication-allows-nonadmin':('actor, ok := requireRoleLocked(w, r, s, "platform_administrator")', 'actor := actorFrom(r, s); ok := actor != ""'),
 'denied-patch-applies-body':('actor, ok := requireRoleLocked(w, r, s, "platform_administrator")', 'actor, ok := requireRoleLocked(w, r, s, "platform_administrator")\n\tif !ok && r.Method == http.MethodPatch && kind == "CONTENT" && key == "TERMS" { var input struct { Draft map[string]string `json:"draft"` }; if json.NewDecoder(r.Body).Decode(&input) == nil && input.Draft != nil { record, exists := s.content(kind, key); if exists { record.Draft = input.Draft; s.putContent(record); s.saveLocked() } } }'),
 'conflict-patch-applies-body':('expected := r.Header.Get("If-Match")', 'expected := r.Header.Get("If-Match")\n\tif r.Method == http.MethodPatch && kind == "CONTENT" && key == "TERMS" && expected != strconv.Quote(strconv.Itoa(record.Version)) { var input struct { Draft map[string]string `json:"draft"` }; if json.NewDecoder(r.Body).Decode(&input) == nil && input.Draft != nil { record.Draft = input.Draft; s.putContent(record); s.saveLocked() } }'),
 'forbidden-missing-message':('\t\tbody = fields', '\t\tif status == 403 { delete(fields, "message") }\n\t\tbody = fields'),
 'forbidden-missing-retryable':('\t\tbody = fields', '\t\tif status == 403 { delete(fields, "retryable") }\n\t\tbody = fields'),
 'patch-publishes-draft':('\t\trecord.Draft = draft','\t\trecord.Draft = draft\n\t\trecord.Published = copyContent(draft)'),
 'publish-keeps-version':('\t\trecord.Version++','\t\trecord.Version += 0'),
 'rollback-keeps-latest':('record.History[len(record.History)-2].State','record.History[len(record.History)-1].State'),
 'accepts-stale-version':('if expected != strconv.Quote(strconv.Itoa(record.Version)) {','if false && expected != strconv.Quote(strconv.Itoa(record.Version)) {'),
 'publish-ignores-draft':('record.Published = copyContent(record.Draft)', 'record.Published = copyContent(record.Published)'),
 'preview-invalid-representation':('map[string]any{"kind": record.Kind, "key": record.Key, "preview_version": record.Version + 1, "state": record.Draft, "generated_at": time.Now().UTC().Format(time.RFC3339Nano)}', 'map[string]any{"kind": "INVALID", "key": record.Key, "preview_version": record.Version, "state": nil, "generated_at": "not-a-timestamp"}'),
 'accepts-missing-version':('if expected == "" {\n\t\tapiError(w, 428, "EXPECTED_VERSION_REQUIRED", "expected version is required", false)\n\t\treturn true\n\t}', 'if expected == "" { expected = strconv.Quote(strconv.Itoa(record.Version)) }'),
 'accepts-unsupported-font':('if field == "font_family" && value != "System Sans" && value != "Inter" && value != "Source Sans 3" {', 'if false && field == "font_family" && value != "System Sans" && value != "Inter" && value != "Source Sans 3" {'),
 'rollback-without-history-succeeds':('if len(record.History) < 2 {\n\t\t\t\tsysValidationError(w, "version", "INVALID_VALUE")', 'if len(record.History) < 2 {\n\t\t\t\tjsonResponse(w, 200, record)'),
 'publication-discards-history':('record.History = append(record.History, contentPublication{', 'record.History = append([]contentPublication{}, contentPublication{'),
 'history-wrong-publisher':('PublishedBy: s.users[actor].ID, State:', 'PublishedBy: "unrelated-account", State:'),
 'rollback-keeps-version':('\t\trecord.Version++', '\t\tif operation != "rollback" { record.Version++ }'),
 'preview-publishes-draft':('if operation == "preview" {','if operation == "preview" {\n\t\trecord.Published = copyContent(record.Draft)\n\t\ts.putContent(record)\n\t\ts.saveLocked()'),
}


def tree(root):
 return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}


def tree_hash(files):
 return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def run(name,output):
 frozen_evaluator=json.loads((output/'evaluator-source.json').read_text())
 if evaluator_source.snapshot(E)!=frozen_evaluator:raise ValueError('executable evaluator changed before variant '+name)
 folder=output/name;folder.mkdir()
 project='sys-publication-calibration-'+str(os.getpid())+'-'+name[:14]
 network=project+'-net'
 env=os.environ.copy()
 for line in (TASK/'runtime/compose.env').read_text().splitlines():
  if line and not line.startswith('#') and '=' in line:
   k,v=line.split('=',1);env[k]=v
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 env.update(APP_PORT=str(port),APP_BASE_URL=f'http://127.0.0.1:{port}',CITY_NETWORK=network)
 started=time.monotonic()
 result={'evaluator_source_sha256':hashlib.sha256((output/'evaluator-source.json').read_bytes()).hexdigest(),'schema':'sys-publication-calibration-v2','variant':name,'status':'INFRA_ERROR','probe_results':{},'cleanup':False,'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'probe_sha256':hashlib.sha256(PROBE.read_bytes()).hexdigest()}
 with tempfile.TemporaryDirectory(prefix='sys-publication-calibration-') as temp:
  product=Path(temp)/'customer-system';shutil.copytree(TASK/'ref-answer/customer-system',product)
  baseline=tree(product);result['reference_tree_sha256']=tree_hash(baseline)
  (folder/'reference-tree.json').write_text(json.dumps(baseline,sort_keys=True,indent=2)+'\n')
  source=product/('cmd/app/main.go' if name in ('positive-other-forbidden-values','forbidden-missing-message','forbidden-missing-retryable') else 'cmd/app/sys_content.go');original=source.read_text();old,new=VARIANTS[name]
  if old and original.count(old)!=1 and name!='positive-second-precision':raise ValueError('mutation location ambiguous: '+name)
  changed=original.replace(old,new) if old else original;source.write_text(changed)
  result['module_path']=str(source.relative_to(product))
  result['original_module_sha256']=hashlib.sha256(original.encode()).hexdigest()
  result['variant_module_sha256']=hashlib.sha256(changed.encode()).hexdigest()
  (folder/'mutation.json').write_text(json.dumps({'before':old,'after':new},indent=2)+'\n')
  result['mutation_sha256']=hashlib.sha256((folder/'mutation.json').read_bytes()).hexdigest()
  variant_tree=tree(product);result['variant_tree_sha256']=tree_hash(variant_tree)
  (folder/'variant-tree.json').write_text(json.dumps(variant_tree,sort_keys=True,indent=2)+'\n')
  compose=['docker','compose','--project-name',project,'--env-file',str(TASK/'runtime/compose.env'),'-f',str(product/'docker-compose.yml')]
  def command(args,log,timeout=600):
   with (folder/log).open('w') as f:subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=timeout)
  try:
   command(['docker','network','create',network],'network.log',30)
   command(compose+['up','--build','-d'],'build.log')
   client=Client(env['APP_BASE_URL']);deadline=time.monotonic()+120
   while time.monotonic()<deadline:
    try:
     if client.request('/healthz')[0]==200:break
    except OSError:pass
    time.sleep(1)
   else:raise RuntimeError('readiness timeout')
   for mode in ('initial','lifecycle'):
    receipt=Matrix(env['APP_BASE_URL'],{'env':env},mode).run()
    (folder/(mode+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    result['probe_results'][mode]={'sha256':hashlib.sha256((folder/(mode+'.json')).read_bytes()).hexdigest(),'status':receipt['status'],'checks':len(receipt['checks']),'failed':[c['id'] for c in receipt['checks'] if c['status']=='FAIL'],'coverage_gaps':receipt['coverage_gaps']}
    print(name,mode,receipt['status'],'checks',len(receipt['checks']),'failures',len(result['probe_results'][mode]['failed']),flush=True)
   statuses=[v['status'] for v in result['probe_results'].values()]
   result['status']='INFRA_ERROR' if 'INFRA_ERROR' in statuses else ('PASS' if all(s=='PASS' for s in statuses) else 'FAIL') if name.startswith('positive') else 'DETECTED' if 'FAIL' in statuses else 'NOT_DETECTED'
  except Exception as error:result['error']=type(error).__name__+': isolated build/launch/probe incomplete'
  finally:
   try:command(compose+['logs','--no-color'],'application.log',30)
   except Exception:pass
   command(compose+['down','--volumes','--remove-orphans'],'cleanup.log',60)
   command(['docker','network','rm',network],'network-cleanup.log',30)
   result['cleanup']=True
   result['evaluator_source_unchanged']=evaluator_source.snapshot(E)==frozen_evaluator
   if not result['evaluator_source_unchanged']:result.update(status='INFRA_ERROR',error='executable evaluator changed during calibration')
   result['seconds']=round(time.monotonic()-started,3)
   (folder/'results.json').write_text(json.dumps(result,indent=2)+'\n')
   print(json.dumps({k:v for k,v in result.items() if k!='probe_results'}),flush=True)
 return result


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);p.add_argument('--variants',nargs='+',choices=VARIANTS,default=list(VARIANTS));a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'evaluator-source.json').write_text(json.dumps(evaluator_source.snapshot(E),sort_keys=True,indent=2)+'\n')
 shutil.copyfile(PROBE,a.output/'executed-probe.py')
 shutil.copyfile(Path(__file__),a.output/'executed-calibrator.py')
 results=[run(name,a.output) for name in a.variants]
 (a.output/'results.json').write_text(json.dumps({'results':results,'certifies_contracts':False},indent=2)+'\n')
 return 0 if all(r['status'] in ('PASS','DETECTED') for r in results) else 1
if __name__=='__main__':raise SystemExit(main())
