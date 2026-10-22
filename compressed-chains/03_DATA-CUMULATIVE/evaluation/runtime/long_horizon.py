#!/usr/bin/env python3
"""Observe fixed SYS lifetimes with real elapsed time and independent accounts.

No duration/clock override is exposed. Unit tests may inject a clock into Scheduler;
those scheduler tests are not product evidence. Private credentials stay in memory.
"""
import argparse
import heapq
from html import unescape
from html.parser import HTMLParser
from http.cookies import SimpleCookie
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

BODY = Path(__file__).resolve().parent/'foundation/sys-body'
sys.path.insert(0, str(BODY))
from evaluate import Client, AliasHTTPHandler
from external_cases import oidc_login, wait_messages, full_message
sys.path.insert(0, str(Path(__file__).resolve().parent))
import attachment_receipts as attachments

RESET_TTL = 15 * 60
LINK_TTL = 15 * 60
IDLE_TTL = 30 * 60
ABSOLUTE_TTL = 8 * 60 * 60
BEFORE_MARGIN = 10
AFTER_MARGIN = 5
KEEPALIVE_INTERVAL = 20 * 60


class ProbeError(RuntimeError):
    pass


class Scheduler:
    def __init__(self, clock=time.monotonic, wait=time.sleep):
        self.clock, self.wait = clock, wait
        self.events = []
        self.sequence = 0

    def add(self, deadline, name, action):
        self.sequence += 1
        heapq.heappush(self.events, (deadline, self.sequence, name, action))

    def run(self, execute, progress):
        while self.events:
            deadline, _, name, action = self.events[0]
            remaining = deadline-self.clock()
            if remaining > 0:
                progress(name, remaining)
                self.wait(min(remaining, 30))
                continue
            heapq.heappop(self.events)
            execute(name, action)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def request_status(client, method, path, body, expected, error=None):
    try:
        status, result, _ = client.request(method, path, body)
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        raise AssertionError(f'product endpoint unavailable: {method} {path}') from error
    accepted = 200 <= status < 300 if expected == 'success' else status == expected
    check(accepted, f'{method} {path}: expected HTTP {expected}, observed {status}')
    if error:
        check(isinstance(result, dict) and result.get('error') == error,
              f'{method} {path}: expected error {error}')
    return result


def before_deadline(deadline, action):
    if time.monotonic() >= deadline:
        raise ProbeError('before-expiry observation missed its safe time window')
    try:
        return action()
    finally:
        if time.monotonic() >= deadline:
            raise ProbeError('before-expiry request crossed its safe time window')


def reset_token_from_message(message, adapter=None):
    """Parse a reviewed link representation without fetching candidate URLs.

    The evaluator-owned context may declare a Text/HTML source and query key.
    Unknown encodings or ambiguous links are observation gaps, not product FAIL.
    """
    adapter = adapter or {'source':'Text', 'query_parameter':'token'}
    if not isinstance(adapter, dict) or set(adapter) != {'source','query_parameter'} or adapter['source'] not in ('Text','HTML') or not isinstance(adapter['query_parameter'],str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_-]{0,63}',adapter['query_parameter']):
        raise ProbeError('unsupported evaluator-owned reset-link adapter')
    content = message.get(adapter['source']) if isinstance(message,dict) else None
    if not isinstance(content,str):
        raise ProbeError('reset-link message source is unavailable')
    if adapter['source'] == 'HTML':
        class Links(HTMLParser):
            def __init__(self):
                super().__init__(); self.values=[]
            def handle_starttag(self, tag, attributes):
                if tag == 'a':
                    self.values.extend(value for name,value in attributes if name == 'href' and value)
        parser=Links();parser.feed(content);links=parser.values
    else:
        links=re.findall(r'https?://[^\s<>\"]+',content)
    tokens=set()
    for link in links:
        try:
            parsed=urllib.parse.urlsplit(unescape(link))
            if parsed.scheme not in ('http','https'):continue
            values=urllib.parse.parse_qs(parsed.query,keep_blank_values=True).get(adapter['query_parameter'],[])
        except ValueError as error:
            raise ProbeError('reset-link URL representation is unsupported') from error
        if len(values)>1 or any(not value for value in values):
            raise ProbeError('reset-link token is ambiguous or empty')
        tokens.update(values)
    if len(tokens)!=1:
        raise ProbeError('reset-link representation requires an explicit controlled adapter')
    return tokens.pop()


