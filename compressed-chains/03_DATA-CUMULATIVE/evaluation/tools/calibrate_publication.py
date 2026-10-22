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
from publication_matrix import Matrix, calibration_selection, validate_calibration_selection
from semantic_matrix import Client
import evaluator_source

sys.path.insert(0,str(E/'runtime/foundation/sys-body'))
from runtime_fixture import start_services


def free_port():
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));return sock.getsockname()[1]

VARIANTS = {
 'positive': ('', ''),
 'positive-write-204': ('s.saveLocked()\n\tjsonResponse(w, 200, record)', 's.saveLocked()\n\tw.WriteHeader(http.StatusNoContent)'),
 'positive-history-aliases': ('jsonResponse(w, 200, map[string]any{"items": history})', 'rows := []map[string]any{}; for _, row := range history { rows = append(rows, map[string]any{"version": row.Version, "published_time": row.PublishedAt, "account": map[string]any{"id": row.PublishedBy}, "published_state": row.State}) }; jsonResponse(w, 200, map[string]any{"items": rows})'),
 'publish-keeps-updated-time': ('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', 'if operation != "publish" { record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano) }'),
 'rollback-keeps-updated-time': ('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', 'if operation != "rollback" { record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano) }'),
 'history-discards-older-payload': ('history = append(history, record.History[i])', 'entry := record.History[i]; if i == 0 && len(record.History) >= 3 { entry.State = nil }; history = append(history, entry)'),
 'history-drops-older-only': ('history = append(history, record.History[i])', 'if i > 0 || len(record.History) < 3 { history = append(history, record.History[i]) }'),
 'history-rewrites-older-actor': ('history = append(history, record.History[i])', 'entry := record.History[i]; if i == 0 && len(record.History) >= 3 { entry.PublishedBy = "unrelated-old-account" }; history = append(history, entry)'),
 'history-rewrites-older-time': ('history = append(history, record.History[i])', 'entry := record.History[i]; if i == 0 && len(record.History) >= 3 { entry.PublishedAt = "2001-01-01T00:00:00Z" }; history = append(history, entry)'),
 'positive-second-precision': ('time.RFC3339Nano', 'time.RFC3339'),
 'positive-other-forbidden-values': ('\tout.header.Set("Content-Type", "application/json; charset=utf-8")\n\tout.body.Reset()\n\t_ = json.NewEncoder(&out.body).Encode(body)', '\tif out.code == 403 { body["message"] = ""; body["retryable"] = true }\n\tout.header.Set("Content-Type", "application/json; charset=utf-8")\n\tout.body.Reset()\n\t_ = json.NewEncoder(&out.body).Encode(body)'),
 'missing-help-record': ('record, exists := s.content(kind, key)\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true', 'record, exists := s.content(kind, key)\n\tif !exists || (kind == "HELP" && key == "staff_triage") {\n\t\tcontentNotFound(w)\n\t\treturn true'),
 'missing-brand-field': ('record, exists := s.content(kind, key)\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true', 'record, exists := s.content(kind, key)\n\tif kind == "BRANDING" { delete(record.Draft, "logo") }\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true'),
 'duplicate-content-key': ('items = append(items, record)', 'if len(items) == 4 { items = append(items, items[0]) } else { items = append(items, record) }'),
 'invalid-record-version': ('record, exists := s.content(kind, key)\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true', 'record, exists := s.content(kind, key)\n\trecord.Version = 0\n\tif !exists {\n\t\tcontentNotFound(w)\n\t\treturn true'),
 'stale-updated-time': ('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', 'record.UpdatedAt = "2000-01-01T00:00:00Z"'),
 'unchanged-updated-time': ('record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)', '// Deliberately retain the old update instant.'),
 'stale-publication-time': ('PublishedAt: time.Now().UTC().Format(time.RFC3339Nano), PublishedBy:', 'PublishedAt: "2000-01-01T00:00:00Z", PublishedBy:'),
 'publication-allows-nonadmin': ('actor, ok := requireRoleLocked(w, r, s, "platform_administrator")', 'actor := actorFrom(r, s); ok := actor != ""'),
 'denied-patch-applies-body': ('actor, ok := requireRoleLocked(w, r, s, "platform_administrator")', 'actor, ok := requireRoleLocked(w, r, s, "platform_administrator")\n\tif !ok && r.Method == http.MethodPatch && kind == "CONTENT" && key == "TERMS" { var input struct { Draft map[string]string `json:"draft"` }; if json.NewDecoder(r.Body).Decode(&input) == nil && input.Draft != nil { record, exists := s.content(kind, key); if exists { record.Draft = input.Draft; s.putContent(record); s.saveLocked() } } }'),
 'conflict-patch-applies-body': ('expected := r.Header.Get("If-Match")', 'expected := r.Header.Get("If-Match")\n\tif r.Method == http.MethodPatch && kind == "CONTENT" && key == "TERMS" && expected != strconv.Quote(strconv.Itoa(record.Version)) { var input struct { Draft map[string]string `json:"draft"` }; if json.NewDecoder(r.Body).Decode(&input) == nil && input.Draft != nil { record.Draft = input.Draft; s.putContent(record); s.saveLocked() } }'),
 'forbidden-missing-message': ('\tout.header.Set("Content-Type", "application/json; charset=utf-8")\n\tout.body.Reset()\n\t_ = json.NewEncoder(&out.body).Encode(body)', '\tif out.code == 403 { delete(body, "message") }\n\tout.header.Set("Content-Type", "application/json; charset=utf-8")\n\tout.body.Reset()\n\t_ = json.NewEncoder(&out.body).Encode(body)'),
 'forbidden-missing-retryable': ('\tout.header.Set("Content-Type", "application/json; charset=utf-8")\n\tout.body.Reset()\n\t_ = json.NewEncoder(&out.body).Encode(body)', '\tif out.code == 403 { delete(body, "retryable") }\n\tout.header.Set("Content-Type", "application/json; charset=utf-8")\n\tout.body.Reset()\n\t_ = json.NewEncoder(&out.body).Encode(body)'),
 'patch-publishes-draft': ('\t\trecord.Draft = draft', '\t\trecord.Draft = draft\n\t\trecord.Published = copyContent(draft)'),
 'publish-keeps-version': ('\t\trecord.Version++\n\t\trecord.History = append', '\t\tif operation != "publish" { record.Version++ }\n\t\trecord.History = append'),
 'rollback-keeps-latest': ('record.History[len(record.History)-2].State', 'record.History[len(record.History)-1].State'),
 'accepts-stale-version': ('if expected != strconv.Quote(strconv.Itoa(record.Version)) {', 'if false && expected != strconv.Quote(strconv.Itoa(record.Version)) {'),
 'publish-ignores-draft': ('record.Published = copyContent(record.Draft)', 'record.Published = copyContent(record.Published)'),
 'preview-invalid-representation': ('map[string]any{"kind": record.Kind, "key": record.Key, "preview_version": record.Version + 1, "state": record.Draft, "generated_at": time.Now().UTC().Format(time.RFC3339Nano)}', 'map[string]any{"kind": "INVALID", "key": record.Key, "preview_version": record.Version, "state": nil, "generated_at": "not-a-timestamp"}'),
 'accepts-missing-version': ('if !dataQuotedVersion.MatchString(expected) {', 'if expected == "" { expected = strconv.Quote(strconv.Itoa(record.Version)) }; if !dataQuotedVersion.MatchString(expected) {'),
 'accepts-malformed-version': ('if !dataQuotedVersion.MatchString(expected) {', 'if expected != "" && !dataQuotedVersion.MatchString(expected) { expected = strconv.Quote(strconv.Itoa(record.Version)) }; if !dataQuotedVersion.MatchString(expected) {'),
 'accepts-unsupported-font': ('if field == "font_family" && value != "System Sans" && value != "Inter" && value != "Source Sans 3" {', 'if false && field == "font_family" && value != "System Sans" && value != "Inter" && value != "Source Sans 3" {'),
 'rollback-without-history-succeeds': ('if len(record.History) < 2 {\n\t\t\t\tsysValidationError(w, "version", "INVALID_VALUE")', 'if len(record.History) < 2 {\n\t\t\t\tjsonResponse(w, 200, record)'),
 'publication-discards-history': ('record.History = append(record.History, contentPublication{', 'record.History = append([]contentPublication{}, contentPublication{'),
 'history-wrong-publisher': ('PublishedBy: s.users[actor].ID, State:', 'PublishedBy: "unrelated-account", State:'),
 'rollback-keeps-version': ('\t\trecord.Version++\n\t\trecord.History = append', '\t\tif operation != "rollback" { record.Version++ }\n\t\trecord.History = append'),
 'preview-publishes-draft': ('if operation == "preview" {', 'if operation == "preview" {\n\t\trecord.Published = copyContent(record.Draft)\n\t\ts.putContent(record)\n\t\ts.saveLocked()'),
}


