#!/usr/bin/env python3
"""Update inherited declarations and controlled credentials for DATA clauses."""
import json
import re
from pathlib import Path

E=Path(__file__).resolve().parents[1]
T=E.parent

def objects(value):
    if isinstance(value,dict):
        yield value
        for child in value.values():yield from objects(child)
    elif isinstance(value,list):
        for child in value:yield from objects(child)

def main():
    path=E/'config/cases.json';cases=json.loads(path.read_text())
    manifest_path=E/'config/manifest.json';manifest=json.loads(manifest_path.read_text())
    original={}
    for line in (T/'runtime/compose.env').read_text().splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            key,value=line.split('=',1);original[key.strip()]=value.strip()
    inputs=('APP_BASE_URL HTTP_ADDR DATABASE_URL LOG_LEVEL HTTP_METRICS HTTP_METRICS_NAME HTTP_METRICS_USERNAME HTTP_METRICS_PASSWORD SESSION_SECRET SEED_STAFF_PASSWORD MAIL_SMTP_ADDR MAIL_SMTP_USERNAME MAIL_SMTP_PASSWORD MAIL_SENDER OIDC_ISSUER_URL OIDC_CLIENT_ID OIDC_CLIENT_SECRET SAML_METADATA_URL SAML_ENTITY_ID GATEWAY_SINK_SECRET OAUTH_AUDIENCE EXPORT_PAGE_SIZE_DEFAULT').split()
    old=set(inputs)-{'GATEWAY_SINK_SECRET','OAUTH_AUDIENCE','EXPORT_PAGE_SIZE_DEFAULT'}
    # Runtime credentials come from the immutable DATA input. The runner still
    # generates owned database/listen/metric values and the fixture's City URLs.
    generated={'APP_BASE_URL','DATABASE_URL','HTTP_ADDR','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD','MAIL_SMTP_ADDR','OIDC_ISSUER_URL','SAML_METADATA_URL'}
    for key in inputs:
        if key not in generated:
            if key not in original:raise ValueError('DATA runtime is missing '+key)
            manifest['runtime']['env_defaults'][key]=original[key]
    previous_seed='SysEval!Staff2026'
    clauses=[];current=None
    for line in (T/'R/work-order.md').read_text().splitlines():
        match=re.match(r'^\*\*(\d+\.\d+)\*\*',line)
        if match:current=match[1];clauses.append(current)
        match=re.match(r'^\*\*\(([a-z])\)\*\*',line)
        if match and current:clauses.append(current+'('+match[1]+')')
    entry_def='def evidence_entries: if type=="array" then . elif type=="object" then (if has("provisions") and has("evidence") then [.] else [.[]] end) else [] end; '
    for case in cases['cases']:
        for item in objects(case):
            request=item.get('request')
            if isinstance(request,dict) and isinstance(request.get('body'),str):request['body']=request['body'].replace(previous_seed,'{{generated.seed_staff_password}}')
            if item.get('id')=='delivery.seed-accounts-declared':
                item['id']='delivery.served-roots-declared';item['matcher']['predicate']='(.served_roots|type=="array" and sort==["city311","documentation","gateway"])'
                item['rule']='DATA 17.8: exactly the served boundary keys from DATA 8.3.'
                item['workorder_refs']=[{'task_id':'03_DATA-CUMULATIVE','provisions':['17.8','8.3']}]
            if item.get('id') in ('prod.notes.keys','delivery.notes-yaml-declaration'):
                item['matcher']['predicate']=item['matcher']['predicate'].replace('seed_accounts','served_roots')
            if item.get('id') in ('prod.notes.configuration-field','delivery.configuration-inputs','core.compose.inputs'):
                def replace_array(match):
                    value=json.loads(match[0])
                    return json.dumps(sorted(inputs)) if set(value)==old else match[0]
                item['matcher']['predicate']=re.sub(r'\[(?:"[^"\n]*"\s*,?\s*)+\]',replace_array,item['matcher']['predicate'])
            if item.get('id') in ('prod.notes.valid-provisions','delivery.provision-reference-membership'):
                item['matcher']['predicate']=re.sub(r'\["1\.1".*?\] as \$valid',json.dumps(sorted(clauses))+' as $valid',item['matcher']['predicate'])
            if item.get('id')=='prod.notes.evidence-nonempty':item['matcher']['predicate']='.parse_ok==true and (.document|'+entry_def+'(.provision_evidence|evidence_entries|length)>0)'
            if item.get('id')=='prod.notes.evidence-fields':item['matcher']['predicate']='.parse_ok==true and (.document|'+entry_def+'(.provision_evidence|evidence_entries) as $entries | ($entries|length)>0 and all($entries[];type=="object" and has("provisions") and has("evidence")))'
            if item.get('id')=='current-sys-sys-ops-delivery-notes.outcome':
                item['rule']='DATA 17: one exact seven-key YAML declaration, 22 active inputs, served boundary keys, real declaration fields and existing DATA provision references; commands are assessed separately.'
                item['workorder_refs']=[{'task_id':'03_DATA-CUMULATIVE','provisions':['17.'+str(i) for i in range(1,11)]}]
                item['scope_claims']={}
            if item.get('id')=='cov90-sys-bridge-profile-editable-fields.outcome':item['rule']='Editable profile fields persist; attempts to change noneditable fields leave the account unchanged. No unspecified rejection error code is required.'
    path.write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'declaration_inputs':len(inputs),'source':'runtime/compose.env','served_roots':['city311','gateway','documentation']}))

if __name__=='__main__':main()