class SessionProbeClient:
    """Send the real cookie even beyond its browser expiry to test server expiry.

    A legitimate cookie rotation is retained, while the measured absolute
    lifetime still starts at the original authenticated session establishment.
    """
    def __init__(self, client):
        self.url = client.url
        self.token = next(cookie.value for cookie in client.jar if cookie.name == 'city311_session')
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler())

    def request(self, method, path, body=None):
        request = urllib.request.Request(self.url+path, method=method,
                                        headers={'Cookie':'city311_session='+self.token})
        try:
            response = self.opener.open(request, timeout=10)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            result = json.loads(response.read())
            for header in response.headers.get_all('Set-Cookie', []):
                cookies = SimpleCookie();cookies.load(header)
                if 'city311_session' in cookies and cookies['city311_session'].value:
                    self.token = cookies['city311_session'].value
            return response.status, result, response.headers


def json_request(url, method='GET', data=None, bearer=None):
    headers = {}
    if bearer:
        headers['Authorization'] = 'Bearer '+bearer
    if data is not None:
        headers['Content-Type'] = 'application/json'
        data = json.dumps(data).encode()
    request = urllib.request.Request(url, method=method, data=data, headers=headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler())
    try:
        with opener.open(request, timeout=15) as response:
            content = response.read()
            return response.status, json.loads(content) if content else None
    except urllib.error.HTTPError as error:
        return error.code, None


def provision_identity(context, identifier, email):
    """Use only the isolated supplied realm and its documented local admin."""
    origin = context['identity_origin']
    # Credentials are supplied by the original City fixture; never read a real
    # user's identity provider or emit the access token in public evidence.
    body = urllib.parse.urlencode({'client_id':'admin-cli', 'grant_type':'password',
                                  'username':context['identity_admin']['username'], 'password':context['identity_admin']['password']}).encode()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler())
    try:
        request = urllib.request.Request(origin+'/realms/master/protocol/openid-connect/token', data=body,
                                         headers={'Content-Type':'application/x-www-form-urlencoded'})
        with opener.open(request, timeout=15) as response:
            token = json.loads(response.read())['access_token']
    except (urllib.error.URLError, ValueError, KeyError) as error:
        raise ProbeError('isolated identity administration unavailable') from error
    # Keycloak 26 silently drops custom attributes on admin-created users unless
    # the isolated realm's profile allows administrators to edit them. Imported
    # fixture principals do not expose this difference.
    profile_url = origin+'/admin/realms/city311/users/profile'
    status, profile = json_request(profile_url, bearer=token)
    if status != 200 or not isinstance(profile, dict):
        raise ProbeError('isolated identity user-profile configuration unavailable')
    if profile.get('unmanagedAttributePolicy') != 'ADMIN_EDIT':
        profile['unmanagedAttributePolicy'] = 'ADMIN_EDIT'
        status, _ = json_request(profile_url, 'PUT', profile, token)
        if status not in (200, 204):
            raise ProbeError('isolated identity administrator attributes could not be enabled')
    status, _ = json_request(origin+'/admin/realms/city311/users', 'POST', {
        'username':identifier, 'email':email, 'emailVerified':True, 'enabled':True,
        'firstName':'Long', 'lastName':'Horizon',
        'credentials':[{'type':'password', 'value':context['federated_password'], 'temporary':False}],
        'attributes':{'actor_type':['constituent'], 'department_codes':['STREETS'],
                      'district_codes':['CENTRAL'], 'city_roles':['constituent'], 'display_name':['Long Horizon']}
    }, token)
    if status != 201:
        raise ProbeError(f'isolated identity principal creation failed (HTTP {status})')
    status, principals = json_request(origin+'/admin/realms/city311/users?username='+urllib.parse.quote(identifier)+'&exact=true', bearer=token)
    required = {'actor_type', 'department_codes', 'district_codes', 'city_roles'}
    if status != 200 or not isinstance(principals, list) or len(principals) != 1 or principals[0].get('emailVerified') is not True or not required.issubset(principals[0].get('attributes', {})):
        raise ProbeError('isolated identity principal attributes were not retained')


