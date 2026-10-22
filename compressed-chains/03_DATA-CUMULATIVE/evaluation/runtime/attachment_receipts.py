#!/usr/bin/env python3
"""Controlled observer for a candidate-declared attachment receipt read API.

Declarations contain only a same-origin path, a bounded HTTP method, JSON member
names, and denial status codes. Candidate commands and external URLs are never
executed. Unknown representations are probe gaps, not product failures.
"""
import argparse
import base64
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0,str(Path(__file__).resolve().parent/'foundation/sys-body'))
from evaluate import Client, AliasHTTPHandler
from data_http import DataOpener

TTL=3600
FIELDS={'id','filename','media_type','size','expires_at'}


class ProbeError(RuntimeError):
    pass


def require(condition,message):
    if not condition:raise AssertionError(message)


def load_capability(candidate):
    if not candidate:raise ProbeError('candidate directory required for capability declaration')
    root=Path(candidate).resolve();path=root/'API-CAPABILITIES.json'
    if not path.is_file() or not path.resolve().is_relative_to(root) or path.stat().st_size>65536:
        raise ProbeError('attachment receipt capability declaration unavailable or outside candidate')
    try:declaration=json.loads(path.read_text())
    except (ValueError,UnicodeDecodeError) as error:raise ProbeError('capability declaration is not valid JSON') from error
    if not isinstance(declaration,dict) or declaration.get('schema')!='city311-api-capabilities-v1':
        raise ProbeError('unsupported capability declaration schema')
    capability=declaration.get('attachment_receipt_resolution')
    if not isinstance(capability,dict) or set(capability)!={'method','path','request_field','response_fields','errors'}:
        raise ProbeError('unsupported attachment receipt capability fields')
    path_value=capability['path']
    if capability['method'] not in ('POST','GET') or not isinstance(path_value,str) or not re.fullmatch(r'/[A-Za-z0-9_/-]+',path_value) or path_value.startswith('//'):
        raise ProbeError('receipt operation must use a fixed same-origin path and supported method')
    fields=capability['response_fields'];member=re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,63}')
    if not isinstance(capability['request_field'],str) or not member.fullmatch(capability['request_field']):
        raise ProbeError('unsupported receipt request field')
    if not isinstance(fields,dict) or set(fields)!=FIELDS or any(not isinstance(value,str) or not member.fullmatch(value) for value in fields.values()) or len(set(fields.values()))!=len(fields):
        raise ProbeError('unsupported or ambiguous receipt response projection')
    errors=capability['errors']
    if not isinstance(errors,dict) or set(errors)!={'unknown','expired','session_required','forbidden'} or errors.get('session_required')!=401 or errors.get('forbidden')!=403 or any(type(errors.get(key)) is not int or errors[key] not in (400,401,403,404,410,422) for key in ('unknown','expired')):
        raise ProbeError('unsupported receipt denial outcomes')
    return capability,hashlib.sha256((root/'API-CAPABILITIES.json').read_bytes()).hexdigest()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None


def request(client,method,path,body=None,headers=None):
    # Reuse only the selected product's cookie jar, with redirect following off.
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),AliasHTTPHandler(),
        urllib.request.HTTPCookieProcessor(client.jar),NoRedirect())
    if isinstance(body,dict):
        body=json.dumps(body).encode();headers={'Content-Type':'application/json',**(headers or {})}
    opener=DataOpener(opener,client.url,client.jar)
    operation=urllib.request.Request(client.url+path,data=body,headers=headers or {},method=method)
    try:response=opener.open(operation,timeout=15)
    except urllib.error.HTTPError as error:response=error
    with response:
        raw=response.read()
        try:value=json.loads(raw)
        except (ValueError,UnicodeDecodeError):value=None
        return response.status,value


def actor(base,purpose):
    client=Client(base);identifier='receipt.'+purpose+'.'+secrets.token_hex(8);password='Receipt!9'+secrets.token_hex(16)
    status,_=request(client,'POST','/api/v1/accounts',{'login_identifier':identifier,'email':identifier+'@resident.example','display_name':'Receipt probe','password':password})
    require(status==202,'receipt prerequisite: independent account registration failed')
    status,projection=request(client,'POST','/api/v1/session',{'login_identifier':identifier,'password':password})
    require(status==200 and isinstance(projection,dict) and bool(projection.get('actor_id')),'receipt prerequisite: independent account sign-in failed')
    return client,identifier,password


def relogin(client,identifier,password):
    status,body=request(client,'POST','/api/v1/session',{'login_identifier':identifier,'password':password})
    require(status==200 and isinstance(body,dict) and bool(body.get('actor_id')),'receipt owner could not reauthenticate')


def stage(client,purpose):
    boundary='receipt-'+secrets.token_hex(12);filename=purpose+'-'+secrets.token_hex(8)+'.txt'
    content=('Receipt observation '+secrets.token_hex(16)).encode()
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: text/plain\r\n\r\n'.encode()+content+f'\r\n--{boundary}--\r\n'.encode())
    before=time.monotonic()
    status,value=request(client,'POST','/api/v1/portal/attachments',body,{'Content-Type':'multipart/form-data; boundary='+boundary})
    after=time.monotonic()
    require(status==201 and isinstance(value,dict),'attachment staging prerequisite failed')
    require(all(key in value for key in ('attachment_token','attachment_id','filename','media_type','size','expires_at')),'attachment staging omitted required fields')
    require(isinstance(value['attachment_token'],str) and bool(value['attachment_token']),'attachment receipt is not an opaque non-empty string')
    require(value['filename']==filename and value['media_type']=='text/plain' and value['size']==len(content),'attachment staging metadata differs from submitted file')
    return {'before':before,'after':after,'token':value['attachment_token'],
            'content_sentinels':[content.decode('utf-8'),base64.b64encode(content).decode('ascii')],
            'metadata':{'id':value['attachment_id'],'filename':filename,'media_type':'text/plain','size':len(content),'expires_at':value['expires_at']}}


