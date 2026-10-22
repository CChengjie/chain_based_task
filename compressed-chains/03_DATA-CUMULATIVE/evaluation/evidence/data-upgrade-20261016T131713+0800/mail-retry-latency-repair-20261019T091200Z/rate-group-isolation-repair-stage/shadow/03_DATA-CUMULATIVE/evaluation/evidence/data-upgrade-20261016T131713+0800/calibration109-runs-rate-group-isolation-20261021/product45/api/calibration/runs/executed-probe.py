#!/usr/bin/env python3
"""Observe inherited public vocabulary/help and SYS language selection.

Run before administration mutation cases. Expectations come only from the bound
FND work-order snapshot and supplied SYS translation catalogue, never the product.
"""
import argparse
from datetime import datetime
import hashlib
import http.cookiejar
from http.cookies import SimpleCookie
import json
from pathlib import Path
import re
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
sys.path.insert(0, str(Path(__file__).resolve().parent))
from secret_registry import install_http_observer
from data_http import DataOpener, success_version_resource

install_http_observer()

RUNTIME = Path(__file__).resolve().parent
TASK = RUNTIME.parents[1]


def load_spec():
    spec = (RUNTIME/'foundation/source-snapshots/C311-REF-FND/R/work-order.md').read_text()
    help_table = spec.split('**12.4**',1)[1].split('**12.5**',1)[0]
    help_keys = dict(re.findall(r'^\| `([^`]+)` \| `([^`]+)` \|',help_table,re.M))
    vocabulary_table = spec.split('**12.10**',1)[1].split('**12.11**',1)[0]
    vocabularies = {}
    for line in vocabulary_table.splitlines():
        if line.startswith('| `'):
            values = re.findall(r'`([^`]+)`',line)
            vocabularies[values[0]] = values[1:]
    if len(help_keys)!=8 or len(vocabularies)!=8:
        raise ValueError('bound FND public matrices must contain eight normative rows each')
    catalogue = json.loads((TASK/'annexes/translation-catalogue.json').read_text())
    return help_keys,vocabularies,catalogue


class Client:
    def __init__(self,base_url):
        self.base_url=base_url.rstrip('/')
        self.jar=http.cookiejar.CookieJar()
        self.opener=DataOpener(urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(self.jar)), self.base_url, self.jar)

    def request(self,path,method='GET',body=None,headers=None):
        raw=None if body is None else json.dumps(body).encode()
        request=urllib.request.Request(self.base_url+path,method=method,data=raw,
                                       headers={'Content-Type':'application/json',**(headers or {})})
        request.data_version_resource=success_version_resource(method, path)
        try:
            response=self.opener.open(request,timeout=10)
        except urllib.error.HTTPError as error:
            response=error
        with response:
            content=response.read()
            try:parsed=json.loads(content.decode("utf-8"))
            except (ValueError,UnicodeDecodeError):parsed=None
            return response.status,parsed,response.headers,hashlib.sha256(content).hexdigest()


def timestamp(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})',value):return False
    # Python 3.9 accepts only microseconds; RFC 3339 permits arbitrary fractional
    # precision. Truncate only the local parser input, never the observed value.
    parsed=re.sub(r'\.(\d+)',lambda m:'.'+(m.group(1)+'000000')[:6],value.upper()).replace('Z','+00:00')
    try:datetime.fromisoformat(parsed);return True
    except ValueError:return False


def language_cookie_state(client):
    # Compare the browser's resulting cookie, not the presence of a Set-Cookie
    # header: resending the same session preference leaves it unchanged.
    return sorted((cookie.domain, cookie.path, cookie.value, cookie.secure,
                   cookie.expires, cookie.discard,
                   tuple(sorted((key.lower(), str(value).lower()) for key, value in cookie._rest.items())))
                  for cookie in client.jar if cookie.name == 'city311_language')


def language_error(value, code):
    errors = value.get('errors')
    return (value.get('error') == 'VALIDATION_ERROR'
            and isinstance(value.get('message'), str) and bool(value['message'])
            and value.get('retryable') is False and isinstance(errors, list)
            and any(isinstance(item, dict) and item.get('field') == '/language'
                    and item.get('code') == code for item in errors))


