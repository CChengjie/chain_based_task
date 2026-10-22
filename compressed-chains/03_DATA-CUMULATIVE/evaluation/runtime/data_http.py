"""DATA preconditions for inherited SYS success clients, never DATA negative probes.

Only same-origin application requests are adapted. Explicit invalid headers and
version-negative requests remain intact; version lookup requires an explicit
resource path chosen by the inherited success test.
"""
import json
import re
import urllib.error
import urllib.parse
import urllib.request


def origin(url):
    parsed=urllib.parse.urlsplit(url)
    return parsed.scheme+'://'+parsed.netloc


class DataOpener:
    def __init__(self, opener, base_url, jar=None, request_origin=None):
        self.opener=opener
        self.base_url=base_url.rstrip('/')
        self.jar=jar
        self.request_origin=origin(request_origin or base_url)

    def __getattr__(self, name):
        return getattr(self.opener,name)

    def read(self, path, request, timeout):
        headers={}
        cookie=request.get_header('Cookie')
        if cookie:headers['Cookie']=cookie
        operation=urllib.request.Request(self.base_url+path,headers=headers)
        try:response=self.opener.open(operation,timeout=timeout)
        except urllib.error.HTTPError as error:response=error
        with response:
            try:value=json.loads(response.read())
            except (ValueError,UnicodeDecodeError):return None
            return value if response.status==200 and isinstance(value,dict) else None

    def prepare(self, request, timeout=10):
        if isinstance(request,str):request=urllib.request.Request(request)
        if (origin(request.full_url)!=origin(self.base_url) or
                request.get_method() not in ('POST','PUT','PATCH','DELETE') or
                getattr(request,'data_preconditions',True) is False):
            return request
        path=urllib.parse.urlsplit(request.full_url).path
        if path=='/api/v1/auth/saml/callback':return request
        if not request.has_header('Origin'):request.add_header('Origin',self.request_origin)
        bearer=request.get_header('Authorization','').lower().startswith('bearer ')
        session=('city311_session=' in request.get_header('Cookie','') or
                 self.jar is not None and any(cookie.name=='city311_session' and cookie.value for cookie in self.jar))
        if session and not bearer and not request.has_header('X-csrf-token'):
            value=self.read('/api/v1/session',request,timeout)
            if value and isinstance(value.get('csrf_token'),str):request.add_header('X-CSRF-Token',value['csrf_token'])
        resource=getattr(request,'data_version_resource',None)
        if resource and not request.has_header('If-match'):
            if not isinstance(resource,str) or not resource.startswith('/api/v1/') or '?' in resource or '#' in resource:
                raise ValueError('version adapter requires a controlled same-origin resource path')
            value=self.read(resource,request,timeout)
            version=value.get('version') if value else None
            if type(version) is int and version>0:request.add_header('If-Match','"'+str(version)+'"')
        return request


    def open(self, request, *args, **kwargs):
        return self.opener.open(self.prepare(request,kwargs.get('timeout',10)),*args,**kwargs)


def success_version_resource(method, path):
    """Inherited non-concurrency cases supply the current DATA resource version.

    Dedicated concurrency clients do not call this adapter. Publication clients
    retain their explicit snapshots so missing/stale-version cases stay intact.
    """
    path=path.split('?',1)[0]
    if method in ('PATCH','PUT') and path=='/api/v1/account/profile':return path
    if method=='POST' and path in ('/api/v1/account/password','/api/v1/account/login-identifier'):
        return '/api/v1/account/profile'
    if method=='PATCH' and path=='/api/v1/preferences/language':return '/api/v1/account/profile'
    if method in ('PATCH','PUT') and (path=='/api/v1/admin/identity' or
            re.fullmatch(r'/api/v1/admin/(?:accounts|integrations)/[^/]+',path)):
        return path
    if method=='POST' and re.fullmatch(r'/api/v1/admin/integrations/[^/]+/rotate',path):
        return path.rsplit('/',1)[0]
    return None


def version_rejection(header):
    if not isinstance(header,str) or not re.fullmatch(r'"[0-9]+"',header):
        return 428,'EXPECTED_VERSION_REQUIRED'
    return 409,'VERSION_CONFLICT'