def mutation_plan(name):
 """Named faults specify every affected source byte; callers cannot supply paths."""
 if name not in VARIANTS:raise ValueError('unknown controlled publication mutation')
 if name=='positive':return []
 version_module='cmd/app/data_versions.go'
 version_guard='if !dataExpectedVersion(w, r, dataVersionLocked(s, target.Model, target.Key)) {'
 version_predicates={
  'accepts-stale-version':'dataQuotedVersion.MatchString(r.Header.Get("If-Match"))',
  'accepts-missing-version':'r.Header.Get("If-Match") == ""',
  'accepts-malformed-version':'r.Header.Get("If-Match") != "" && !dataQuotedVersion.MatchString(r.Header.Get("If-Match"))',
 }
 if name in version_predicates:
  patches=[(version_module,version_guard,'if !(target.Model == "publication" && ('+version_predicates[name]+')) && !dataExpectedVersion(w, r, dataVersionLocked(s, target.Model, target.Key)) {')]
 elif name=='invalid-record-version':
  before='body["version"] = record.Version'
  patches=[(version_module,before,before+'; if target.Model == "publication" { body["version"] = 0 }')]
 elif name in ('publish-keeps-updated-time','rollback-keeps-updated-time','stale-updated-time','unchanged-updated-time','publish-keeps-version','rollback-keeps-version'):
  before='target, tracked := dataRequestResourceLocked(s, r, actor)'
  patches=[(version_module,before,before+'\n\t\tcalibrationPrior := s.data.Records[target.Model+"/"+target.Key]')]
  field='Version' if name.endswith('keeps-version') else 'UpdatedAt'
  value='"2000-01-01T00:00:00Z"' if name=='stale-updated-time' else 'calibrationPrior.'+field
  condition='target.Model == "publication" && mutation'
  if name.startswith(('publish-','rollback-')):condition+=' && strings.HasSuffix(r.URL.Path, "/'+name.split('-')[0]+'")'
  before='record := s.data.Records[target.Model+"/"+target.Key]'
  after=before+'\n\t\t\tif '+condition+' { record.'+field+' = '+value+'; s.data.Records[target.Model+"/"+target.Key] = record }'
  # The stale-time fault does not need the old value; keep its captured record
  # used so every controlled source remains valid Go.
  if name=='stale-updated-time':after+='\n\t\t\t_ = calibrationPrior'
  patches.append((version_module,before,after))
  if field=='Version':
   # Publication histories retain a native version floor in the DAL. Omit the
   # same semantic increment in both coupled representations so the fault is
   # not silently repaired by max(DATA version, native publication version).
   before,after=VARIANTS[name]
   patches.append(('cmd/app/sys_content.go',before,after))
 elif name in ('denied-patch-applies-body','conflict-patch-applies-body'):
  # Inject one erroneous commit at the real transaction boundary. An inner
  # handler-only side effect would be restored by the outer denial rollback.
  before='denied := out.code == 401 || out.code == 403'
  condition='out.code == 403' if name=='denied-patch-applies-body' else '(out.code == 409 || out.code == 428)'
  after=before+'\n\t\tif '+condition+' && r.Method == "PATCH" && r.URL.Path == "/api/v1/admin/content/TERMS" { var input struct { Draft map[string]string `json:"draft"` }; if json.NewDecoder(r.Body).Decode(&input) == nil && input.Draft != nil { record, exists := s.content("CONTENT", "TERMS"); if exists { record.Draft = input.Draft; s.putContent(record); denied = false } } }'
  patches=[('cmd/app/sys_storage.go',before,after)]
 else:
  module='cmd/app/data_gateway.go' if name in ('positive-other-forbidden-values','forbidden-missing-message','forbidden-missing-retryable') else 'cmd/app/sys_content.go'
  before,after=VARIANTS[name];patches=[(module,before,after)]
 return [{'path':path,'before':before,'after':after,'expected_count':None if name=='positive-second-precision' else 1} for path,before,after in patches]


