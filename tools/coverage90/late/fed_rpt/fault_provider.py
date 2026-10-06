"""Owned standard OIDC fault fixture: real codes, PKCE, RSA/JWKS and signed JWTs."""
import base64,hashlib,html,json,secrets,time,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import jwt

def b64(number):return base64.urlsafe_b64encode(number.to_bytes((number.bit_length()+7)//8,'big')).decode().rstrip('=')

class FaultProvider(ThreadingHTTPServer):
 def __init__(self,realm,base,output):
  super().__init__(('0.0.0.0',0),Handler)
  self.issuer='http://identity.city.example:'+str(self.server_port)+'/realms/city311'
  self.base=base;self.realm=realm;self.output=output;self.codes={};self.flows={};self.variant='valid';self.observations=[];self.id_tokens=[]
  self.key=rsa.generate_private_key(public_exponent=65537,key_size=2048);self.public=self.key.public_key()
  self.pem=self.key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())
  self.kid=secrets.token_hex(12);numbers=self.public.public_numbers()
  self.jwk={'kty':'RSA','use':'sig','alg':'RS256','kid':self.kid,'n':b64(numbers.n),'e':b64(numbers.e)}
 def token(self,claims):return jwt.encode(claims,self.pem,algorithm='RS256',headers={'kid':self.kid})
 def attest(self,token):
  # Decode rejects duplicate fields before cryptographic validation.
  def unique(pairs):
   result={}
   for key,val in pairs:
    if key in result:raise AssertionError('duplicate signed JWT field')
    result[key]=val
   return result
  for seg in token.split('.')[:2]:json.loads(base64.urlsafe_b64decode(seg+'='*((4-len(seg)%4)%4)),object_pairs_hook=unique)
  return jwt.decode(token,self.public,algorithms=['RS256'],options={'verify_aud':False,'verify_iss':False,'verify_exp':False,'require':['exp','iss','sub','aud','nonce']})

class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def respond(self,status,body=None,location=None,content_type='application/json'):
  raw=json.dumps(body).encode() if isinstance(body,(dict,list)) else (body or '').encode()
  self.send_response(status);self.send_header('Content-Type',content_type)
  if location:self.send_header('Location',location)
  self.end_headers();self.wfile.write(raw)
  self.server.observations.append({'method':self.command,'path':urllib.parse.urlsplit(self.path).path,'status':status,'response_sha256':hashlib.sha256(raw).hexdigest(),'variant':self.server.variant})
 def do_GET(self):
  p=urllib.parse.urlsplit(self.path);s=self.server;root='/realms/city311'
  if p.path==root+'/.well-known/openid-configuration':
   return self.respond(200,{'issuer':s.issuer,'authorization_endpoint':s.issuer+'/authorize','token_endpoint':s.issuer+'/token','jwks_uri':s.issuer+'/jwks','introspection_endpoint':s.issuer+'/introspect','response_types_supported':['code'],'subject_types_supported':['public'],'id_token_signing_alg_values_supported':['RS256'],'code_challenge_methods_supported':['S256']})
  if p.path==root+'/jwks':return self.respond(200,{'keys':[s.jwk]})
  if p.path==root+'/authorize':
   q=urllib.parse.parse_qs(p.query)
   if any(len(v)!=1 for v in q.values()):return self.respond(400,{'error':'invalid_request'})
   q={k:v[0] for k,v in q.items()}
   source=next((c for c in s.realm['clients'] if c['clientId']==q.get('client_id')),None)
   if not source or q.get('response_type')!='code' or q.get('code_challenge_method')!='S256' or not q.get('code_challenge') or not q.get('nonce') or not q.get('state') or q.get('redirect_uri')!=s.base+'/api/v1/auth/oidc/callback' or not set(q.get('scope','').split())>={'openid','email','profile'}:return self.respond(400,{'error':'invalid_request'})
   flow=secrets.token_urlsafe(32);s.flows[flow]=(q,time.monotonic())
   form='<form id="kc-form-login" action="'+s.issuer+'/authenticate?flow='+flow+'" method="post"><input name="username"><input name="password" type="password"></form>'
   return self.respond(200,form,content_type='text/html')
  return self.respond(404,{'error':'not_found'})
 def do_POST(self):
  s=self.server;p=urllib.parse.urlsplit(self.path);root='/realms/city311'
  if int(self.headers.get('Content-Length','0'))>65536:return self.respond(413,{'error':'too_large'})
  values=urllib.parse.parse_qs(self.rfile.read(int(self.headers.get('Content-Length','0'))).decode(),keep_blank_values=True)
  if any(len(v)!=1 for v in values.values()):return self.respond(400,{'error':'invalid_request'})
  f={k:v[0] for k,v in values.items()}
  if p.path==root+'/authenticate':
   flow=urllib.parse.parse_qs(p.query).get('flow',[''])[0];stored=s.flows.pop(flow,None)
   user=next((u for u in s.realm['users'] if u['username']==f.get('username')),None)
   credential=next((c['value'] for c in user.get('credentials',[]) if c['type']=='password'),None) if user else None
   if not stored or time.monotonic()-stored[1]>60 or not user or not user.get('enabled') or not secrets.compare_digest(credential or '',f.get('password','')):return self.respond(401,{'error':'access_denied'})
   q=stored[0];code=secrets.token_urlsafe(32);s.codes[code]=(q,user,time.monotonic())
   return self.respond(302,location=q['redirect_uri']+'?'+urllib.parse.urlencode({'code':code,'state':q['state']}))
  source=next((c for c in s.realm['clients'] if c['clientId']==f.get('client_id')),None)
  if not source or not secrets.compare_digest(source.get('secret',''),f.get('client_secret','')):return self.respond(401,{'error':'invalid_client'})
  if p.path==root+'/introspect':
   try:claims=jwt.decode(f.get('token',''),s.public,algorithms=['RS256'],issuer=s.issuer,options={'verify_aud':False,'require':['exp']})
   except jwt.PyJWTError:return self.respond(200,{'active':False})
   return self.respond(200,{**claims,'active':True,'client_id':claims.get('azp')})
  if p.path!=root+'/token':return self.respond(404,{'error':'not_found'})
  now=int(time.time())
  if f.get('grant_type')=='client_credentials' and source.get('serviceAccountsEnabled'):
   scope=f.get('scope','');claims={'iss':s.issuer,'sub':'service-account-'+source['clientId'],'aud':['city-311-crm'],'azp':source['clientId'],'client_id':source['clientId'],'scope':scope,'iat':now,'exp':now+600}
   return self.respond(200,{'access_token':s.token(claims),'token_type':'Bearer','expires_in':600})
  stored=s.codes.pop(f.get('code',''),None)
  if f.get('grant_type')!='authorization_code' or not stored or time.monotonic()-stored[2]>60:return self.respond(400,{'error':'invalid_grant'})
  q,user,_=stored
  challenge=base64.urlsafe_b64encode(hashlib.sha256(f.get('code_verifier','').encode()).digest()).decode().rstrip('=')
  if not f.get('code_verifier') or not secrets.compare_digest(challenge,q['code_challenge']) or f.get('redirect_uri')!=q['redirect_uri'] or source['clientId']!=q['client_id']:return self.respond(400,{'error':'invalid_grant'})
  attrs=user['attributes'];claims={'iss':s.issuer,'aud':source['clientId'],'iat':now,'exp':now+300,'nonce':q['nonce'],'sub':'owned-fault-'+user['username'],'email':user['email'],'email_verified':user['emailVerified'],'name':user['firstName']+' '+user['lastName'],'actor_type':attrs['actor_type'][0],'department_codes':attrs['department_codes'],'district_codes':attrs['district_codes'],'roles':attrs['city_roles']}
  normal_claims=dict(claims)
  if s.variant=='invalid-issuer':claims['iss']=s.issuer+'-foreign'
  if s.variant=='expired':claims['exp']=now-60
  differences={k for k in set(claims)|set(normal_claims) if claims.get(k)!=normal_claims.get(k)}
  expected_difference={'iss'} if s.variant=='invalid-issuer' else {'exp'} if s.variant=='expired' else set()
  assert differences==expected_difference,'variant changed an extra identity claim'
  token=s.token(claims);valid_source=token
  if s.variant=='invalid-signature':
   segments=token.split('.');raw=bytearray(base64.urlsafe_b64decode(segments[2]+'='*((4-len(segments[2])%4)%4)));raw[0]^=1;segments[2]=base64.urlsafe_b64encode(raw).decode().rstrip('=');token='.'.join(segments)
  observed=s.attest(valid_source)
  assert observed==claims and observed['aud']==source['clientId'] and observed['nonce']==q['nonce']
  if s.variant!='invalid-issuer':assert observed['iss']==s.issuer
  if s.variant!='expired':assert observed['exp']>time.time()
  if s.variant=='invalid-signature':
   try:s.attest(token)
   except jwt.InvalidSignatureError:pass
   else:raise AssertionError('signature fault accepted by trusted key')
  elif s.variant=='invalid-issuer':assert observed['iss']!=s.issuer
  elif s.variant=='expired':assert observed['exp']<time.time()
  else:assert observed['iss']==s.issuer and observed['exp']>time.time()
  s.id_tokens.append({'variant':s.variant,'sha256':hashlib.sha256(token.encode()).hexdigest(),'source_sha256':hashlib.sha256(valid_source.encode()).hexdigest(),'public_key_sha256':hashlib.sha256(json.dumps(s.jwk,sort_keys=True).encode()).hexdigest(),'claims_proof':{k:observed[k] for k in ['iss','aud','exp','iat','sub','email_verified','actor_type','department_codes','district_codes','roles']},'nonce_sha256':hashlib.sha256(observed['nonce'].encode()).hexdigest(),'target_only_fault':True,'signature_valid':s.variant!='invalid-signature','duplicate_claim_keys':False})
  self.respond(200,{'id_token':token,'access_token':s.token({'iss':s.issuer,'aud':['city-311-crm'],'azp':source['clientId'],'scope':'openid profile email','iat':now,'exp':now+300}),'token_type':'Bearer','expires_in':300})