def create_account(base_url, purpose):
    identifier = 'long.'+purpose+'.'+secrets.token_hex(8)
    email = identifier+'@resident.example'
    password = 'LongHorizon!9'+secrets.token_hex(16)
    client = Client(base_url)
    request_status(client, 'POST', '/api/v1/accounts', {'email':email, 'login_identifier':identifier,
                   'display_name':'Long Horizon', 'password':password}, 202)
    return client, identifier, email, password


def login(client, identifier, password):
    before = time.monotonic()
    result = request_status(client, 'POST', '/api/v1/session',
                            {'login_identifier':identifier, 'password':password}, 200)
    after = time.monotonic()
    check(isinstance(result, dict) and result.get('actor_id'), 'login did not return actor identity')
    check(any(cookie.name == 'city311_session' for cookie in client.jar), 'login did not set session cookie')
    return before, after, result['actor_id']


def fixed_compose(context):
    command = context.get('compose')
    if isinstance(command, list) and command[:1] == ['python3']:
        from observed_compose import validate_prefix
        return validate_prefix(command)
    if not isinstance(command, list) or len(command) != 6 or command[:3] != ['docker','compose','--project-name'] or command[4] != '--file':
        raise ProbeError('long probe requires fixed evaluator-owned Compose prefix')
    if not re.fullmatch(r'c311-eval-[A-Za-z0-9_-]+', command[3]):
        raise ProbeError('Compose project is not an isolated evaluation project')
    if not Path(command[5]).is_file():
        raise ProbeError('owned Compose configuration is missing')
    return command


def restart_application(context, base_url):
    command = fixed_compose(context)
    result = subprocess.run(command+['restart','application'], env=context.get('env'),
                            capture_output=True, timeout=45)
    if result.returncode:
        raise ProbeError('isolated application restart failed')
    client = Client(base_url)
    deadline = time.monotonic()+120
    while time.monotonic()<deadline:
        try:
            if client.request('GET','/healthz')[0] == 200:
                return {'ready':True}
        except (urllib.error.URLError, OSError):
            pass
        time.sleep(1)
    raise AssertionError('candidate did not regain readiness within 120 seconds after restart')


