#!/usr/bin/env python3
# coding: utf-8
"""Read private credentials into memory only, scan public evidence through cleanup."""
from pathlib import Path
import json,os,re,stat,sys,time,hashlib
p=Path(sys.argv[1]);output=Path(sys.argv[2]);deadline=time.monotonic()+10800
secret_labels={};tls_material={};captured_files={};modes={};seen_profiles=set();project=None;last_profile_count=-1
collector_start_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();final_inventory=None;runner_pid=int(p.name.split('-')[1])
roots={Path('/tmp'),Path(os.environ.get('TMPDIR','/tmp'))}
def remember(value,label):
 if value:secret_labels.setdefault(value,set()).add(label)
def collect(v,label=''):
 if isinstance(v,dict):
  for k,x in v.items():
   # SQL expected state is business data, not a runtime credential namespace.
   # Same values encountered under real env/header keys remain credential candidates.
   if k in ("postgres_business_expected", "recovery_expected") and label in (".backup_restore", ".operational_controls"):
    continue
   path=label+'.'+k
   sensitive=bool(re.search(r'(?:token|secret|password|session|authorization|cookie)',k,re.I))
   sensitive=sensitive or ('username' in k.lower() and 'smtp' in path.lower())
   if re.search(r'(?:timeout|duration|expires|expiry|ttl|max_age)',k,re.I):sensitive=False
   if isinstance(x,str) and sensitive:
    remember(x,path)
    if x.lower().startswith('bearer '):remember(x[7:],path+'.raw_bearer')
    if re.search('cookie',k,re.I):
     for part in x.split(';'):
      if '=' in part:remember(part.split('=',1)[1].strip(),path+'.cookie_value')
   else:collect(x,path)
 elif isinstance(v,list):
  for i,x in enumerate(v):collect(x,label+'.'+str(i))
def public_scan():
 hits=[];tls_hits=[];files=0
 for f in p.rglob('*'):
  if not f.is_file():continue
  raw=f.read_bytes();files+=1
  for value,labels in secret_labels.items():
   if value.encode() in raw:hits.append({'public_file':str(f.relative_to(p)),'private_field_paths':sorted(labels)})
  for kind,data in tls_material.items():
   if data in raw or json.dumps(data.decode()).encode()[1:-1] in raw:tls_hits.append({'kind':kind,'public_file':str(f.relative_to(p))})
 return files,hits,tls_hits
