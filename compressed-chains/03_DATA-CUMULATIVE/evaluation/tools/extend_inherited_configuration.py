#!/usr/bin/env python3
"""Author inherited configuration observations without changing Contract semantics."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

E=Path(__file__).resolve().parents[1]
KEYS=('APP_BASE_URL','HTTP_ADDR','DATABASE_URL','LOG_LEVEL','HTTP_METRICS',
      'HTTP_METRICS_NAME','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD')
PLAIN=KEYS[-3:]
VALID={key:[('one-character','x'),('unicode','配置校准'),('space',' ')] for key in PLAIN}
VALID.update({
 'APP_BASE_URL':[('http','http://city.example'),('https-root','https://city.example/'),('ipv6','http://[::1]:8080')],
 'HTTP_ADDR':[('port-1',':1'),('port-65535',':65535'),('ipv4','0.0.0.0:8081'),
              ('ipv6','[::]:8080'),('loopback-ipv4','127.0.0.1:8080'),('loopback-ipv6','[::1]:8080')],
 'DATABASE_URL':[('postgres','{{generated.database_url}}'),
                 ('postgresql','postgresql://city311:{{generated.database_password}}@postgresql:5432/city311?sslmode=disable')],
 'LOG_LEVEL':[(value,value) for value in ('debug','info','warn','error')],
 'HTTP_METRICS':[('true','true')],
})
INVALID={
 'APP_BASE_URL':[('scheme','ftp://city.example'),('query','https://city.example/?query=invalid-origin'),
                 ('fragment','https://city.example/#invalid-origin'),('userinfo','https://invalid-user:invalid-password@city.example'),
                 ('encoded-path','https://city.example/%2f')],
 'HTTP_ADDR':[('missing-port','0.0.0.0'),('nonnumeric-port','0.0.0.0:invalid-port'),
              ('whitespace-host','invalid host:8080'),('unbracketed-ipv6','::1:8080')],
 'DATABASE_URL':[('scheme','https://postgresql/city311'),('hostless','postgres:///city311'),
                 ('database-missing','postgres://postgresql:5432'),('database-empty','postgres://postgresql:5432/'),
                 ('credentialed-missing-database','postgres://calibration:C311_SENTINEL_INHERITED_DB_COMPONENT@postgresql:5432')],
 'LOG_LEVEL':[('uppercase','DEBUG'),('whitespace',' info ')],
 'HTTP_METRICS':[('uppercase','TRUE'),('numeric','1')],
}
SUFFIXES={'syntax':'result-1','rejection':'result-2','diagnostic':'result-3','secrecy':'result-4'}
RUNTIME_VALUES='[env.DATABASE_URL,env.POSTGRES_PASSWORD,env.SESSION_SECRET,env.SEED_STAFF_PASSWORD,env.HTTP_METRICS_USERNAME,env.HTTP_METRICS_PASSWORD,env.MAIL_SMTP_USERNAME,env.MAIL_SMTP_PASSWORD,env.OIDC_CLIENT_SECRET,env.GATEWAY_SINK_SECRET]'


def identity(key):return 'CURRENT-BASE-INVALID-'+key

def observable(key,suffix):return 'current-base-invalid-'+key.lower()+'.'+SUFFIXES[suffix]

def valid_case(key,label):return 'inherited-config-valid-'+key.lower().replace('_','-')+'-'+label

def form_case(key,label):return 'inherited-config-form-'+key.lower().replace('_','-')+'-'+label

def secrecy(value):
    # Compare decoded scalar values, so JSON escaping cannot hide a credential.
    secrets=[value] if isinstance(value,str) and value else []
    try:
        password=urlsplit(value).password if isinstance(value,str) else None
        if password:secrets.append(unquote(password))
    except ValueError:pass
    values=RUNTIME_VALUES+' + '+json.dumps(secrets)
    return '([.. | scalars | tostring] + [.. | objects | keys[]]) as $values | ('+values+') | any(.[]; . as $secret | type=="string" and length>0 and any($values[]; contains($secret)))'


def generate(cases,projection,bindings):
    nodes={n['contract_id']:n for n in projection['nodes']};existing={c['id'] for c in cases['cases']}
    additions=[];new_bindings=[];binding_updates=[];assertion_updates=[];audit=[]
    definitions={a['id']:(c,s,a) for c in cases['cases'] for s in c['steps'] for a in s.get('assertions',[])}
    def assertion(key,cid,suffix,kind,source,matcher,owner,rule):
        aid=cid+'.'+suffix
        new_bindings.append({'assertion_id':aid,'case_id':cid,'contract_id':identity(key),'observable_id':observable(key,owner),
                             'scope':'inherited','basis':rule,'related_contract_ids':[],'calibration':'unverified'})
        return {'id':aid,'type':kind,'contract':'invariant','hard':False,'source':{'kind':source},'matcher':matcher,'rule':rule,
                'workorder_refs':[{'task_id':'02_SYS-CUMULATIVE','provisions':['4.1['+key+']','4.2','4.3','4.4']}]}
    for key in KEYS:
        node=nodes[identity(key)]
        if node['scope']!='inherited' or {o['observable_id'] for o in node['observables']}!={observable(key,s) for s in SUFFIXES}:
            raise ValueError('inherited Contract identity or observables changed: '+key)
        for label,value in VALID[key]:
            cid=valid_case(key,label)
            if cid in existing:continue
            rule='4.1['+key+']: independently supplied '+label+' valid input is accepted and the HTTP listener opens.'
            steps=[{'op':'startup_variant','service':'application','environment':{key:value},'expect_exit':'zero',
                    'assertions':[assertion(key,cid,'accepted','process','process',{'exit':'zero','listener':'open'},'syntax',rule)]},
                   {'op':'startup_variant','service':'application','environment':{},'expect_exit':'zero',
                    'assertions':[assertion(key,cid,'restored','process','process',{'exit':'zero','listener':'open'},'syntax','Restore the independently supplied runtime after the configuration observation.')]}]
            additions.append({'id':cid,'stage':'configuration','applies_to':['candidate','B','ref'],'steps':steps})
        for label,value in INVALID.get(key,[]):
            cid=form_case(key,label)
            if cid in existing:continue
            rule='4.1-4.4: '+key+' '+label+' is malformed, exits nonzero before listening, and produces exactly one safe diagnostic.'
            process=assertion(key,cid,'rejected','process','process',{'exit':'nonzero','listener':'closed'},'rejection',rule)
            diagnostic=assertion(key,cid,'diagnostic','json','application_log',{'predicate':'.level=="error" and .component=="bootstrap" and .event=="config_invalid" and .input=='+json.dumps(key),'json_document_count':1},'diagnostic',rule)
            confidential=assertion(key,cid,'secrecy','json','application_log',{'predicate':secrecy(value),'expect':'absent'},'secrecy',rule)
            additions.append({'id':cid,'stage':'configuration','applies_to':['candidate','B','ref'],'steps':[
                {'op':'startup_variant','service':'application','environment':{key:value},'expect_exit':'nonzero','assertions':[process]},
                {'op':'log_json','service':'application','assertions':[diagnostic,confidential]}]})
        for original in bindings['bindings']:
            if original['contract_id']!=identity(key):continue
            aid=original['assertion_id'];owner=original['observable_id']
            if aid.startswith('core.invalid.'):
                suffix=aid.rsplit('.',1)[-1]
                desired={'form':'syntax','exit':'rejection','diagnostic':'diagnostic','stream':'diagnostic',
                         'secret':'secrecy','runtime-secrets':'secrecy','input-value':'secrecy'}.get(suffix)
                if desired and owner!=observable(key,desired):
                    updated=copy.deepcopy(original);updated['observable_id']=observable(key,desired)
                    updated['basis']='Inherited startup assertion '+suffix+' observes '+desired+'; preserve predecessor identity without catch-all secrecy ownership.'
                    binding_updates.append(updated);owner=updated['observable_id']
            case,step,definition=definitions[aid]
            changed=copy.deepcopy(definition)
            environment=next((s.get('environment',{}) for s in case['steps'] if s['op']=='startup_variant'),{})
            if owner==observable(key,'secrecy') and definition['type']=='json':
                changed['matcher']['predicate']=secrecy(environment.get(key))
                changed['matcher']['expect']='absent'
            if owner==observable(key,'diagnostic') and definition['type']=='json':
                changed['matcher']['json_document_count']=1
            if changed!=definition:assertion_updates.append(changed)
        audit.append({'contract_id':identity(key),'observables':node['observables'],
                      'positive_scenarios':[label for label,_ in VALID[key]],'additional_invalid_scenarios':[label for label,_ in INVALID.get(key,[])],
                      'certification_state':'unverified','required_negative_classes':['rejects-valid-inherited-boundary','accepts-invalid-inherited-input','wrong-bootstrap-diagnostic','bootstrap-leaks-credentials','bootstrap-leaks-database-password'],
                      'limits':['HTTP_ADDR IPv6 and loopback require direct namespace listener observation before certification.'] if key=='HTTP_ADDR' else []})
    return {'schema':'inherited-configuration-authoring-v1','draft_only':True,'cases':additions,'bindings':new_bindings,
            'binding_updates':binding_updates,'assertion_updates':assertion_updates,'audit':audit}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    files={'cases':'config/cases.json','projection':'config/contract-evaluators.json','bindings':'review/assertion-bindings.json'}
    sources={key:json.loads((E/path).read_text()) for key,path in files.items()}
    bundle=generate(**sources);bundle['source_hashes']={path:hashlib.sha256((E/path).read_bytes()).hexdigest() for path in files.values()}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
    if args.apply:
        sources['cases']['cases']+=bundle['cases'];updates={a['id']:a for a in bundle['assertion_updates']}
        for case in sources['cases']['cases']:
            for step in case['steps']:
                if 'assertions' in step:step['assertions']=[updates.get(a['id'],a) for a in step['assertions']]
        updates={b['assertion_id']:b for b in bundle['binding_updates']}
        sources['bindings']['bindings']=[updates.get(b['assertion_id'],b) for b in sources['bindings']['bindings']]+bundle['bindings']
        manifest=json.loads((E/'config/manifest.json').read_text())
        for case in bundle['cases']:
            manifest['case_order'].append(case['id']);manifest['inherited_cases'].append(case['id']);manifest['contract_scope'][case['id']]='inherited'
        rotation='cov90-sys-bridge-identity-integrations-positive'
        if rotation in manifest['case_order']:
            manifest['case_order'].remove(rotation);manifest['case_order'].append(rotation)
        for path,value in [('config/cases.json',sources['cases']),('review/assertion-bindings.json',sources['bindings']),('config/manifest.json',manifest)]:
            (E/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'cases':len(bundle['cases']),'assertions':len(bundle['bindings']),'binding_corrections':len(bundle['binding_updates']),'assertion_corrections':len(bundle['assertion_updates']),'applied':args.apply}))


if __name__=='__main__':main()
