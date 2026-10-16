#!/usr/bin/env python3
"""Fixed public-API and City SMTP observations; no candidate schema is assumed."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE/'foundation/sys-body'))
from evaluate import Client
from external_cases import account,staff,request,messages,wait_messages,full_message,token_from_mail
from service_cases import _SanitizedHTML
from long_horizon import fixed_compose,restart_application

IMAGE='city311-sys02-mail-probe'
ALLOWED_TAGS={'p','br','strong','em','ul','ol','li','a','table','thead','tbody','tr','th','td'}
ALLOWED_ATTRIBUTES={'href','title','colspan','rowspan'}
class SanitizedHTML(_SanitizedHTML):
    def __init__(self):super().__init__();self.tags=set();self.attributes=set()
    def handle_starttag(self,tag,attributes):
        super().handle_starttag(tag,attributes);self.tags.add(tag);self.attributes.update(name for name,value in attributes)

CATALOGUE=json.loads((HERE.parent.parent/'annexes/translation-catalogue.json').read_text())['mail']
CERTS=HERE.parent.parent/'runtime/mail/certs'
class ProbeError(RuntimeError):pass

def command(args,context,timeout=60):
    result=subprocess.run(args,env={**os.environ,**context.get('env',{})},capture_output=True,text=True,timeout=timeout)
    if result.returncode:raise ProbeError('controlled Docker command failed: '+args[1])
    return result.stdout.strip()

def city_prefix(context):
    prefix=context.get('services_compose',[])
    if not isinstance(prefix,list) or len(prefix)!=8 or prefix[:3]!=['docker','compose','--project-name'] or not re.fullmatch(r'c311-eval-[A-Za-z0-9_-]+-city',prefix[3]) or prefix[4]!='--env-file' or prefix[6] not in ('-f','--file'):
        raise ProbeError('fixed owned City Compose prefix is required')
    if not Path(prefix[5]).is_file() or not Path(prefix[7]).is_file():raise ProbeError('City configuration is missing')
    return prefix

def observed_json(url,body=None):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(url,data=data,headers={'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=5) as response:return json.loads(response.read())

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def delivery_projection(body,headers=None,complete=False):
    """Adapt two common public representations; unsupported shapes are probe gaps.

    Section 16 fixes delivery semantics, not these JSON member names. This
    adapter never guesses a candidate table or executes a candidate command.
    """
    if not isinstance(body,dict):raise ProbeError('delivery JSON representation unavailable')
    aliases={'delivery_id':('delivery_id','id'),'delivery_key':('delivery_key','key'),
             'delivery_state':('delivery_state','state'),'attempts':('attempts','attempt_count'),
             'terminal_outcome':('terminal_outcome','outcome'),'recipients':('recipients','to')}
    result={}
    for canonical,names in aliases.items():
        values=[body[name] for name in names if name in body]
        if values and any(value!=values[0] for value in values):raise ProbeError('ambiguous public delivery fields')
        if values:result[canonical]=values[0]
    if not result.get('delivery_id') and headers:
        location=headers.get('Location','')
        found=re.fullmatch(r'(?:https?://[^/]+)?/api/v1/staff/mail/([^/?#]+)',location)
        if found:result['delivery_id']=found.group(1)
    required={'delivery_key','delivery_state','attempts','recipients'} if complete else {'delivery_id','delivery_key'}
    if not required<=result.keys():raise ProbeError('unsupported public delivery representation')
    return result

def timing(events):
    failures=[]
    for event in events:
        replies=[reply['at'] for reply in event['replies'] if reply['code'] in (421,451)]
        failures.append(replies[-1] if replies else None)
    delays=[events[i+1]['started']-failures[i] for i in range(len(events)-1) if failures[i] is not None]
    # Allow host scheduling/network overhead, never an early retry. The 50 ms
    # lower allowance is measurement tolerance, not a shortened product clock.
    return delays,len(events)==3 and len(delays)==2 and .95<=delays[0]<=2.25 and 4.95<=delays[1]<=6.25

class ProtocolObserver:
    """DNAT only the owned application namespace's exact City SMTP destination."""
    def __init__(self,context):
        self.context=context;self.app_prefix=fixed_compose(context);self.city=city_prefix(context)
        self.name=self.app_prefix[3]+'-smtp-observer-'+secrets.token_hex(4)
        self.rule=None;self.container=None;self.url=None;self.started=False
    def firewall(self,operation):
        return command(['docker','run','--rm','--network','container:'+self.container,'--cap-drop','ALL','--cap-add','NET_ADMIN','--entrypoint','iptables',IMAGE,'-w','5','-t','nat',operation,'OUTPUT',*self.rule],self.context,30)
    def start(self):
        self.container=command(self.app_prefix+['ps','-q','application'],self.context)
        info=json.loads(command(['docker','inspect',self.container],self.context))[0]
        if info['Config'].get('Labels',{}).get('com.docker.compose.project')!=self.app_prefix[3]:raise ProbeError('application ownership mismatch')
        mail=command(self.city+['ps','-q','mail'],self.context)
        mail_info=json.loads(command(['docker','inspect',mail],self.context))[0]
        if mail_info['Config'].get('Labels',{}).get('com.docker.compose.project')!=self.city[3]:raise ProbeError('mail fixture ownership mismatch')
        networks=set(info['NetworkSettings']['Networks']) & set(mail_info['NetworkSettings']['Networks'])
        if len(networks)!=1:raise ProbeError('ambiguous shared City network')
        network=networks.pop();source=mail_info['NetworkSettings']['Networks'][network]['IPAddress']
        address=self.context['env']['MAIL_SMTP_ADDR']
        if address!='mail.city.example:1025' or not source:raise ProbeError('SMTP injection supports supplied IPv4 City service only')
        envfile=Path(self.context['private_root'])/'mail-observer.env'
        envfile.write_text('\n'.join(key+'='+self.context['env'][key] for key in ('MAIL_SMTP_USERNAME','MAIL_SMTP_PASSWORD'))+'\n');envfile.chmod(0o600)
        try:
            command(['docker','run','-d','--name',self.name,'--network',network,'--cap-drop','ALL','--read-only','--pids-limit','64','--memory','128m','--cpus','1','--env-file',str(envfile),'--mount','type=bind,src='+str(CERTS)+',dst=/certs,readonly','-p','127.0.0.1::8025',IMAGE],self.context)
            self.started=True
        finally:envfile.unlink()
        observer=json.loads(command(['docker','inspect',self.name],self.context))[0]
        target=observer['NetworkSettings']['Networks'][network]['IPAddress']
        port=observer['NetworkSettings']['Ports']['8025/tcp'][0]['HostPort'];self.url='http://127.0.0.1:'+port
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            try:observed_json(self.url+'/events');break
            except (OSError,urllib.error.URLError):time.sleep(.1)
        else:raise ProbeError('SMTP observer did not become ready')
        self.rule=['-p','tcp','-d',source,'--dport','1025','-m','comment','--comment',self.name,'-j','DNAT','--to-destination',target+':1025']
        self.firewall('-I')
        # Close pre-existing pooled SMTP sockets without replacing the City
        # container or its stored messages. Subsequent connections are observed.
        try:command(self.city+['stop','mail'],self.context,45)
        finally:command(self.city+['start','mail'],self.context,45)
    def mode(self,code,recipient):
        self.recipient_sha256=hashlib.sha256(recipient.lower().encode()).hexdigest()
        observed_json(self.url+'/mode',{'code':code})
    def events(self):
        return [event for event in observed_json(self.url+'/events')['events'] if self.recipient_sha256 in event.get('recipient_sha256',[])]
    def close(self):
        errors=[]
        if self.rule:
            try:self.firewall('-D');self.rule=None
            except (ProbeError,subprocess.SubprocessError,OSError):errors.append('application DNAT rule removal failed')
        if self.started:
            try:command(['docker','rm','-f',self.name],self.context);self.started=False
            except (ProbeError,subprocess.SubprocessError,OSError):errors.append('SMTP observer removal failed')
        if errors:raise ProbeError('; '.join(errors))

