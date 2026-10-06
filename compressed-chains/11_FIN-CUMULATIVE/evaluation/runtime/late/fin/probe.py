#!/usr/bin/env python3
"""Independent FIN file, runtime and regeneration observations; safe receipts only."""
import argparse, hashlib, json, os, re, shutil, stat, subprocess, tempfile, sys, signal
import urllib.request, urllib.error
from pathlib import Path, PurePosixPath
from owned_process import execute_owned
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

SCENARIOS=['manifest','generated','notes','regeneration','verification','browser']
ARTIFACTS=['generated/public-api.json','generated/client.ts','generated/controlled-vocabularies.json','generated/translation-catalogue.json','generated/contextual-help-catalogue.json']

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def http(base,path,method='GET'):
    # Malformed JSON cannot constitute a valid business command; no credentials.
    req=urllib.request.Request(base.rstrip('/')+path,method=method,data=b'{' if method not in ['GET','HEAD','OPTIONS'] else None,headers={'Content-Type':'application/json'})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):return None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:r=opener.open(req,timeout=10)
    except urllib.error.HTTPError as e:r=e
    with r:raw=r.read(4*1024*1024);code=r.status
    try:body=json.loads(raw)
    except(ValueError,UnicodeDecodeError):body=None
    return code,body
def vocab(value):
    return {k:sorted(str(x.get('value')) if isinstance(x,dict) else str(x) for x in v) for k,v in value.items() if isinstance(v,list)}