def instant(value):
    if not isinstance(value,str):raise ProbeError('receipt expiry representation requires a timestamp adapter')
    try:
        parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
        if parsed.tzinfo is None:raise ValueError('no explicit offset')
        return parsed.timestamp()
    except ValueError as error:raise ProbeError('receipt expiry representation requires a timestamp adapter') from error


def json_strings(value):
    if isinstance(value,str):
        yield value
    elif isinstance(value,dict):
        for key,child in value.items():
            yield key
            yield from json_strings(child)
    elif isinstance(value,list):
        for child in value:yield from json_strings(child)


def no_private_data(body,issued):
    values=list(json_strings(body))
    sentinels=[issued['token'],*issued.get('content_sentinels',[])]
    require(not any(secret and secret in value for secret in sentinels for value in values),
            'receipt response exposed its token or file body')


class ReceiptProbe:
    def __init__(self,base,context):
        self.base=base;self.capability,self.declaration_sha256=load_capability(context.get('candidate'))

    def resolve(self,client,token):
        cap=self.capability
        return request(client,cap['method'],cap['path'],{cap['request_field']:token})

    def accepted(self,client,issued):
        status,body=self.resolve(client,issued['token'])
        require(200<=status<300 and isinstance(body,dict),'live receipt was rejected')
        fields=self.capability['response_fields']
        if not all(name in body for name in fields.values()):raise ProbeError('receipt response cannot be interpreted by declared projection')
        observed={key:body[name] for key,name in fields.items()};expected=issued['metadata']
        require(all(observed[key]==expected[key] for key in FIELDS-{'expires_at'}),'receipt resolved to different attachment metadata')
        require(instant(observed['expires_at'])==instant(expected['expires_at']),'receipt expiry changed during resolution')
        no_private_data(body,issued)
        return {'resolved':True}

    def denied(self,client,issued,reason):
        status,body=self.resolve(client,issued['token'])
        require(status==self.capability['errors'][reason],'receipt denial does not match declared outcome')
        no_private_data(body,issued)
        metadata=issued.get('metadata',{})
        # ID and the evaluator-generated random filename bind a denial to this
        # actual attachment. A generic size/type value or ordinary error key
        # alone cannot establish disclosure of an issued attachment's metadata.
        values=list(json_strings(body))
        for key in ('id','filename'):
            bound=metadata.get(key)
            if isinstance(bound,str) and bound:
                require(not any(value==bound or (len(bound)>=12 and bound in value) for value in values),
                        'denied receipt exposed issued attachment metadata')
        if isinstance(body,dict) and 'expires_at' in metadata:
            expiry=body.get(self.capability['response_fields']['expires_at'])
            try:disclosed=instant(expiry)==instant(metadata['expires_at'])
            except ProbeError:disclosed=False
            require(not disclosed,'denied receipt exposed issued attachment expiry')
        return {'rejected':True}


def quick(base,context,restart):
    checks=[];probe=None
    def check(name,action):
        try:action();checks.append({'id':name,'status':'PASS'})
        except AssertionError as error:checks.append({'id':name,'status':'FAIL','reason':str(error)})
    try:
        probe=ReceiptProbe(base,context);anonymous=Client(base)
        owner,owner_id,password=actor(base,'owner');other,_,_=actor(base,'other')
        anon=stage(anonymous,'anonymous');owned=stage(owner,'owner')
        actions=(('anonymous.bearer',lambda:probe.accepted(anonymous,anon)),
                 ('anonymous.authenticated-bearer',lambda:probe.accepted(other,anon)),
                 ('owner.same-account',lambda:probe.accepted(owner,owned)),
                 ('owner.no-session',lambda:probe.denied(anonymous,owned,'session_required')),
                 ('owner.other-account',lambda:probe.denied(other,owned,'forbidden')),
                 ('unknown',lambda:probe.denied(anonymous,{'token':secrets.token_hex(32)},'unknown')))
        for name,action in actions:check(name,action)
        restart(context,base);relogin(owner,owner_id,password)
        for name,action in actions:check('after-restart.'+name,action)
        status='PASS' if all(item['status']=='PASS' for item in checks) else 'FAIL'
    except AssertionError as error:
        checks.append({'id':'setup','status':'FAIL','reason':str(error)});status='FAIL'
    except (RuntimeError,subprocess.SubprocessError,OSError,ValueError,KeyError) as error:
        checks.append({'id':'probe','status':'INFRA_ERROR','reason':type(error).__name__+'; receipt observation incomplete'});status='INFRA_ERROR'
    return {'schema':'sys-attachment-receipts-v1','status':status,'checks':checks,
            'declaration_sha256':probe.declaration_sha256 if probe else None,
            'coverage_gaps':[{'provision':'17.9','reason':'Quick module does not observe real one-hour expiry; long-horizon evidence is required.'}],
            'adapter_boundary':'Same product origin, declared GET/POST with one JSON field, top-level metadata mapping and bounded denial codes; no redirects or candidate commands. Denial metadata disclosure binds to issued ID, random filename or declared expiry; generic size/type values alone are not identifying evidence.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--base-url',required=True)
    parser.add_argument('--context',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();from long_horizon import restart_application
    result=quick(args.base_url,json.loads(args.context.read_text()),restart_application)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    return 0 if result['status']=='PASS' else 20 if result['status']=='INFRA_ERROR' else 1


if __name__=='__main__':raise SystemExit(main())
