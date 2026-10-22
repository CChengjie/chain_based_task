#!/usr/bin/env python3
"""Draft positive SYS configuration boundaries and precise observable bindings.

The default writes a review bundle only. --apply is an explicit later integration
step; this generator never changes Contract coverage or certification records.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

E = Path(__file__).resolve().parents[1]
KEYS = ('SESSION_SECRET', 'SEED_STAFF_PASSWORD', 'MAIL_SMTP_ADDR', 'MAIL_SMTP_USERNAME',
        'MAIL_SMTP_PASSWORD', 'MAIL_SENDER', 'OIDC_ISSUER_URL', 'OIDC_CLIENT_ID',
        'OIDC_CLIENT_SECRET', 'SAML_METADATA_URL', 'SAML_ENTITY_ID')
PLAIN = ('SEED_STAFF_PASSWORD', 'MAIL_SMTP_USERNAME', 'MAIL_SMTP_PASSWORD',
         'OIDC_CLIENT_ID', 'OIDC_CLIENT_SECRET', 'SAML_ENTITY_ID')
VALID = {key:[('one-character','x'),('unicode','配置校准'),('space',' ')] for key in PLAIN}
VALID.update({
    'SESSION_SECRET':[('32-ascii','X'*32),('32-unicode','密'*32),('33-ascii','X'*33)],
    'MAIL_SMTP_ADDR':[('port-1','mail.city.example:1'),('port-65535','mail.city.example:65535'),
                      ('ipv4','127.0.0.1:1025'),('ipv6','[::1]:1025')],
    'MAIL_SENDER':[('plus-local','config+probe@city.example'),('uppercase-domain','config@CITY.EXAMPLE'),
                   ('quoted-local','"config probe"@city.example')],
    'OIDC_ISSUER_URL':[('http-path','http://identity.city.example/realms/config-probe'),
                        ('https-path','https://identity.city.example/realms/config-probe')],
    'SAML_METADATA_URL':[('http-path','http://identity.city.example/metadata/probe.xml'),
                         ('https-path','https://identity.city.example/metadata/probe.xml'),
                         ('query','https://identity.city.example/metadata?realm=city311'),
                         ('fragment','https://identity.city.example/metadata.xml#descriptor'),
                         ('userinfo','https://config-probe:configuration-password@identity.city.example/metadata.xml')],
})
INVALID = {
    'MAIL_SMTP_ADDR':[('missing-port','mail.city.example'),('nonnumeric-port','mail.city.example:notaport'),
                      ('whitespace-host','mail city.example:1025'),('unbracketed-ipv6','::1:1025')],
    'MAIL_SENDER':[('missing-local','@city.example'),('missing-at','config.city.example')],
    'OIDC_ISSUER_URL':[('scheme','ftp://identity.city.example/realms/city311'),('hostless','http:///realms/city311'),
                        ('query','https://identity.city.example/realms/city311?probe=1'),
                        ('fragment','https://identity.city.example/realms/city311#probe'),
                        ('userinfo','https://probe:invalid-issuer-credential@identity.city.example/realms/city311')],
    'SAML_METADATA_URL':[('scheme','ftp://identity.city.example/metadata.xml'),('hostless','http:///metadata.xml')],
}
RUNTIME_VALUES = '[env.DATABASE_URL,env.POSTGRES_PASSWORD,env.SESSION_SECRET,env.SEED_STAFF_PASSWORD,env.HTTP_METRICS_USERNAME,env.HTTP_METRICS_PASSWORD,env.MAIL_SMTP_USERNAME,env.MAIL_SMTP_PASSWORD,env.OIDC_CLIENT_SECRET,env.GATEWAY_SINK_SECRET]'


def secrecy_predicate(value):
    secrets=[value] if isinstance(value,str) and value else []
    try:
        password=urlsplit(value).password if isinstance(value,str) else None
        if password:secrets.append(unquote(password))
    except ValueError:pass
    values=RUNTIME_VALUES+' + '+json.dumps(secrets)
    return '([.. | scalars | tostring] + [.. | objects | keys[]]) as $values | ('+values+') | any(.[]; . as $secret | type=="string" and length>0 and any($values[]; contains($secret)))'


def identity(key):
    return 'SYS-CONFIG-'+key.replace('_','-')


def observable(key, suffix):
    return 'sys-config-'+key.lower().replace('_','-')+'.'+suffix


def generate(cases, projection, bindings):
    node_map={node['contract_id']:node for node in projection['nodes']}
    existing={case['id'] for case in cases['cases']}
    additions=[];new_bindings=[];binding_updates=[];assertion_updates=[];audit=[]
    def assertion(key,case_id,suffix,kind,source,matcher,ownership,rule):
        aid=case_id+'.'+suffix;node=node_map[identity(key)]
        new_bindings.append({'assertion_id':aid,'case_id':case_id,'contract_id':identity(key),
                             'observable_id':observable(key,ownership),'scope':node['scope'],
                             'basis':rule,'related_contract_ids':[],'calibration':'unverified'})
        return {'id':aid,'type':kind,'contract':'invariant','hard':False,'source':{'kind':source},
                'matcher':matcher,'rule':rule,'workorder_refs':[{'task_id':'02_SYS-CUMULATIVE','provisions':['4.1['+key+']','4.2','4.3','4.4']}]}
    for key in KEYS:
        node=node_map[identity(key)]
        required={observable(key,suffix) for suffix in ('syntax','rejection','diagnostic','secrecy')}
        if {item['observable_id'] for item in node['observables']}!=required:
            raise ValueError('unexpected observable inventory: '+key)
        for label,value in VALID[key]:
            cid='config-valid-'+key.lower().replace('_','-')+'-'+label
            if cid in existing:continue
            rule='SYS 4.1['+key+']: independently supplied '+label+' valid value must be accepted at process startup and the application must listen; external service reachability is a separate obligation.'
            steps=[{'op':'startup_variant','service':'application','environment':{key:value},'expect_exit':'zero',
                    'assertions':[assertion(key,cid,'accepted','process','process',{'exit':'zero','listener':'open'},'syntax',rule)]},
                   {'op':'startup_variant','service':'application','environment':{},'expect_exit':'zero',
                    'assertions':[assertion(key,cid,'restored','process','process',{'exit':'zero','listener':'open'},'syntax',
                                            'Restore the evaluator-provided valid runtime after this independent input variation.')]}]
            additions.append({'id':cid,'stage':'configuration','applies_to':['candidate','B','ref'],'steps':steps})
        for label,value in INVALID.get(key,[]):
            cid='config-form-'+key.lower().replace('_','-')+'-'+label
            if cid in existing:continue
            rule='SYS 4.1-4.4: '+key+' '+label+' is malformed and must exit nonzero before listening with one safe diagnostic.'
            process=assertion(key,cid,'rejected','process','process',{'exit':'nonzero','listener':'closed'},'rejection',rule)
            diagnostic=assertion(key,cid,'diagnostic','json','application_log',{
                'predicate':'.level=="error" and .component=="bootstrap" and .event=="config_invalid" and .input=='+json.dumps(key),
                'json_document_count':1},'diagnostic',rule)
            secrecy=assertion(key,cid,'secrecy','json','application_log',{'predicate':
                secrecy_predicate(value),'expect':'absent'},'secrecy',rule)
            additions.append({'id':cid,'stage':'configuration','applies_to':['candidate','B','ref'],
                              'steps':[{'op':'startup_variant','service':'application','environment':{key:value},'expect_exit':'nonzero','assertions':[process]},
                                       {'op':'log_json','service':'application','assertions':[diagnostic,secrecy]}]})
        # Keep historical assertion identity but fix old catch-all ownership.
        for binding in bindings['bindings']:
            if binding['contract_id']!=identity(key):continue
            aid=binding['assertion_id'];suffix=aid.rsplit('.',1)[-1]
            desired={'form':'syntax','exit':'rejection','diagnostic':'diagnostic','stream':'diagnostic',
                     'secret':'secrecy','runtime-secrets':'secrecy','input-value':'secrecy'}.get(suffix)
            if aid.startswith('core.invalid.') and desired and binding['observable_id']!=observable(key,desired):
                updated=copy.deepcopy(binding);updated['observable_id']=observable(key,desired)
                updated['basis']='Corrected SYS startup assertion ownership: '+suffix+' observes '+desired+', not a catch-all secrecy claim.'
                binding_updates.append(updated)
        owned_secrecy={b['assertion_id'] for b in bindings['bindings']
                       if b['contract_id']==identity(key) and b['observable_id']==observable(key,'secrecy')}
        for case in cases['cases']:
            environment=next((step.get('environment',{}) for step in case['steps'] if step['op']=='startup_variant'),{})
            value=environment.get(key)
            for step in case['steps']:
                for original in step.get('assertions',[]):
                    if original['id'] not in owned_secrecy or original['type']!='json':continue
                    expected=secrecy_predicate(value)
                    if original['matcher'].get('predicate')==expected and original['matcher'].get('expect')=='absent':continue
                    updated=copy.deepcopy(original);updated['matcher']['predicate']=expected;updated['matcher']['expect']='absent'
                    assertion_updates.append(updated)
        gaps=[]
        if key=='SAML_METADATA_URL':gaps.append('New query/fragment/userinfo positives must pass after removing the product\'s former APP origin restrictions; all three are legal absolute metadata URL forms.')
        if key=='OIDC_ISSUER_URL':gaps.append('OIDC issuer protocol restrictions exclude query/fragment and must be reviewed separately from SAML metadata URL syntax.')
        if key=='SEED_STAFF_PASSWORD':gaps.append('The configuration row says non-empty; one-character/space acceptance tests only syntactic startup acceptance, not conformance of local account password lifecycle rules in section 10.')
        audit.append({'contract_id':identity(key),'observables':node['observables'],
                      'positive_scenarios':[{'label':label,'value_sha256':hashlib.sha256(value.encode()).hexdigest()} for label,value in VALID[key]],
                      'additional_invalid_scenarios':[label for label,value in INVALID.get(key,[])],
                      'certification_state':'unverified','semantic_questions':gaps,
                      'required_negative_classes':['accepts-invalid-sys-input','wrong-bootstrap-diagnostic','bootstrap-leaks-credentials','rejects-valid-boundary'],
                      'required_evidence':'Every current bound assertion PASS in current reference evidence; named core-defect FAIL receipts for each observable; invalid-input leak mutation for nonempty malformed forms.'})
    return {'schema':'sys-configuration-authoring-bundle-v1','draft_only':True,'cases':additions,'bindings':new_bindings,
            'binding_updates':binding_updates,'assertion_updates':assertion_updates,'audit':audit,'source_hashes':{}}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--apply',action='store_true',help='Explicitly integrate cases/bindings; never certify coverage')
    args=parser.parse_args()
    files={'cases':'config/cases.json','projection':'config/contract-evaluators.json','bindings':'review/assertion-bindings.json'}
    source={key:json.loads((E/value).read_text()) for key,value in files.items()}
    bundle=generate(**source);bundle['source_hashes']={value:hashlib.sha256((E/value).read_bytes()).hexdigest() for value in files.values()}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
    if args.apply:
        manifest=json.loads((E/'config/manifest.json').read_text())
        source['cases']['cases']+=bundle['cases']
        assertion_updates={a['id']:a for a in bundle['assertion_updates']}
        for case in source['cases']['cases']:
            for step in case['steps']:
                if 'assertions' in step:
                    step['assertions']=[assertion_updates.get(a['id'],a) for a in step['assertions']]
        updates={b['assertion_id']:b for b in bundle['binding_updates']}
        source['bindings']['bindings']=[updates.get(b['assertion_id'],b) for b in source['bindings']['bindings']]+bundle['bindings']
        for case in bundle['cases']:
            manifest['case_order'].append(case['id']);manifest['current_cases'].append(case['id']);manifest['contract_scope'][case['id']]='current'
        rotation='cov90-sys-bridge-identity-integrations-positive'
        if rotation in manifest['case_order']:
            manifest['case_order'].remove(rotation);manifest['case_order'].append(rotation)
        for relative,value in [('config/cases.json',source['cases']),('review/assertion-bindings.json',source['bindings']),('config/manifest.json',manifest)]:
            (E/relative).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'cases':len(bundle['cases']),'assertions':len(bundle['bindings']),'binding_corrections':len(bundle['binding_updates']),'invalid_value_secrecy_corrections':len(bundle['assertion_updates']),'applied':args.apply}))


if __name__=='__main__':main()