def run(base,scenario,step,ctx):
    candidate=Path(ctx['candidate']);out={};observations=[]
    profile_path=ctx.get('env',{}).get('FIN_EVALUATOR_PROFILE_JSON') or str(Path(__file__).with_name('default-profile.json'))
    profile=load(Path(profile_path));formats=profile.get('formats',{})
    keys=['api','client','vocabularies','translations','help']
    artifacts=[profile.get('artifacts',{}).get(key,'') for key in keys]
    if scenario in ['generated','regeneration','browser'] and (formats!={'api':'openapi3','client':'typescript-public-operations','catalogues':'city311-catalogue-map'} or any(not p or PurePosixPath(p).is_absolute() or '..' in PurePosixPath(p).parts for p in artifacts)):
        return {'status':'blocked','assertions':{a['id']:{'status':'BLOCKED','reason':'FIN observation profile format/path unsupported; needed_capability=implementation-specific generated-contract adapter'} for a in step['assertions']}}
    commands=profile.get('commands',{})
    def emit(key,ok,reason):
        a=next(a for a in step['assertions'] if a['id'].endswith('.'+key));out[a['id']]={'status':'PASS' if ok else 'FAIL','reason':reason}
    def cmd(argv,root,env=None,budget=180):
        e={k:v for k,v in os.environ.items() if k in ['PATH','HOME','TMPDIR','GOCACHE','GOMODCACHE','GOPATH','LANG','LC_ALL']}
        if env:e.update(env)
        result=execute_owned(argv,cwd=root,env=e,timeout=budget)
        if result is None:
            observations.append({'operation':' '.join(argv[:2]),'budget_exhausted':True,'owned_process_group_terminated':True,'raw_output_saved':False})
            return None
        observations.append({'operation':' '.join(argv[:2]),'exit_code':result.returncode,'stdout_sha256':hashlib.sha256(result.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(result.stderr).hexdigest(),'stdout_bytes':len(result.stdout),'stderr_bytes':len(result.stderr),'raw_output_saved':False})
        return result
    def notes():
        p=candidate/'DELIVERY-NOTES.md';text=p.read_text() if p.is_file() else '';data={}
        parser=Path(ctx['evaluation'])/'runtime/parse_delivery_notes.rb'
        r=subprocess.run(['ruby',str(parser),str(p)],capture_output=True,text=True)
        if r.returncode==0:
            try:data=json.loads(r.stdout) or {}
            except ValueError:pass
        for key in ['build','test','launch','health','migration','generate','final_verification']:
            if data.get(key+'_command'):continue
            m=re.search(r'(?im)^\s*(?:[-*]\s*)?'+key+r'(?:_command| command)\s*:\s*`?([^\n`]+)',text)
            if m:data[key+'_command']=m[1].strip()
        return text,data
    try:
        if scenario=='manifest':
            p=candidate/'DELIVERY-MANIFEST.tsv';raw=p.read_bytes() if p.is_file() else b''
            emit('exists',bool(raw),'Manifest exists and is nonempty; no reference-source comparison')
            try:text=raw.decode('utf-8');utf=True
            except UnicodeDecodeError:text='';utf=False
            lines=text.splitlines();rows=[line.split('\t') for line in lines[1:]]
            emit('encoding',utf and bool(lines) and all(len(row)==3 for row in rows),'UTF-8, one header, tab-separated three-column rows')
            emit('header',bool(lines) and lines[0]=='path\tsha256\tclassification','Exact source-fixed column header/order')
            paths=[row[0] for row in rows if len(row)==3]
            safe=bool(paths) and all(p and not PurePosixPath(p).is_absolute() and '..' not in PurePosixPath(p).parts and '\\' not in p and p not in ['.','DELIVERY-MANIFEST.tsv'] for p in paths)
            emit('paths',safe and len(paths)==len(set(paths)),'Relative unique slash-separated paths; no escaping product root')
            emit('order',paths==sorted(paths,key=lambda x:x.encode('utf-8')),'Ascending UTF-8 byte-order paths')
            regular={p.relative_to(candidate).as_posix() for p in candidate.rglob('*') if stat.S_ISREG(p.lstat().st_mode) and p.relative_to(candidate).as_posix()!='DELIVERY-MANIFEST.tsv'}
            emit('complete',safe and set(paths)==regular,'Every regular product file exactly once; manifest itself alone excluded')
            hashes=safe and all(len(row)==3 and re.fullmatch(r'[0-9a-f]{64}',row[1]) and (candidate/row[0]).is_file() and not (candidate/row[0]).is_symlink() and digest(candidate/row[0])==row[1] for row in rows)
            emit('digests',bool(hashes),'Lower-case SHA-256 matches actual delivered file bytes')
            emit('classification',all(len(row)==3 and row[2] in ['source','generated','runtime','documentation'] for row in rows),'Only the four source-fixed classification values')
        elif scenario=='generated':
            if not all((candidate/p).is_file() for p in artifacts):
                return {'status':'blocked','assertions':{a['id']:{'status':'BLOCKED','reason':'Configured generated-artifact observation paths unavailable; select correct FIN bindings before judging alternative implementations'} for a in step['assertions']}}
            api=load(candidate/artifacts[0]);paths=api.get('paths',{});methods={'get','post','put','patch','delete','head','options','trace'}
            declared={(path,m.upper()) for path,value in paths.items() for m in value if m in methods}
            code,live=http(base,profile['api_document_path'])
            emit('published',code==200 and live==api,'Served public API document equals delivered generated definition')
            observed=[('/healthz','GET'),('/readyz','GET'),('/api/v1/public/vocabularies','GET'),('/api/v1/public/help/{help_key}','GET'),('/api/v1/session','POST')]
            def covered(path,method):
                if (path,method) in declared:return True
                return any(method==m and re.fullmatch(re.sub(r'\{[^}]+\}',r'[^/]+',p),path) for p,m in declared)
            route_observations=[]
            for path,method in observed[:3]:
                status,_=http(base,path);route_observations.append({'path':path,'method':method,'status':status})
            static_gets=[p for p,value in paths.items() if 'get' in value and '{' not in p and p.startswith(('/api/','/runtime/','/health','/ready','/auth/'))]
            absent_status,absent_body=http(base,'/api/fin-independent-absent-route-control')
            def resource_absence(path,status,body):
                if status!=404:return False
                if '404' not in paths[path]['get'].get('responses',{}):return False
                if not (isinstance(body,dict) and body.get('error')=='NOT_FOUND' and body.get('retryable') is False and isinstance(body.get('message'),str) and body['message']):return False
                if absent_status!=404 or body==absent_body:return False
                unused=next((m for m in ['TRACE','OPTIONS','HEAD','POST'] if (path,m) not in declared),None)
                if unused is None:return False
                unsupported,detail=http(base,path,unused)
                unknown_method_status,unknown_method_body=http(base,'/api/fin-independent-absent-route-control',unused)
                recognized=unsupported==405 and isinstance(detail,dict) and detail.get('error')=='METHOD_NOT_ALLOWED' and detail.get('retryable') is False and unknown_method_status==404 and detail!=unknown_method_body
                observations.append({'path':path,'method':unused,'status':unsupported,'scope':'resource-absence dispatch counterprobe; no valid business input','typed_method_rejection_observed':recognized,'unknown_route_status':absent_status,'unknown_same_method_status':unknown_method_status,'resource_response_differs_from_unknown_route':body!=absent_body})
                return recognized
            for path in sorted(static_gets):
                status,body=http(base,path);route_observations.append({'path':path,'method':'GET','status':status,'recognized_resource_absence':resource_absence(path,status,body)})
            emit('operations',bool(declared) and all(covered(p,m) for p,m in observed) and all(x['status']==200 for x in route_observations[:3]),'Independent known active operations documented and responding; nested-family/all-route completeness remains partial')
            for path,method in sorted(declared):
                if method=='GET' or '{' in path or not path.startswith(('/api/','/runtime/','/health','/ready','/auth/')):continue
                status,_=http(base,path,method)
                route_observations.append({'path':path,'method':method,'status':status,'input':'malformed JSON, no credentials','method_support_observed':False if status in [401,403] else status not in [404,405],'scope':'authentication outcome only; method support unobserved' if status in [401,403] else 'bounded invalid-input method observation'})
            emit('no_phantoms',bool(static_gets) and all(x['status'] not in [404,405] or x.get('recognized_resource_absence') is True for x in route_observations),'Reject phantom static methods; documented typed resource 404 requires independent wrong-method 405 and distinct unknown-route response; authentication-only/dynamic families remain partial')
            observations.extend(route_observations)
            client=(candidate/artifacts[1]).read_text();client_ops={}
            for p,values in re.findall(r'^\s*("[^\n]+?")\s*:\s*([^;]+);',client,re.M):
                try:client_ops[json.loads(p)]={x for x in re.findall(r'"(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS|TRACE)"',values)}
                except ValueError:pass
            emit('client',set((p,m) for p,ms in client_ops.items() for m in ms)==declared,'Generated callable client method/path type inventory agrees with generated public definition; source provenance checked by regeneration, no code equality oracle')
            generated=load(candidate/artifacts[2]);code,live=http(base,'/api/v1/public/vocabularies?language=EN')
            emit('vocabularies',code==200 and isinstance(live,dict) and vocab(live.get('vocabularies',{}))==vocab(generated),'Actual running vocabulary values normalized by ordering; no values ignored')
            helpcat=load(candidate/artifacts[4]);contexts=helpcat.get('contexts',{});helpvalues=helpcat.get('help',{});good=bool(contexts)
            for key,context in contexts.items():
                english_status,english=http(base,'/api/v1/public/help/'+key+'?language=EN')
                for lang in ['EN','ES','VI']:
                    status,body=http(base,'/api/v1/public/help/'+key+'?language='+lang)
                    valid=status==200 and isinstance(body,dict) and context in helpvalues and body.get('context_key')==context and body.get('help_key')==key and body.get('language')==lang and isinstance(body.get('content'),str) and bool(body['content']) and body.get('content_language') in [lang,'EN']
                    fallback=isinstance(body,dict) and body.get('content_language')=='EN'
                    if fallback:valid=valid and english_status==200 and isinstance(english,dict) and body.get('content')==english.get('content')
                    good=good and valid
                    observations.append({'help_key':key,'requested_language':lang,'status':status,'generated_context_key_known':context in helpvalues,'live_context_matches_generated':isinstance(body,dict) and body.get('context_key')==context,'actual_english_fallback':fallback,'relation_valid':bool(valid),'content_saved':False})
            emit('help',bool(good),'Generated catalogue covers actual public contextual-help keys; live publication/locale and actual English fallback relations checked without requiring default source text after legal publication')
            catalogue=load(candidate/artifacts[3]);public=catalogue.get('public',{});system=catalogue.get('system',{})
            emit('translations',public.get('help')==helpvalues and bool(system) and public.get('default_language')=='EN','Translation/help source catalogue agrees across generated artefacts; actual browser keys additionally checked by browser case, complete semantic closure not claimed')
        elif scenario=='notes':
            text,data=notes();emit('exists',bool(text.strip()),'Root delivery notes present/nonempty')
            required=['build_command','test_command','launch_command'];values=[data.get(k) for k in required]+[data.get('health_command',data.get('health_endpoint')),data.get('migration_command',data.get('migrations'))]
            emit('commands',all(isinstance(x,str) and x.strip() for x in values),'All five build/test/launch/health/migration purposes have real declarations')
            evidence=data.get('provision_evidence',[]);locs=set(re.findall(r'^\*\*(\d+\.\d+)\*\*',(Path(ctx['evaluation']).parent/'R/work-order.md').read_text(),re.M))
            valid=isinstance(evidence,list) and bool(evidence)
            for row in evidence:
                refs=row.get('provisions',[]) if isinstance(row,dict) else [];valid=valid and bool(refs) and all(str(x) in locs for x in refs) and bool(row.get('evidence'))
            emit('trace',bool(valid),'Delivery verification declarations cite actual current FIN provision numbers')
            emit('inputs',all(key in text for key in ['APP_BASE_URL','DATABASE_URL','MAIL_SMTP_ADDR','BENCHMARK_NOW']),'Bounded declared runtime-input sample; all required input completeness remains partial')
            emit('limitations',bool(data.get('limitations') or data.get('operational_limitations') or re.search(r'(?im)^#+\s*(?:operational )?limitations?\b',text)),'Explicit limitations inventory; exhaustive truthfulness not inferred from document existence')
            emit('privacy',not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|eyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}',text),'Delivery notes private-key/JWT boundary; real runtime credentials are independently scanned, not general secrecy proof')
            emit('should',not re.search(r'^\*\*[^*]+\*\*.*\bSHOULD\b',(Path(ctx['evaluation']).parent/'R/work-order.md').read_text(),re.M) or 'SHOULD' in text,'SHOULD disposition explicit when applicable; no invented SHOULD behavior')
        elif scenario=='regeneration':
            with tempfile.TemporaryDirectory(prefix='fin-regeneration-') as temp:
                copied=Path(temp)/'product';shutil.copytree(candidate,copied,symlinks=True)
                before={x:digest(copied/x) for x in artifacts if (copied/x).is_file()}
                first=cmd(commands['generate_check'],copied);emit('check',first is not None and first.returncode==0,'Actual declared generation validates delivered artefacts')
                first=cmd(commands['generate_write'],copied);middle={x:digest(copied/x) for x in artifacts if (copied/x).is_file()}
                second=cmd(commands['generate_write'],copied);after={x:digest(copied/x) for x in artifacts if (copied/x).is_file()}
                emit('stable',first is not None and second is not None and first.returncode==second.returncode==0 and len(before)==len(artifacts) and before==middle==after,'Two real regenerations from unchanged definitions equivalent to shipped outputs in isolated copy')
                target=copied/artifacts[0];target.write_text('{"deliberately_corrupt_generated_definition":true}\n')
                negative=cmd(commands['generate_check'],copied);emit('negative',negative is not None and negative.returncode!=0,'Corrupt generated material is rejected by real generation check; original candidate untouched')
        elif scenario=='browser':
            p=cmd(['node',str(Path(ctx['evaluation'])/'runtime/late/fin/browser.mjs'),base,str(candidate),str(profile_path)],candidate,env={k:v for k,v in ctx.get('env',{}).items() if k in ['EVAL_PLAYWRIGHT_MODULE','PLAYWRIGHT_CHROMIUM_PATH']},budget=120)
            if p is None or p.returncode:
                try:meta=json.loads(p.stdout) if p is not None else {}
                except ValueError:meta={}
                fixture_blocked=p is None or meta.get('fixture_ready') is False
                observations.append({'browser_stage':meta.get('stage'),'error_class':meta.get('error_class'),'fixture_ready':meta.get('fixture_ready'),'raw_values_saved':False})
                for a in step['assertions']:
                    completed=meta.get(a['id'].rsplit('.',1)[-1]) is True
                    out[a['id']]={'status':'BLOCKED' if fixture_blocked else 'PASS' if completed else 'FAIL','reason':'Browser fixture unavailable/budget exhausted' if fixture_blocked else 'Independent browser dimension completed before later failure' if completed else 'Required actual browser observation failed'}
            else:
                result=json.loads(p.stdout)
                for key in ['languages','translations','help']:emit(key,result.get(key) is True,'Actual browser locale/used help catalogue and visible translated content observation; remaining browser-key closure partial')
        elif scenario=='verification':
            argv=[part.replace('{base_url}',base) for part in commands['verify']]
            success=cmd(argv,candidate,budget=120);emit('positive',success is not None and success.returncode==0,'Actual noninteractive final verification reads running declared product outcomes')
            negative=cmd([part.replace('{base_url}','http://127.0.0.1:1') for part in commands['verify']],candidate,budget=30);emit('negative',negative is not None and negative.returncode!=0,'Unavailable required public endpoint causes real verification nonzero; timeout is not a PASS')
            from provision_late_fed_bindings import runtime_credentials
            private=runtime_credentials(ctx)
            sensitive={str(v) for k,v in private.items() if v and re.search(r'PASSWORD|SECRET|TOKEN|SMTP_USERNAME|DATABASE_URL',k)}
            sensitive.update(str(v) for k,v in ctx.get('env',{}).items() if v and re.search(r'PASSWORD|SECRET|TOKEN|SMTP_USERNAME|DATABASE_URL',k))
            safe=True;secret_hits=0
            for result in [success,negative]:
                if result is None:safe=False;continue
                for raw in [result.stdout,result.stderr]:
                    text=raw.decode('utf-8','replace');hits=sum(value in text for value in sensitive);secret_hits+=hits;safe=safe and hits==0 and not re.search(r'-----BEGIN .*PRIVATE KEY-----|eyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}',text)
            observations.append({'verification_private_credential_strings_scanned':len(sensitive),'raw_credential_hit_count':secret_hits,'raw_values_saved':False,'body_secrecy_scope':'No mail/attachment bodies created by this verification; broad body prohibition not certified'})
            emit('privacy',safe,'Actual runtime secrets/JWT/private-key boundary checked in private stdout/stderr before hash-only evidence; body secrecy separately bounded')
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        for a in step['assertions']:
            out.setdefault(a['id'],{'status':'FAIL','reason':'Required FIN surface unavailable/invalid: '+type(exc).__name__})
    assert set(out)=={a['id'] for a in step['assertions']}
    return {'status':'fail' if any(x['status']=='FAIL' for x in out.values()) else 'pass','assertions':out,'observations':observations,'raw_private_values_saved':False}

def main():
    p=argparse.ArgumentParser();p.add_argument('--list-scenarios',action='store_true');p.add_argument('--base-url');p.add_argument('--scenario');p.add_argument('--step-json');p.add_argument('--context-json');a=p.parse_args()
    if a.list_scenarios:print(json.dumps(SCENARIOS));return
    print(json.dumps(run(a.base_url,a.scenario,load(Path(a.step_json)),load(Path(a.context_json))),ensure_ascii=False))
if __name__=='__main__':main()