class Matrix:
    def __init__(self,base_url,context):
        self.base_url,self.context=base_url,context
        self.help,self.vocab,self.catalogue=load_spec()
        self.client=Client(base_url)
        self.checks=[]

    def check(self,id,condition,expected,actual=None):
        self.checks.append({'id':id,'status':'PASS' if condition else 'FAIL','expected':expected,'actual':actual})

    def observe(self,id,client,path,expected=200,method='GET',body=None,headers=None):
        try:
            result=client.request(path,method,body,headers)
        except (urllib.error.URLError,OSError,TimeoutError) as error:
            self.check(id+'.transport',False,'HTTP response',type(error).__name__)
            return 0,{}, {},None
        status,value,response_headers,digest=result
        self.check(id+'.status',status==expected,expected,status)
        request_id=response_headers.get('X-Request-Id','')
        self.check(id+'.request-id',bool(request_id),'nonempty response correlation identifier',bool(request_id))
        self.check(id+'.json',isinstance(value,dict) and 'application/json' in response_headers.get('Content-Type','').lower(),'UTF-8 JSON object',{'body_sha256':digest,'content_type':response_headers.get('Content-Type')})
        return status,value if isinstance(value,dict) else {},response_headers,digest

    def public_matrix(self):
        for language in ('EN','ES','VI'):
            for key,context in self.help.items():
                prefix='help.'+key+'.'+language
                _,body,_,_=self.observe(prefix,self.client,'/api/v1/public/help/'+key+'?language='+language)
                translations=self.catalogue['help'][context]
                used=language if language in translations else 'EN'
                expected={'help_key':key,'context_key':context,'language':language,'content_language':used,'content':translations[used]}
                self.check(prefix+'.content',all(body.get(k)==v for k,v in expected.items()),expected,
                           {k:body.get(k) for k in expected})
                self.check(prefix+'.initial-version',type(body.get('version')) is int and body['version']==1,1,body.get('version'))
                self.check(prefix+'.timestamp',timestamp(body.get('updated_at')),'RFC3339 timestamp with offset',body.get('updated_at'))
            prefix='vocab.'+language
            _,body,_,_=self.observe(prefix,self.client,'/api/v1/public/vocabularies?language='+language)
            actual=body.get('vocabularies',{})
            if not isinstance(actual,dict):actual={}
            self.check(prefix+'.keys',set(actual)==set(self.vocab),'exact inherited eight public vocabularies',sorted(actual))
            self.check(prefix+'.language',body.get('language')==language,language,body.get('language'))
            for key,expected in self.vocab.items():
                items=actual.get(key)
                values=[item.get('value') if isinstance(item,dict) else None for item in items] if isinstance(items,list) else None
                self.check(prefix+'.'+key+'.values',values==expected,expected,values)
                fields=('value','label','label_language') if key=='service_request_status' else ('value',)
                self.check(prefix+'.'+key+'.fields',isinstance(items,list) and bool(items) and all(isinstance(item,dict) and all(field in item for field in fields) for item in items),'required vocabulary item fields',fields)
                if key=='service_request_status':
                    for value in expected:
                        matching=[item for item in items if isinstance(item,dict) and item.get('value')==value] if isinstance(items,list) else []
                        labels=self.catalogue['service_request_status'][value]
                        used=language if language in labels else 'EN'
                        self.check(prefix+'.status.'+value+'.label',len(matching)==1 and matching[0].get('label')==labels[used] and matching[0].get('label_language')==used,
                                   {'value':value,'label':labels[used],'label_language':used},matching)
        _,body,_,_=self.observe('help.unknown',self.client,'/api/v1/public/help/matrix-nonexistent',expected=404)
        self.check('help.unknown.error',body.get('error')=='NOT_FOUND' and isinstance(body.get('message'),str) and bool(body['message']) and body.get('retryable') is False,
                   'NOT_FOUND, nonempty message, retryable=false',body)

    def language(self):
        paths=['/api/v1/public/help/public_request_submission','/api/v1/public/vocabularies']
        def localized(id,client,query,language):
            for path in paths:
                suffix='help' if '/help/' in path else 'vocab'
                _,body,_,_=self.observe(id+'.'+suffix,client,path+query)
                self.check(id+'.'+suffix+'.selected',body.get('language')==language,language,body.get('language'))
        anonymous=Client(self.base_url)
        localized('language.default',anonymous,'','EN')
        localized('language.locale-ignored',anonymous,'?locale=VI','EN')
        localized('language.unsupported-query-default',anonymous,'?language=FR','EN')
        for language in ('EN','ES','VI'):
            _,body,headers,_=self.observe('preference.anonymous.'+language,anonymous,'/api/v1/preferences/language',method='PATCH',body={'language':language})
            self.check('preference.anonymous.'+language+'.body',body.get('language')==language,language,body.get('language'))
            cookie=SimpleCookie()
            for value in headers.get_all('Set-Cookie',[]) if hasattr(headers,'get_all') else []:cookie.load(value)
            item=cookie.get('city311_language')
            valid=item is not None and item.value==language and item['path']=='/' and bool(item['httponly']) and item['samesite'].lower()=='lax' and not item['expires'] and not item['max-age']
            self.check('preference.anonymous.'+language+'.cookie',valid,'session cookie; Path=/; HttpOnly; SameSite=Lax; no expiry',bool(valid))
            localized('language.cookie-'+language,anonymous,'',language)
        localized('language.query-beats-cookie',anonymous,'?language=ES','ES')
        localized('language.unsupported-query-cookie',anonymous,'?language=FR','VI')
        for value,code in (({},'REQUIRED'),({'language':'FR'},'INVALID_VALUE')):
            name='preference.invalid.'+code
            before_cookie=language_cookie_state(anonymous)
            _,body,headers,_=self.observe(name,anonymous,'/api/v1/preferences/language',expected=422,method='PATCH',body=value)
            self.check(name+'.no-cookie-write',language_cookie_state(anonymous)==before_cookie,
                       'invalid language leaves preference cookie value and attributes unchanged')
            self.check(name+'.validation',language_error(body,code),
                       {'error':'VALIDATION_ERROR','field':'/language','code':code},body)
            localized(name+'.cookie-preserved',anonymous,'','VI')
        actor=Client(self.base_url);identifier='matrix.'+secrets.token_hex(8);password='Matrix!9'+secrets.token_hex(16)
        self.observe('language.account.registration',actor,'/api/v1/accounts',expected=202,method='POST',body={'email':identifier+'@resident.example','login_identifier':identifier,'display_name':'Language Matrix','password':password})
        status,_,_,_=self.observe('language.account.login',actor,'/api/v1/session',method='POST',body={'login_identifier':identifier,'password':password})
        if status!=200:
            self.check('language.account.precondition',False,'independent constituent authenticated','login failed');return
        for language in ('EN','ES','VI'):
            self.observe('language.account.accepted.'+language,actor,'/api/v1/preferences/language',method='PATCH',body={'language':language})
            _,profile,_,_=self.observe('language.account.accepted-profile.'+language,actor,'/api/v1/account/profile')
            self.check('language.account.accepted.'+language+'.persisted',profile.get('preferred_language')==language,language,profile.get('preferred_language'))
        self.observe('language.account.patch',actor,'/api/v1/preferences/language',method='PATCH',body={'language':'ES'})
        _,profile,_,_=self.observe('language.account.profile',actor,'/api/v1/account/profile')
        self.check('language.account.persisted',profile.get('preferred_language')=='ES','ES',profile.get('preferred_language'))
        for cookie in list(actor.jar):
            if cookie.name=='city311_language':actor.jar.clear(cookie.domain,cookie.path,cookie.name)
        localized('language.account-without-cookie',actor,'','ES')
        localized('language.query-beats-account',actor,'?language=VI','VI')
        for path in paths:
            _,body,_,_=self.observe('language.cookie-beats-account.'+('help' if '/help/' in path else 'vocab'),actor,path,
                                   headers={'Cookie':'city311_language=VI; '+ '; '.join(c.name+'='+c.value for c in actor.jar if c.name=='city311_session')})
            self.check('language.cookie-beats-account.'+('help' if '/help/' in path else 'vocab')+'.selected',body.get('language')=='VI','VI',body.get('language'))
        for path in paths:
            suffix='help' if '/help/' in path else 'vocab'
            _,body,_,_=self.observe('language.query-beats-cookie-and-account.'+suffix,actor,path+'?language=EN',
                                   headers={'Cookie':'city311_language=VI; '+ '; '.join(c.name+'='+c.value for c in actor.jar if c.name=='city311_session')})
            self.check('language.query-beats-cookie-and-account.'+suffix+'.selected',body.get('language')=='EN','EN',body.get('language'))
        for has_cookie in (False,True):
            if has_cookie:
                self.observe('language.account.cookie-seed',actor,'/api/v1/preferences/language',method='PATCH',body={'language':'ES'})
            for value,code in (({},'REQUIRED'),({'language':'FR'},'INVALID_VALUE')):
                suffix=code+('.with-cookie' if has_cookie else '')
                before_cookie=language_cookie_state(actor)
                _,body,_,_=self.observe('language.account.invalid.'+suffix,actor,'/api/v1/preferences/language',expected=422,method='PATCH',body=value)
                self.check('language.account.invalid.'+suffix+'.validation',language_error(body,code),
                           {'error':'VALIDATION_ERROR','field':'/language','code':code},body)
                self.check('language.account.unchanged.'+suffix+'.cookie',language_cookie_state(actor)==before_cookie,
                           'invalid language leaves preference cookie value and attributes unchanged')
                _,profile,_,_=self.observe('language.account.unchanged.'+suffix,actor,'/api/v1/account/profile')
                self.check('language.account.unchanged.'+suffix+'.preference',profile.get('preferred_language')=='ES','ES',profile.get('preferred_language'))
        self.observe('permission.constituent-admin',actor,'/api/v1/admin/branding',expected=403)

    def correlation(self):
        client=Client(self.base_url)
        routes=[('/api/v1/public/vocabularies',200),('/api/v1/matrix-nonexistent',404),('/api/v1/account/profile',401)]
        for index,(path,expected) in enumerate(routes):
            for label,incoming in [('absent',None),('valid','Matrix_A.0-'),('boundary','A'*64),('invalid','invalid request id'),('too-long','A'*65)]:
                headers={} if incoming is None else {'X-Request-Id':incoming}
                _,body,response_headers,_=self.observe(f'correlation.{index}.{label}',client,path,expected=expected,headers=headers)
                received=response_headers.get('X-Request-Id','')
                valid=bool(received) and (received==incoming if label in ('valid','boundary') else received!=incoming)
                self.check(f'correlation.{index}.{label}.behavior',valid,'preserved valid input; replaced absent or invalid input',bool(valid))
                if expected>=400:
                    valid=all(field in body for field in ('error','message','retryable'))
                    if expected==404:
                        valid=valid and body.get('error')=='NOT_FOUND' and isinstance(body.get('message'),str) and bool(body['message']) and body.get('retryable') is False
                    self.check(f'error.{index}.{label}.shape',valid,
                               'inherited error/message/retryable fields; exact NOT_FOUND shape for unmatched route',body)

    def run(self):
        self.public_matrix();self.language();self.correlation()
        status='PASS' if all(item['status']=='PASS' for item in self.checks) else 'FAIL'
        return {'schema':'sys-semantic-matrix-v1','status':status,'checks':self.checks,
                'source_boundary':'bound FND public matrix and original SYS translation catalogue; run before mutations',
                'limitations':['SYS 19.4 internal vocabularies are not added to the inherited public vocabulary API.']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',required=True);parser.add_argument('--context-json',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:result=Matrix(args.base_url,json.loads(args.context_json.read_text())).run()
    except (OSError,ValueError,KeyError,TypeError) as error:result={'schema':'sys-semantic-matrix-v1','status':'INFRA_ERROR','checks':[],'error':type(error).__name__+': matrix source or probe unavailable'}
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    return 0 if result['status']=='PASS' else 20 if result['status']=='INFRA_ERROR' else 1

if __name__=='__main__':raise SystemExit(main())
