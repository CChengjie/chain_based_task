#!/usr/bin/env python3
"""Author DATA's three input matrices without changing coverage certification."""
import argparse
import json
from pathlib import Path

E = Path(__file__).resolve().parents[1]
VALID = {
    'GATEWAY_SINK_SECRET': [('32-ascii', 'S'*32), ('33-ascii', 'S'*33), ('32-unicode', '密'*32), ('33-unicode', '密'*33)],
    'OAUTH_AUDIENCE': [('one-character', 'x'), ('unicode', '城市'), ('uri', 'urn:city:records')],
    'EXPORT_PAGE_SIZE_DEFAULT': [('minimum', '1'), ('maximum', '100'), ('interior', '37')],
}
INVALID = {
    'GATEWAY_SINK_SECRET': [('missing', None), ('empty', ''), ('one-character', 'x'), ('31-ascii', 'S'*31), ('31-unicode', '密'*31)],
    'OAUTH_AUDIENCE': [('missing', None), ('empty', '')],
    'EXPORT_PAGE_SIZE_DEFAULT': [('missing', None), ('empty', ''), ('below', '0'), ('negative', '-1'), ('above', '101'), ('fractional', '1.5'), ('exponent', '1e1'), ('text', 'invalid-page-size'), ('overflow', '999999999999999999999999999999')],
}
CREDENTIALS = ['DATABASE_URL','POSTGRES_PASSWORD','SESSION_SECRET','SEED_STAFF_PASSWORD',
               'HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD','MAIL_SMTP_USERNAME','MAIL_SMTP_PASSWORD',
               'OIDC_CLIENT_SECRET','GATEWAY_SINK_SECRET']


def generate():
    cases, bindings = [], []
    def assertion(identifier, key, suffix, kind, matcher, rule):
        refs = [{'task_id':'03_DATA-CUMULATIVE','provisions':['3.1['+key+']','3.2','3.3','3.4','2.12']}]
        item = {'id':identifier,'type':kind,'contract':'exact','hard':False,
                'source':{'kind':'process' if kind=='process' else 'application_log'},
                'matcher':matcher,'rule':rule,'workorder_refs':refs}
        bindings.append({'assertion_id':identifier,'case_id':identifier.rsplit('.',1)[0], 'contract_id':'DATA-CONFIG-'+key.replace('_','-'),
                         'observable_id':'data-config-'+key.lower().replace('_','-')+'.'+suffix,
                         'scope':'delta','producer':'extend_data_configuration.py',
                         'basis':rule,'related_contract_ids':[], 'calibration':'unverified'})
        return item
    for key in VALID:
        for valid, rows in ((False,INVALID[key]),(True,VALID[key])):
            for label,value in rows:
                case_id='data-config-'+key.lower().replace('_','-')+'-'+('valid-' if valid else 'invalid-')+label
                rule='DATA 3.1['+key+']: '+label+' must '+('start its listener' if valid else 'exit before listening and emit exactly one safe config_invalid JSON diagnostic')+'.'
                steps=[{'op':'startup_variant','service':'application','environment':{key:value},
                        'expect_exit':'zero' if valid else 'nonzero','assertions':[]}]
                for suffix in (['syntax'] if valid else ['syntax','rejection']):
                    steps[0]['assertions'].append(assertion(case_id+'.'+suffix,key,suffix,'process',
                        {'exit':'zero' if valid else 'nonzero','listener':'open' if valid else 'closed'},rule))
                if not valid:
                    predicate='.level=="error" and .component=="bootstrap" and .event=="config_invalid" and .input=='+json.dumps(key)
                    secrets='['+','.join('env.'+name for name in CREDENTIALS)+']'
                    # The value is matched as a whole JSON scalar as well as
                    # within longer strings for sufficiently distinctive input.
                    extra=[] if value is None or value=='' else [value]
                    leak='([.. | scalars | tostring] + [.. | objects | keys[]]) as $values | ('+secrets+' + '+json.dumps(extra,ensure_ascii=False)+') | any(.[]; . as $secret | type=="string" and length>0 and any($values[]; if ($secret|length)>=8 then contains($secret) else .==$secret end))'
                    steps.append({'op':'log_json','service':'application','assertions':[
                        assertion(case_id+'.diagnostic',key,'diagnostic','json',{'predicate':predicate,'json_document_count':1},rule),
                        assertion(case_id+'.secrecy',key,'secrecy','json',{'predicate':leak,'expect':'absent'},rule)]})
                else:
                    steps.append({'op':'startup_variant','service':'application','environment':{},'expect_exit':'zero',
                                  'assertions':[assertion(case_id+'.restored',key,'syntax','process',{'exit':'zero','listener':'open'},'Restore the unchanged evaluator runtime after the valid independent input variation.')]})
                cases.append({'id':case_id,'stage':'data-configuration','scope':'current','applies_to':['candidate','B','ref'],'steps':steps})
    return {'schema':'data-configuration-cases-v1','cases':cases,'bindings':bindings}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    result=generate()
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    if args.apply:
        path=E/'config/cases.json'; document=json.loads(path.read_text())
        ids={c['id'] for c in result['cases']}
        document['cases']=[c for c in document['cases'] if c['id'] not in ids]+result['cases']
        path.write_text(json.dumps(document,ensure_ascii=False,indent=2)+'\n')
        path=E/'config/manifest.json'; document=json.loads(path.read_text())
        for key in ('case_order','current_cases'):
            document[key]=[cid for cid in document[key] if cid not in ids]+[c['id'] for c in result['cases']]
        document['contract_scope'].update({cid:'current' for cid in ids})
        path.write_text(json.dumps(document,ensure_ascii=False,indent=2)+'\n')
        path=E/'review/assertion-bindings.json'; document=json.loads(path.read_text())
        ids={b['assertion_id'] for b in result['bindings']}
        document['bindings']=[b for b in document['bindings'] if b['assertion_id'] not in ids]+result['bindings']
        path.write_text(json.dumps(document,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'cases':len(result['cases']),'assertions':len(result['bindings']),'applied':args.apply}))


if __name__=='__main__':
    main()