def mutated_modules(root,name):
 changed={}
 for patch in mutation_plan(name):
  path=patch['path'];text=changed.get(path,(root/path).read_text());count=text.count(patch['before'])
  if not patch['before'] or count<1 or patch['expected_count'] is not None and count!=patch['expected_count']:
   raise ValueError('controlled mutation anchor is missing or ambiguous: '+name+' '+path)
  changed[path]=text.replace(patch['before'],patch['after'])
 return changed


def tree(root):
 return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}


def tree_hash(files):
 return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def run(name,output):
 frozen_evaluator=json.loads((output/'evaluator-source.json').read_text())
 if evaluator_source.snapshot(E)!=frozen_evaluator:raise ValueError('executable evaluator changed before variant '+name)
 folder=output/name;folder.mkdir()
 project='c311-eval-data-publication-'+str(os.getpid())+'-'+name[:14]
 network=project+'-net'
 env=os.environ.copy()
 for line in (TASK/'runtime/compose.env').read_text().splitlines():
  if line and not line.startswith('#') and '=' in line:
   k,v=line.split('=',1);env[k]=v
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 env.update(APP_PORT=str(port),APP_BASE_URL=f'http://127.0.0.1:{port}',CITY_NETWORK=network)
 started=time.monotonic()
 result={'evaluator_source_sha256':hashlib.sha256((output/'evaluator-source.json').read_bytes()).hexdigest(),'schema':'sys-publication-calibration-v3','variant':name,'status':'INFRA_ERROR','probe_results':{},'cleanup':False,'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'probe_sha256':hashlib.sha256(PROBE.read_bytes()).hexdigest()}
 selection=None if name.startswith('positive') else calibration_selection(name)
 result['calibration_selection']=selection
 with tempfile.TemporaryDirectory(prefix='sys-publication-calibration-') as temp:
  product=Path(temp)/'customer-system';shutil.copytree(TASK/'ref-answer/customer-system',product)
  baseline=tree(product);result['reference_tree_sha256']=tree_hash(baseline)
  (folder/'reference-tree.json').write_text(json.dumps(baseline,sort_keys=True,indent=2)+'\n')
  changed=mutated_modules(product,name)
  result['module_hashes']={path:{'original_sha256':baseline[path],'variant_sha256':hashlib.sha256(text.encode()).hexdigest()} for path,text in changed.items()}
  for path,text in changed.items():(product/path).write_text(text)
  (folder/'mutation.json').write_text(json.dumps({'patches':mutation_plan(name)},indent=2)+'\n')
  result['mutation_sha256']=hashlib.sha256((folder/'mutation.json').read_bytes()).hexdigest()
  variant_tree=tree(product);result['variant_tree_sha256']=tree_hash(variant_tree)
  (folder/'variant-tree.json').write_text(json.dumps(variant_tree,sort_keys=True,indent=2)+'\n')
  compose=['docker','compose','--project-name',project,'--file',str(product/'docker-compose.yml')]
  def command(args,log,timeout=600):
   with (folder/log).open('w') as f:subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=timeout)
  fixture=None;network_id=None;network_created=False;projects_owned=False
  city_root=Path(temp)/'city-owned';city_root.mkdir()
  def project_resources(owner):
   resources={}
   for kind,args in (('containers',['docker','ps','-aq']),('volumes',['docker','volume','ls','-q']),('networks',['docker','network','ls','-q'])):
    checked=subprocess.run(args+['--filter','label=com.docker.compose.project='+owner],env=env,capture_output=True,text=True,check=True,timeout=30)
    resources[kind]=checked.stdout.splitlines()
   return resources
  try:
   result['preexisting_resources']={owner:project_resources(owner) for owner in (project,project+'-city')}
   if any(items for resources in result['preexisting_resources'].values() for items in resources.values()):raise RuntimeError('calibration project already owns resources')
   projects_owned=True
   command(['docker','network','create',network],'network.log',30)
   network_created=True;raw_id=(folder/'network.log').read_text().strip()
   if len(raw_id)!=64 or any(c not in '0123456789abcdef' for c in raw_id):raise RuntimeError('network creation returned no exact resource identity')
   network_id=raw_id
   fixture=start_services(TASK,network,env,project,free_port,owned_root=city_root)
   shutil.copyfile(Path(fixture['fixture_root'])/'startup.log',folder/'city-startup.log')
   command(compose+['up','--build','-d'],'build.log')
   client=Client(env['APP_BASE_URL']);deadline=time.monotonic()+120
   while time.monotonic()<deadline:
    try:
     if client.request('/healthz')[0]==200:break
    except OSError:pass
    time.sleep(1)
   else:raise RuntimeError('readiness timeout')
   for mode in (selection['mode'],) if selection else ('initial','lifecycle'):
    receipt=Matrix(env['APP_BASE_URL'],{'env':env,'compose':compose,'candidate':str(product),'network':network,**fixture},mode,calibration_variant=name if selection else None).run()
    (folder/(mode+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    result['probe_results'][mode]={'sha256':hashlib.sha256((folder/(mode+'.json')).read_bytes()).hexdigest(),'status':receipt['status'],'checks':len(receipt['checks']),'failed':[c['id'] for c in receipt['checks'] if c['status']=='FAIL'],'coverage_gaps':receipt['coverage_gaps']}
    print(name,mode,receipt['status'],'checks',len(receipt['checks']),'failures',len(result['probe_results'][mode]['failed']),flush=True)
   statuses=[v['status'] for v in result['probe_results'].values()]
   if 'INFRA_ERROR' in statuses:result['status']='INFRA_ERROR'
   elif selection:
    try:
     result['detected_target_checks']=sorted(validate_calibration_selection(receipt,'negative'))
     result['status']='DETECTED'
    except ValueError as error:
     result['status']='INVALID';result['selection_error']=str(error)
   else:result['status']='PASS' if all(s=='PASS' for s in statuses) else 'FAIL'
  except (Exception,KeyboardInterrupt) as error:
   if isinstance(error,KeyboardInterrupt):result['status']='INTERRUPTED'
   result['error']=type(error).__name__+': isolated build/launch/probe incomplete'
  finally:
   result['cleanup_steps']={}
   try:
    if projects_owned:command(compose+['logs','--no-color'],'application.log',30)
   except (Exception,KeyboardInterrupt):pass
   for step in ('application','city','network'):
    try:
     if step=='application' and projects_owned:
      command(compose+['down','--volumes','--remove-orphans'],'cleanup.log',60)
      remaining=project_resources(project)
      if any(remaining.values()):raise RuntimeError('application resources remain')
     elif step=='city' and projects_owned:
      configs=list(city_root.glob('data-city-runtime-*/services.json'))
      if len(configs)>1:raise RuntimeError('ambiguous controlled City configuration')
      if configs:
       config=configs[0]
       if config.is_symlink() or config.parent.is_symlink() or config.resolve().parent.parent!=city_root.resolve():raise RuntimeError('City configuration escapes owned directory')
       configuration=json.loads(config.read_text())
       if set(configuration.get('services',{}))!={'mail','identity'} or configuration.get('networks',{}).get('default')!={'name':network,'external':True}:raise RuntimeError('City configuration ownership mismatch')
       startup=config.parent/'startup.log'
       if startup.is_file():shutil.copyfile(startup,folder/'city-startup.log')
       city_compose=['docker','compose','--project-name',project+'-city','--env-file',str(TASK/'runtime/compose.env'),'-f',str(config)]
       command(city_compose+['down','--volumes','--remove-orphans'],'city-cleanup.log',60)
      remaining=project_resources(project+'-city')
      if any(remaining.values()):raise RuntimeError('City resources remain')
     elif step=='network' and network_created:
      if not network_id:raise RuntimeError('created network identity is unknown; deletion is unsafe')
      command(['docker','network','rm',network_id],'network-cleanup.log',30)
     result['cleanup_steps'][step]={'status':'PASS' if (network_id if step=='network' else projects_owned) else 'NOT_CREATED'}
    except (Exception,KeyboardInterrupt) as error:
     result['cleanup_steps'][step]={'status':'FAIL','error':type(error).__name__+': owned resource cleanup incomplete'}
   result['cleanup']=all(row['status'] in ('PASS','NOT_CREATED') for row in result['cleanup_steps'].values())
   try:result['evaluator_source_unchanged']=evaluator_source.snapshot(E)==frozen_evaluator
   except Exception:result['evaluator_source_unchanged']=False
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
 results=[]
 for index,name in enumerate(a.variants):
  try:result=run(name,a.output)
  except (Exception,KeyboardInterrupt) as error:
   result={'variant':name,'status':'INTERRUPTED' if isinstance(error,KeyboardInterrupt) else 'INFRA_ERROR','cleanup':False,'error':type(error).__name__+': calibration did not return a terminal receipt'}
  results.append(result)
  completed=result.get('status') in ('PASS','DETECTED') and result.get('cleanup') is True
  (a.output/'results.json').write_text(json.dumps({'results':results,'not_run':a.variants[index+1:],'certifies_contracts':False},indent=2)+'\n')
  if not completed:break
 return 0 if len(results)==len(a.variants) and all(r['status'] in ('PASS','DETECTED') and r.get('cleanup') is True for r in results) else 1
if __name__=='__main__':raise SystemExit(main())