class LongHorizon:
    def __init__(self, base_url, context, output):
        self.base_url, self.context, self.output = base_url, context, output
        self.started = time.monotonic()
        self.started_wall = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        self.checks = []
        self.scheduler = Scheduler()
        self.status = 'RUNNING'
        self.attachment_capability_sha256 = None

    def receipt(self):
        attachment_ids={'attachment.'+kind+'.'+boundary for kind in ('owner','anonymous') for boundary in ('before','after')}
        observed={item['id'] for item in self.checks if item['status']=='PASS'}
        result = {'schema':'sys-long-horizon-v1', 'status':self.status, 'started_at':self.started_wall,
                  'elapsed_seconds':round(time.monotonic()-self.started, 3),
                  'clock':'real monotonic time; product clock unmodified',
                  'lifetimes_seconds':{'reset':RESET_TTL, 'link':LINK_TTL, 'idle_session':IDLE_TTL, 'absolute_session':ABSOLUTE_TTL, 'attachment_receipt':attachments.TTL},
                  'checks':self.checks,
                  'reset_link_observation_boundary':'Evaluator-declared Text/HTML URL query parameter; links are parsed, never fetched. Unknown representations remain probe gaps.',
                  'attachment_receipt_capability_sha256':self.attachment_capability_sha256,
                  'attachment_receipt_observation_boundary':'Candidate-declared fixed same-origin GET/POST, JSON member projection and denial statuses; no candidate commands or redirect following.',
                  'coverage_gaps':[] if attachment_ids<=observed else [{'provision':'17.9', 'reason':'Real before/after one-hour observations for anonymous and owned receipts are incomplete; no lifetime certification is claimed.'}]}
        temporary = self.output.with_suffix('.pending')
        temporary.write_text(json.dumps(result, indent=2)+'\n');temporary.replace(self.output)

    def execute(self, name, action):
        start = time.monotonic()
        try:
            detail = action()
            outcome = {'status':'PASS','actual':detail or 'required behavior observed'}
        except AssertionError as error:
            outcome = {'status':'FAIL','actual':str(error)}
        except (ProbeError, attachments.ProbeError, subprocess.SubprocessError, urllib.error.URLError, OSError, ValueError, KeyError) as error:
            outcome = {'status':'INFRA_ERROR','actual':type(error).__name__+'; observation incomplete'}
        self.checks.append({'id':name, 'elapsed_seconds':round(time.monotonic()-self.started, 3),
                            'operation_seconds':round(time.monotonic()-start, 3), **outcome})
        self.receipt()
        print(f'[long-horizon] {name}: {outcome["status"]}', file=sys.stderr, flush=True)

    def progress(self, name, remaining):
        self.receipt()
        print(f'[long-horizon] elapsed {int(time.monotonic()-self.started)}s; next {name} in {int(remaining)}s; checks {len(self.checks)}', file=sys.stderr, flush=True)

    def schedule_reset(self, expired):
        label = 'after' if expired else 'before'
        client, identifier, email, password = create_account(self.base_url, 'reset'+label)
        before = time.monotonic()
        request_status(client,'POST','/api/v1/auth/password-reset/request',{'email':email},202)
        after = time.monotonic()
        token = reset_token_from_message(full_message(self.context,wait_messages(self.context,email,1)[0]),
                                         self.context.get('reset_link_adapter'))
        def confirm():
            new_password='LongHorizon!9'+secrets.token_hex(16)
            operation=lambda:request_status(client,'POST','/api/v1/auth/password-reset/confirm',
                                      {'token':token, 'new_password':new_password},
                                      422 if expired else 'success', 'EXPIRED_RESET_TOKEN' if expired else None)
            if expired:operation()
            else:before_deadline(before+RESET_TTL,operation)
            if not expired:
                verifier=Client(self.base_url)
                request_status(verifier,'POST','/api/v1/session',{'login_identifier':identifier,'password':password},401,'UNAUTHENTICATED')
                login(verifier,identifier,new_password)
                request_status(client,'POST','/api/v1/auth/password-reset/confirm',
                               {'token':token,'new_password':'LongHorizon!9'+secrets.token_hex(16)},422,'INVALID_RESET_TOKEN')
            return {'accepted':not expired, 'single_use_checked':not expired, 'age_lower_bound_seconds':round(time.monotonic()-after,3)}
        deadline = after+RESET_TTL+AFTER_MARGIN if expired else before+RESET_TTL-BEFORE_MARGIN
        self.scheduler.add(deadline,'reset.'+label,confirm)

    def schedule_link(self, expired):
        label = 'after' if expired else 'before'
        local, identifier, email, password = create_account(self.base_url,'link'+label)
        _, _, actor = login(local,identifier,password)
        request_status(local,'DELETE','/api/v1/session',None,'success')
        provision_identity(self.context,identifier,email)
        before = time.monotonic()
        client, response = oidc_login({**self.context,'client':Client(self.base_url)},identifier)
        after = time.monotonic()
        status, pending, _ = response
        check(status==200 and isinstance(pending,dict) and pending.get('link_pending') is True and pending.get('link_token'),
              'eligible same-email federation did not return a link token')
        request_status(client,'GET','/api/v1/account/profile',None,401,'UNAUTHENTICATED')
        token = pending['link_token']
        def confirm():
            operation=lambda:request_status(client,'POST','/api/v1/auth/account-link/confirm',{'link_token':token},
                                    422 if expired else 200,'VALIDATION_ERROR' if expired else None)
            result = operation() if expired else before_deadline(before+LINK_TTL,operation)
            if expired:
                check(result.get('retryable') is False and any(item.get('field')=='/link_token' and item.get('code')=='INVALID_VALUE' for item in result.get('errors',[])),
                      'expired link token lacks required validation detail')
                request_status(client,'GET','/api/v1/account/profile',None,401,'UNAUTHENTICATED')
            else:
                check(result.get('actor_id')==actor,'link confirmation created a different account')
                request_status(client,'POST','/api/v1/auth/account-link/confirm',{'link_token':token},422,'VALIDATION_ERROR')
            return {'accepted':not expired,'single_use_checked':not expired,'age_lower_bound_seconds':round(time.monotonic()-after,3)}
        self.scheduler.add(after+LINK_TTL+AFTER_MARGIN if expired else before+LINK_TTL-BEFORE_MARGIN,'link.'+label,confirm)

    def schedule_idle(self, expired):
        label = 'after' if expired else 'before'
        client, identifier, _, password = create_account(self.base_url,'idle'+label)
        before, after, _ = login(client,identifier,password)
        client = SessionProbeClient(client)
        def observe():
            touched_before=time.monotonic()
            operation=lambda:request_status(client,'GET','/api/v1/account/profile',None,401 if expired else 200,
                           'UNAUTHENTICATED' if expired else None)
            if expired:operation()
            else:before_deadline(before+IDLE_TTL,operation)
            if not expired:
                def renewed():
                    before_deadline(touched_before+IDLE_TTL,
                                    lambda:request_status(client,'GET','/api/v1/account/profile',None,200))
                    touched_after=time.monotonic()
                    self.scheduler.add(touched_after+IDLE_TTL+AFTER_MARGIN,'session.idle.sliding-after',
                                       lambda:request_status(client,'GET','/api/v1/account/profile',None,401,'UNAUTHENTICATED') and {'expired':True})
                    return {'authenticated_after_original_idle_deadline':True}
                self.scheduler.add(after+IDLE_TTL+AFTER_MARGIN,'session.idle.sliding-before',renewed)
            return {'expired':expired,'age_lower_bound_seconds':round(time.monotonic()-after,3)}
        self.scheduler.add(after+IDLE_TTL+AFTER_MARGIN if expired else before+IDLE_TTL-BEFORE_MARGIN,'session.idle.'+label,observe)

    def schedule_absolute(self):
        client, identifier, _, password = create_account(self.base_url,'absolute')
        before, after, _ = login(client,identifier,password)
        client = SessionProbeClient(client)
        last_touch = [before]
        product_failure = [None]
        def require_continuity():
            check(product_failure[0] is None,
                  'blocked by prior product failure: '+str(product_failure[0]))
        def authenticated(name):
            require_continuity()
            touched_before=time.monotonic()
            try:
                before_deadline(min(before+ABSOLUTE_TTL,last_touch[0]+IDLE_TTL),
                                lambda:request_status(client,'GET','/api/v1/account/profile',None,200))
            except AssertionError as error:
                product_failure[0]=name+': '+str(error)
                raise
            last_touch[0]=touched_before
            return {'authenticated':True,'age_lower_bound_seconds':round(time.monotonic()-after,3)}
        for offset in range(KEEPALIVE_INTERVAL,ABSOLUTE_TTL-BEFORE_MARGIN,KEEPALIVE_INTERVAL):
            name=f'session.absolute.keepalive-{offset}'
            self.scheduler.add(after+offset,name,lambda name=name:authenticated(name))
        self.scheduler.add(before+ABSOLUTE_TTL-BEFORE_MARGIN,'session.absolute.before',
                           lambda:authenticated('session.absolute.before'))
        def expired():
            require_continuity()
            request_status(client,'GET','/api/v1/account/profile',None,401,'UNAUTHENTICATED')
            return {'expired':True,'age_lower_bound_seconds':round(time.monotonic()-after,3)}
        self.scheduler.add(after+ABSOLUTE_TTL+AFTER_MARGIN,'session.absolute.after',expired)

    def schedule_attachment(self, owned, expired):
        label=('owner' if owned else 'anonymous')+'.'+('after' if expired else 'before')
        probe=attachments.ReceiptProbe(self.base_url,self.context)
        self.attachment_capability_sha256=probe.declaration_sha256
        if owned:
            client,identifier,password=attachments.actor(self.base_url,label)
        else:
            client=Client(self.base_url)
        issued=attachments.stage(client,'long-'+label)
        probe.accepted(client,issued)
        def observe():
            # Reauthenticate the owner after 30-minute session inactivity. This
            # does not reissue the independently measured attachment receipt.
            if owned:attachments.relogin(client,identifier,password)
            action=lambda:probe.denied(client,issued,'expired') if expired else probe.accepted(client,issued)
            result=action() if expired else before_deadline(issued['before']+attachments.TTL,action)
            return {**result,'owned':owned,'expired':expired,
                    'age_lower_bound_seconds':round(time.monotonic()-issued['after'],3)}
        deadline=issued['after']+attachments.TTL+AFTER_MARGIN if expired else issued['before']+attachments.TTL-BEFORE_MARGIN
        self.scheduler.add(deadline,'attachment.'+label,observe)

    def run(self, setup_only=False):
        fixed_compose(self.context)
        for purpose in ('reset','link','idle'):
            for expired in (False, True):
                self.execute('setup.'+purpose+('.after' if expired else '.before'),
                             lambda purpose=purpose, expired=expired:getattr(self,'schedule_'+purpose)(expired))
        self.execute('setup.absolute',self.schedule_absolute)
        for owned in (False,True):
            for expired in (False,True):
                self.execute('setup.attachment.'+('owner' if owned else 'anonymous')+'.'+('after' if expired else 'before'),
                             lambda owned=owned,expired=expired:self.schedule_attachment(owned,expired))
        setup_states = {item['status'] for item in self.checks}
        if setup_states != {'PASS'}:
            self.status = 'INFRA_ERROR' if 'INFRA_ERROR' in setup_states else 'FAIL'
            for _, _, name, _ in self.scheduler.events:
                self.checks.append({'id':name,'status':'NOT_RUN','actual':'Long suite setup failed; no lifetime certification is claimed.'})
            self.receipt()
            return 20 if self.status=='INFRA_ERROR' else 1
        if setup_only:
            self.status = 'SETUP_ONLY'
            for _, _, name, _ in self.scheduler.events:
                self.checks.append({'id':name,'status':'NOT_RUN','actual':'Setup smoke only; lifetime has not been observed.'})
            self.receipt()
            return 0
        self.scheduler.add(self.started+600,'restart.during-token-lifetimes',lambda:restart_application(self.context,self.base_url))
        self.scheduler.add(self.started+4*60*60,'restart.during-absolute-session',lambda:restart_application(self.context,self.base_url))
        self.scheduler.run(self.execute,self.progress)
        states = {check['status'] for check in self.checks}
        self.status = 'INFRA_ERROR' if 'INFRA_ERROR' in states else 'FAIL' if 'FAIL' in states else 'PASS'
        self.receipt()
        return 20 if self.status=='INFRA_ERROR' else 1 if self.status=='FAIL' else 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',required=True)
    parser.add_argument('--context-json',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--setup-only',action='store_true',help='Only validate real setup; never certifies lifetime checks')
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    try:
        context=json.loads(args.context_json.read_text())
        runner=LongHorizon(args.base_url,context,args.output)
        return runner.run(setup_only=args.setup_only)
    except (ProbeError, OSError, ValueError, KeyError) as error:
        args.output.write_text(json.dumps({'schema':'sys-long-horizon-v1','status':'INFRA_ERROR',
                                         'checks':[], 'detail':type(error).__name__+': long-horizon input or observation unavailable'},indent=2)+'\n')
        return 20

if __name__=='__main__':sys.exit(main())