while time.monotonic()<deadline:
 provenance=p/'c311-external-provenance.json'
 if provenance.exists():
  try:project=json.loads(provenance.read_text())['project']
  except (ValueError,KeyError):pass
 for base in roots:
  for work in base.glob('c311-eval.*'):
   context=work/'late-context.json'
   try:
    if not context.is_file():continue
    obj=json.loads(context.read_text())
    if not str(obj.get('evidence_dir','')).startswith(str(p)):continue
    project=obj.get('compose_project');collect(obj);captured_files[context.name]=hashlib.sha256(context.read_bytes()).hexdigest();modes[context.name]=oct(stat.S_IMODE(context.stat().st_mode))
    for f in [work/'coverage90-compose.json']+list(work.glob('startup-variant-*-compose.raw.json'))+list(work.glob('*context*.json'))+list(work.glob('c311-profile-*.json'))+list(work.glob('ops-profile-*.json')):
     try:collect(json.loads(f.read_text()));captured_files[f.name]=hashlib.sha256(f.read_bytes()).hexdigest();modes[f.name]=oct(stat.S_IMODE(f.stat().st_mode))
     except (OSError,ValueError):pass
     if f.name.startswith(('c311-profile-','ops-profile-')) and f.name in captured_files:seen_profiles.add(f.name)
   except (OSError,ValueError):pass
 if project:
  for root in roots:
   for work in root.glob('c311-eval.*'):
    context=work/'c311-external-context.json'
    try:
     if not context.is_file() or json.loads(context.read_text()).get('project')!=project:continue
     modes['workdir']=oct(stat.S_IMODE(work.stat().st_mode))
     for f in [context]+list(work.glob('*context*.json'))+list(work.glob('c311-profile-*.json'))+list(work.glob('ops-profile-*.json'))+list(work.glob('coverage90-compose*.json')):
      try:
       raw=f.read_bytes();digest=hashlib.sha256(raw).hexdigest();mode=oct(stat.S_IMODE(f.stat().st_mode))
       if captured_files.get(f.name)==digest:continue
       obj=json.loads(raw);collect(obj);captured_files[f.name]=digest;modes[f.name]=mode
       if f.name.startswith(('c311-profile-','ops-profile-')):seen_profiles.add(f.name)
      except (OSError,ValueError):continue
     for name,kind in [('server.pem','ca_certificate'),('server.key','private_key')]:
      f=work/'c311-owned-smtp'/name
      if f.is_file():tls_material[kind]=f.read_bytes();modes['smtp_'+kind]=oct(stat.S_IMODE(f.stat().st_mode))
    except (OSError,ValueError):continue
 if len(seen_profiles)!=last_profile_count:
  last_profile_count=len(seen_profiles)
  print(json.dumps({'captured_profiles':last_profile_count,'distinct_private_credential_strings':len(secret_labels),'no_values_printed':True}),flush=True)
 done=(p/'summary.json').is_file()
 if done:
  try:os.kill(runner_pid,0);runner_alive=True
  except ProcessLookupError:runner_alive=False
  if runner_alive:time.sleep(.25);continue
  inventory=tuple(sorted((str(f.relative_to(p)),hashlib.sha256(f.read_bytes()).hexdigest()) for f in p.rglob('*') if f.is_file()))
  if inventory!=final_inventory:final_inventory=inventory;time.sleep(.25);continue
  # One extra final scan includes post-cleanup summaries with retained in-memory values.
  files,hits,tls_hits=public_scan()
  report={'evidence':str(p),'project':project,'completed':True,'captured_private_profile_count':len(seen_profiles),'captured_private_profile_names':sorted(seen_profiles),'private_context_captured':any(x in captured_files for x in ['c311-external-context.json','late-context.json']),'distinct_private_credential_strings_scanned':len(secret_labels),'private_modes':modes,'public_files_scanned':files,'raw_private_credential_hits':hits,'raw_tls_material_hits':tls_hits,'raw_credential_hit_count':len(hits),'raw_tls_material_hit_count':len(tls_hits),'raw_secret_values_saved_or_printed':False,'credential_value_metadata':[{'value_length':len(value),'value_sha256':hashlib.sha256(value.encode()).hexdigest(),'private_field_paths':sorted(labels),'value_equals_source_field_name':any(value==label.rsplit('.',1)[-1] for label in labels)} for value,labels in secret_labels.items()],'coverage_limit':'Captures every profile observed before cleanup. Requires expected OPS profile count4 and actual descriptor bindings independently checked; no global secret-proof or business PASScredit.'}
  report.update({'captured_after_launch':True,'collector_code_sha256':collector_start_sha256,'final_scan_after_runner_exit':True,'public_file_inventory_stable':True,'final_public_file_inventory_sha256':hashlib.sha256(json.dumps(inventory).encode()).hexdigest(),'observers_write_outside_evidence':True,'captured_private_file_sha256':captured_files,'startup_variant_files_captured':sorted(x for x in captured_files if x.startswith('startup-variant-')),'minimum_credential_length_filter':False,'non_credential_duration_expiry_fields_excluded':True})
  output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'finished':True,'profile_count':len(seen_profiles),'credential_hits':len(hits),'tls_hits':len(tls_hits),'report':str(output)}),flush=True);sys.exit(0 if not hits and not tls_hits and len([x for x in seen_profiles if x.startswith('ops-profile-')])==(int(sys.argv[3]) if len(sys.argv)>3 else 4) else 1)
 time.sleep(.25)
print(json.dumps({'timeout':True,'profiles_captured':len(seen_profiles)}));sys.exit(2)