class MailProbe:
    def __init__(self,base,context):
        self.base=base;self.context={**context,'client':Client(base)};self.checks=[];self.started=time.monotonic()
        self.known_secrets=[value for key,value in context.get('env',{}).items() if any(word in key for word in ('PASSWORD','SECRET')) and isinstance(value,str) and value]
    def check(self,name,condition,actual=None):
        self.checks.append({'id':name,'status':'PASS' if condition else 'FAIL','actual':actual if actual is not None else bool(condition)})
    def require(self,condition,reason):
        if not condition:raise AssertionError(reason)
    def group(self,name,action):
        print('[sys-mail] '+name+': running',file=sys.stderr,flush=True)
        try:action()
        except AssertionError as error:self.checks.append({'id':name+'.precondition','status':'FAIL','actual':str(error)})
        except (ProbeError,OSError,ValueError,KeyError,subprocess.SubprocessError,urllib.error.URLError) as error:self.checks.append({'id':name+'.probe','status':'INFRA_ERROR','actual':type(error).__name__+'; observation unavailable'})
        print('[sys-mail] '+name+': completed; '+str(len(self.checks))+' checks',file=sys.stderr,flush=True)
    def settled(self,client,delivery_id,timeout=30):
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            status,body,_=client.request('GET','/api/v1/staff/mail/'+delivery_id)
            self.require(status==200 and isinstance(body,dict),'delivery record is not readable')
            body=delivery_projection(body,complete=True)
            if body.get('delivery_state') in ('ACCEPTED','FAILED'):return body
            self.require(body.get('delivery_state')=='PENDING','delivery state is outside the required set')
            time.sleep(.15)
        raise AssertionError('delivery did not reach a terminal outcome within 30 seconds')
    def send(self,client,payload,key=None):
        response=request(client,'POST','/api/v1/staff/mail',payload,{'Idempotency-Key':key or secrets.token_hex(16)})
        self.require(200<=response[0]<300,'mail send did not succeed')
        return delivery_projection(response[1],response[2])
    def notifications(self):
        for language in ('EN','ES','VI'):
            def scenario(language=language):
                client,identifier,email,password=account(self.context,'mail'+language.lower())
                self.known_secrets.append(password)
                status,_,_=client.request('PATCH','/api/v1/account/profile',{'preferred_language':language})
                self.require(status==200,'account language could not be set')
                self.require(client.request('POST','/api/v1/auth/password-reset/request',{'email':email})[0]==202,'password reset was not accepted')
                reset=wait_messages(self.context,email,1)
                self.require(len(reset)==1,'reset request produced multiple messages')
                token=token_from_mail(self.context,reset[0]);self.known_secrets.append(token)
                self.notification(language,'account.password_reset.request',full_message(self.context,reset[0]),allow_token=token)
                changed='Mail-Reset-'+secrets.token_hex(16)+'!';self.known_secrets.append(changed)
                self.require(client.request('POST','/api/v1/auth/password-reset/confirm',{'token':token,'new_password':changed})[0]==200,'password reset failed')
                completed=wait_messages(self.context,email,2)
                new=[item for item in completed if item['ID'] not in {item['ID'] for item in reset}]
                self.require(len(new)==1,'reset completion did not create one distinct notification')
                self.notification(language,'account.password_reset.completed',full_message(self.context,new[0]))
                self.require(client.request('POST','/api/v1/session',{'login_identifier':identifier,'password':changed})[0]==200,'account cannot sign in after reset')
                self.require(client.request('POST','/api/v1/account/login-identifier',{'login_identifier':identifier+'.changed','current_password':changed})[0]==200,'login identifier change failed')
                messages_after=wait_messages(self.context,email,3)
                new=[item for item in messages_after if item['ID'] not in {item['ID'] for item in completed}]
                self.require(len(new)==1,'identifier change did not create one distinct notification')
                self.notification(language,'account.login_identifier.changed',full_message(self.context,new[0]))
            self.group('notification.'+language,scenario)
    def notification(self,language,key,message,allow_token=None):
        prefix='notification.'+language+'.'+key;expected=CATALOGUE[key].get(language,CATALOGUE[key]['EN'])
        subject=message.get('Subject','');body=message.get('Text','');whole=json.dumps(message,ensure_ascii=False)
        self.check(prefix+'.subject',subject==expected['subject'],{'sha256':digest(subject)})
        # Only the reset message may append its required variable reset link.
        if allow_token:
            text=re.sub(r'https?://[^\s]+','',body).strip()
            content_ok=text==expected['body']
        else:content_ok=body.strip()==expected['body']
        self.check(prefix+'.body',content_ok,{'sha256':digest(body)})
        self.check(prefix+'.sender',message.get('From',{}).get('Address')==self.context['env']['MAIL_SENDER'])
        forbidden=[secret for secret in self.known_secrets if secret!=allow_token]
        clean=dict(message)
        if allow_token:
            for field in ('Text','HTML'):
                clean[field]=re.sub(r'https?://[^\s<>"\']+',lambda match:'' if allow_token in match.group(0) else match.group(0),clean.get(field,'') or '')
        self.check(prefix+'.known-secrets-excluded',not any(secret in whole for secret in forbidden) and (not allow_token or allow_token not in json.dumps(clean,ensure_ascii=False)))
    def normal(self):
        client=staff(self.context);email='mail-probe.'+secrets.token_hex(8)+'@resident.example'
        payload={'recipients':[email],'subject':'Probe '+secrets.token_hex(5),'text_body':'Public API mail probe','html_body':'<p title="retained">Text<script>retain-script-text</script><img src="bad"><br><strong>Bold</strong><em>Emphasis</em><a href="https://city.example" onclick="bad">link</a></p><ul><li>One</li></ul><ol><li>Two</li></ol><table><thead><tr><th colspan="2">head</th></tr></thead><tbody><tr><td rowspan="2">cell</td></tr></tbody></table><div>retain-div-text</div>'}
        status,preview,_=client.request('POST','/api/v1/staff/mail/preview',payload)
        self.require(status==200 and isinstance(preview,dict),'preview is unavailable')
        self.check('preview.schema',{'subject','sender','recipients','text_body','html_body','template_key'}<=preview.keys())
        self.check('preview.template-null',preview.get('template_key') is None)
        parser=SanitizedHTML()
        try:parser.feed(preview.get('html_body',''));sanitized=True
        except AssertionError:sanitized=False
        self.check('preview.sanitized',sanitized and parser.tags==ALLOWED_TAGS and parser.attributes==ALLOWED_ATTRIBUTES and all(value in preview.get('html_body','') for value in ('retain-script-text','retain-div-text','Text','Bold','Emphasis','link','One','Two','head','cell')))
        time.sleep(1)
        self.check('preview.no-message',len(messages(self.context,email))==0)
        no_html=dict(payload);no_html.pop('html_body')
        status,body,_=client.request('POST','/api/v1/staff/mail/preview',no_html)
        self.check('preview.absent-html-null',status==200 and body.get('html_body') is None)
        missing=client.request('POST','/api/v1/staff/mail',payload)
        self.check('send.idempotency-required',missing[0]==422 and missing[1].get('error')=='VALIDATION_ERROR')
        key=secrets.token_hex(16);sent=self.send(client,payload,key);received=full_message(self.context,wait_messages(self.context,email,1)[0])
        self.check('smtp.subject',received.get('Subject')==payload['subject'])
        self.check('smtp.text',received.get('Text','').strip()==payload['text_body'])
        self.check('smtp.sender',received.get('From',{}).get('Address')==self.context['env']['MAIL_SENDER'])
        self.check('smtp.sanitized-html',received.get('HTML','').strip()==preview.get('html_body','').strip())
        delivery=self.settled(client,sent['delivery_id'])
        self.check('delivery.accepted',delivery.get('delivery_state')=='ACCEPTED')
        self.check('delivery.one-attempt',delivery.get('attempts')==1)
        self.check('delivery.shape',delivery.get('delivery_key')==sent['delivery_key'] and delivery.get('recipients')==payload['recipients'] and bool(delivery.get('terminal_outcome')))
        replay=self.send(client,payload,key)
        self.check('idempotency.same-result',replay.get('delivery_key')==sent['delivery_key'] and replay.get('delivery_id')==sent['delivery_id'])
        changed=request(client,'POST','/api/v1/staff/mail',{**payload,'text_body':'changed'},{'Idempotency-Key':key})
        self.check('idempotency.changed-content-conflict',changed[0]==409 and changed[1].get('error')=='IDEMPOTENCY_CONFLICT')
        other=Client(self.base);self.require(other.request('POST','/api/v1/session',{'login_identifier':'streets.agent','password':self.context['env']['SEED_STAFF_PASSWORD']})[0]==200,'second staff account is unavailable')
        changed=request(other,'POST','/api/v1/staff/mail',payload,{'Idempotency-Key':key})
        self.check('idempotency.other-actor-conflict',changed[0]==409 and changed[1].get('error')=='IDEMPOTENCY_CONFLICT')
        restart_application(self.context,self.base)
        client=staff(self.context);after=self.settled(client,sent['delivery_id'])
        self.check('persistence.accepted-record',all(after.get(k)==delivery.get(k) for k in ('delivery_key','recipients','delivery_state','attempts','terminal_outcome')))
        replay=self.send(client,payload,key)
        self.check('persistence.idempotency',replay.get('delivery_id')==sent['delivery_id'] and replay.get('delivery_key')==sent['delivery_key'])
        time.sleep(7)
        self.check('idempotency.one-message-after-restart',len(messages(self.context,email))==1)
    def scope(self):
        actors={}
        for label,identifier in (('owner','streets.agent'),('supervisor','streets.supervisor'),('manager','publicworks.manager'),('admin','platform.admin'),('outside','sanitation.agent')):
            client=Client(self.base)
            self.require(client.request('POST','/api/v1/session',{'login_identifier':identifier,'password':self.context['env']['SEED_STAFF_PASSWORD']})[0]==200,'seed staff sign-in is unavailable for scope observation')
            actors[label]=client
        recipient='scope.'+secrets.token_hex(8)+'@resident.example'
        sent=self.send(actors['owner'],{'recipients':[recipient],'subject':'Scoped delivery','text_body':'Delivery scope observation'})
        for label,client in actors.items():
            status,body,headers=client.request('GET','/api/v1/staff/mail/'+sent['delivery_id'])
            if label=='outside':
                self.check('scope.outside-denied',status==403 and isinstance(body,dict) and body.get('error')=='FORBIDDEN')
            else:
                projected=delivery_projection(body,headers,complete=True) if status==200 else {}
                self.check('scope.'+label+'-read',status==200 and projected.get('delivery_key')==sent['delivery_key'] and projected.get('recipients')==[recipient])
    def protocols(self):
        observer=ProtocolObserver(self.context)
        try:
            observer.start();client=staff(self.context)
            for code in (250,421,451,550,553):
                prefix='protocol.'+str(code)
                payload={'recipients':['protocol.'+secrets.token_hex(5)+'@resident.example'],'subject':'Protocol probe','text_body':'Controlled SMTP outcome'}
                observer.mode(code,payload['recipients'][0])
                sent=self.send(client,payload);delivery=self.settled(client,sent['delivery_id'])
                time.sleep(.2);events=observer.events()
                self.check(prefix+'.observed',bool(events) and all(any(reply['code']==code for reply in event['replies']) for event in events))
                if code==250:
                    self.check(prefix+'.starttls-auth',len(events)==1 and events[0]['tls'] and events[0]['authenticated'] and events[0]['accepted'])
                    self.check(prefix+'.accepted',delivery.get('delivery_state')=='ACCEPTED' and delivery.get('attempts')==1)
                elif code in (421,451):
                    delays,valid=timing(events)
                    self.check(prefix+'.retry-times',valid,{'intervals_seconds':[round(v,3) for v in delays],'attempts':len(events),'tolerance_seconds':{'early':.05,'late':1.25}})
                    self.check(prefix+'.exhausted',delivery.get('delivery_state')=='FAILED' and delivery.get('attempts')==3 and bool(delivery.get('terminal_outcome')))
                else:self.check(prefix+'.terminal',len(events)==1 and delivery.get('delivery_state')=='FAILED' and delivery.get('attempts')==1 and bool(delivery.get('terminal_outcome')))
                time.sleep(1)
                self.check(prefix+'.stopped',len(observer.events())==len(events))
        finally:
            try:observer.close();self.check('protocol.cleanup',True)
            except (ProbeError,OSError,subprocess.SubprocessError):self.checks.append({'id':'protocol.cleanup','status':'INFRA_ERROR','actual':'observer or exact DNAT rule could not be removed'})
    def outage(self):
        city=city_prefix(self.context);client=staff(self.context);email='outage.'+secrets.token_hex(8)+'@resident.example'
        payload={'recipients':[email],'subject':'Outage record','text_body':'Persist the failed outcome'}
        try:
            command(city+['stop','mail'],self.context,45)
            sent=self.send(client,payload);failed=self.settled(client,sent['delivery_id'])
            self.check('outage.recorded',failed.get('delivery_state')=='FAILED' and failed.get('attempts')==3 and bool(failed.get('terminal_outcome')))
            self.check('outage.healthy',Client(self.base).request('GET','/healthz')[0]==200)
        finally:command(city+['start','mail'],self.context,45)
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            try:messages(self.context,email);break
            except (OSError,urllib.error.URLError):time.sleep(.2)
        restart_application(self.context,self.base);client=staff(self.context);retained=self.settled(client,sent['delivery_id'])
        self.check('outage.failed-record-after-restart',all(retained.get(k)==failed.get(k) for k in ('delivery_key','recipients','delivery_state','attempts','terminal_outcome')))
        fresh=self.send(client,payload);delivery=self.settled(client,fresh['delivery_id']);received=wait_messages(self.context,email,1)
        self.check('outage.new-key-attempted',fresh['delivery_id']!=sent['delivery_id'] and delivery.get('delivery_state')=='ACCEPTED' and len(received)==1)
    def run(self):
        self.notifications()
        for name,action in (('normal',self.normal),('scope',self.scope),('protocol',self.protocols),('outage',self.outage)):self.group(name,action)
        states={item['status'] for item in self.checks}
        return {'schema':'sys-mail-probe-v1','status':'INFRA_ERROR' if 'INFRA_ERROR' in states else 'FAIL' if 'FAIL' in states else 'PASS','checks':self.checks,'elapsed_seconds':round(time.monotonic()-self.started,3),'coverage_gaps':[{'provision':'16.12','reason':'All supplied security templates contain all three languages; no specified API permits deleting a translation to observe missing-template fallback.'},{'provision':'16.13','reason':'Externally known input credentials/reset tokens are checked; unknown stored password hashes cannot be enumerated by this public-API probe.'},{'provision':'16.26','reason':'SMTP acceptance followed by database commit failure/crash is not injected; this probe does not prove distributed exactly-once delivery.'}],'observation_boundary':'Public HTTP plus actual City Mailpit; protocol faults DNAT only the owned application network namespace and exact supplied SMTP destination. No host rules, shared aliases, candidate SQL or shell commands are changed.'}

def main():
    import tempfile
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--base-url',required=True);parser.add_argument('--context-json',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();context=json.loads(args.context_json.read_text())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='sys-mail-private-') as root:
        context['private_root']=root
        try:fixed_compose(context);city_prefix(context);result=MailProbe(args.base_url,context).run()
        except (ProbeError,OSError,ValueError,KeyError) as error:result={'status':'INFRA_ERROR','checks':[],'detail':type(error).__name__+'; mail probe setup unavailable'}
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    return 20 if result['status']=='INFRA_ERROR' else 1 if result['status']=='FAIL' else 0
if __name__=='__main__':raise SystemExit(main())
