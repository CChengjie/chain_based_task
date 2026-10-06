#!/usr/bin/env python3
"""Create negative bearer fixtures only in a fresh evaluator-owned City provider."""
import argparse,base64,copy,datetime,hashlib,json,os,time,urllib.parse,urllib.request,urllib.error
from pathlib import Path

def local(url):
 p=urllib.parse.urlsplit(url)
 if p.scheme not in ('http','https') or p.hostname not in ('127.0.0.1','localhost','::1','identity.city.example'):raise ValueError('isolated provider URL required')
 return url

def call(url,method='GET',body=None,token=None,form=False):
 local(url)
 data=None if body is None else (urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode())
 req=urllib.request.Request(url,data=data,method=method,headers={'Content-Type':'application/x-www-form-urlencoded' if form else 'application/json'})
 if token:req.add_header('Authorization','Bearer '+token)
 with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=10) as r:
  raw=r.read();return json.loads(raw) if raw else None

def claims(token):
 body=token.split('.')[1];return json.loads(base64.urlsafe_b64decode(body+'='*((4-len(body)%4)%4)))

def write_private(path,text):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600);os.fchmod(fd,0o600)
 with os.fdopen(fd,'w') as f:f.write(text)

def provision(issuer,realm_path,out,admin_username,admin_password):
 realm=json.loads(realm_path.read_text());name=realm['realm'];source_client=next(c for c in realm['clients'] if c['clientId']=='city311-records-office')
 if not issuer.rstrip('/').endswith('/realms/'+name):raise ValueError('issuer/realm mismatch')
 base=issuer.rstrip('/').rsplit('/realms/',1)[0]
 admin_token=call(base+'/realms/master/protocol/openid-connect/token','POST',{'grant_type':'password','client_id':'admin-cli','username':admin_username,'password':admin_password},form=True)['access_token']
 admin=base+'/admin/realms/'+name
 clients=call(admin+'/clients?clientId=city311-records-office',token=admin_token)
 if len(clients)!=1:raise ValueError('unique supplied client required')
 client_path=admin+'/clients/'+clients[0]['id'];original=call(client_path,token=admin_token)
 restore=copy.deepcopy(original);restore.setdefault('attributes',{})['access.token.lifespan']=original.get('attributes',{}).get('access.token.lifespan')
 original_mappers=call(client_path+'/protocol-mappers/models',token=admin_token)
 mapper=next(m for m in original_mappers if m['name']=='oauth-audience')
 if mapper['config'].get('included.custom.audience')!='city-311-crm':raise ValueError('unexpected original audience')
 discovery=call(issuer.rstrip('/')+'/.well-known/openid-configuration')
 if discovery['issuer']!=issuer.rstrip('/'):raise ValueError('unexpected discovery issuer')
 for key in ('token_endpoint','introspection_endpoint'):
  if urllib.parse.urlsplit(discovery[key]).netloc!=urllib.parse.urlsplit(issuer).netloc:raise ValueError('provider endpoint origin mismatch')
 out.mkdir(parents=True,exist_ok=True,mode=0o700);report={'schema':'city-negative-token-provenance-v1','source_realm_sha256':hashlib.sha256(realm_path.read_bytes()).hexdigest(),'issuer':issuer,'variants':{}}
 def issue(client,variant,expected_audience,expected_client):
  form={'grant_type':'client_credentials','client_id':client['clientId'],'client_secret':client['secret'],'scope':'crm.export'}
  token=call(discovery['token_endpoint'],'POST',form,form=True)['access_token'];c=claims(token)
  active=call(discovery['introspection_endpoint'],'POST',{'client_id':client['clientId'],'client_secret':client['secret'],'token':token},form=True)
  if active.get('active') is not True:raise ValueError('provider did not attest active signed token '+variant)
  aud=c.get('aud',[]);aud=[aud] if isinstance(aud,str) else aud
  if c.get('iss')!=issuer or expected_audience not in aud or c.get('azp',c.get('client_id'))!=expected_client or 'crm.export' not in c.get('scope','').split():raise ValueError('token has confounding issuer/aud/client/scope condition '+variant)
  if variant=='wrong_audience' and 'city-311-crm' in aud:raise ValueError('wrong-audience token also has accepted audience')
  path=out/(variant+'.token');write_private(path,token)
  report['variants'][variant]={'source':discovery['token_endpoint'],'issuer':c['iss'],'audience':aud,'client_id':expected_client,'scope':c['scope'].split(),'expires_at':c['exp'],'sha256':hashlib.sha256(token.encode()).hexdigest(),'file':str(path),'provider_attested_active_at_issue':True,'environment_variable':'EVAL_RECORDS_OFFICE_TOKEN_'+variant.upper()+'_FILE'}
  return token,c
 try:
  long_lived=copy.deepcopy(original);long_lived.setdefault('attributes',{})['access.token.lifespan']='7200'
  call(client_path,'PUT',long_lived,admin_token)
  modified=copy.deepcopy(mapper);modified['config']['included.custom.audience']='fixture-wrong-audience'
  call(client_path+'/protocol-mappers/models/'+mapper['id'],'PUT',modified,admin_token)
  issue(original,'wrong_audience','fixture-wrong-audience','city311-records-office')
  call(client_path+'/protocol-mappers/models/'+mapper['id'],'PUT',mapper,admin_token)
  short=copy.deepcopy(original);short.setdefault('attributes',{})['access.token.lifespan']='2'
  call(client_path,'PUT',short,admin_token)
  expired,c=issue(original,'expired','city-311-crm','city311-records-office')
  call(client_path,'PUT',restore,admin_token)
  if c['exp']-c.get('iat',c['exp'])>10:raise ValueError('short-lived client token override was not applied')
  deadline=time.monotonic()+12
  while time.time()<=c['exp']+1:
   if time.monotonic()>deadline:raise ValueError('expiry wait exceeded isolated fixture budget')
   time.sleep(.25)
  attest=call(discovery['introspection_endpoint'],'POST',{'client_id':original['clientId'],'client_secret':original['secret'],'token':expired},form=True)
  if attest.get('active') is not False:raise ValueError('expired token unexpectedly remains active')
  report['variants']['expired']['provider_attested_inactive_after_expiry']=True
  report['variants']['expired']['observed_after_expiry_unix']=int(time.time())
  unknown_id='city311-fixture-unregistered'
  if any(c['clientId']==unknown_id for c in realm['clients']):raise ValueError('negative client already in canonical supplied realm')
  unknown=copy.deepcopy(source_client);unknown['clientId']=unknown_id;unknown['name']='Evaluator-owned negative client, not registered in CRM';unknown['secret']='isolated-fixture-unregistered-client-secret';unknown.pop('id',None);unknown.setdefault('attributes',{})['access.token.lifespan']='7200';unknown['attributes']['io.srs-bench.fixture']='oauth-negative'
  existing=call(admin+'/clients?clientId='+unknown_id,token=admin_token)
  if existing:
   stored=call(admin+'/clients/'+existing[0]['id'],token=admin_token)
   if stored.get('attributes',{}).get('io.srs-bench.fixture')!='oauth-negative':raise ValueError('negative client collides with a non-owned provider client')
   call(admin+'/clients/'+existing[0]['id'],'PUT',unknown,admin_token)
  else:call(admin+'/clients','POST',unknown,admin_token)
  issue(unknown,'unknown_client','city-311-crm',unknown_id)
  # A signature-negative token starts from a provider-attested valid token.
  # Alter only its signature bytes, retaining every claim and the same key ID.
  genuine,c=issue(original,'signature_source','city-311-crm','city311-records-office')
  segments=genuine.split('.')
  signature=bytearray(base64.urlsafe_b64decode(segments[2]+'='*((4-len(segments[2])%4)%4)))
  if not signature:raise ValueError('provider signature empty')
  signature[0]^=1
  segments[2]=base64.urlsafe_b64encode(signature).decode().rstrip('=')
  invalid='.'.join(segments)
  attest=call(discovery['introspection_endpoint'],'POST',{'client_id':original['clientId'],'client_secret':original['secret'],'token':invalid},form=True)
  if attest.get('active') is not False:raise ValueError('provider accepted mutated signature')
  invalid_path=out/'invalid_signature.token';write_private(invalid_path,invalid)
  source=report['variants'].pop('signature_source')
  report['variants']['invalid_signature']={**source,'file':str(invalid_path),'sha256':hashlib.sha256(invalid.encode()).hexdigest(),'source_token_sha256':hashlib.sha256(genuine.encode()).hexdigest(),'transformation':'signature byte zero XOR 1; claims/header unchanged','provider_attested_active_at_issue':False,'provider_attested_inactive_after_mutation':True,'environment_variable':'EVAL_RECORDS_OFFICE_TOKEN_INVALID_SIGNATURE_FILE'}
  (out/'signature_source.token').unlink()
  # A separate evaluator-owned realm supplies a genuinely signed wrong issuer.
  # Keep the primary realm/client and CRM registry untouched.
  foreign_name=name+'-negative-issuer'
  foreign_admin=base+'/admin/realms/'+foreign_name
  foreign=copy.deepcopy(realm);foreign['realm']=foreign_name
  foreign.pop('id',None);foreign['attributes']={'io.srs-bench.fixture':'wrong-issuer'}
  foreign['accessTokenLifespan']=7200
  for client in foreign.get('clients',[]):
   client.pop('id',None)
   if client.get('clientId')=='city311-records-office':client.setdefault('attributes',{})['access.token.lifespan']='7200'
  try:
   existing_realm=call(foreign_admin,token=admin_token)
  except urllib.error.HTTPError as e:
   if e.code!=404:raise
   call(base+'/admin/realms','POST',foreign,admin_token)
  else:
   if existing_realm.get('attributes',{}).get('io.srs-bench.fixture')!='wrong-issuer':raise ValueError('foreign realm collision')
  foreign_issuer=base+'/realms/'+foreign_name
  fd=call(foreign_issuer+'/.well-known/openid-configuration')
  form={'grant_type':'client_credentials','client_id':original['clientId'],'client_secret':original['secret'],'scope':'crm.export'}
  foreign_token=call(fd['token_endpoint'],'POST',form,form=True)['access_token'];fc=claims(foreign_token)
  fa=call(fd['introspection_endpoint'],'POST',{'client_id':original['clientId'],'client_secret':original['secret'],'token':foreign_token},form=True)
  aud=fc.get('aud',[]);aud=[aud] if isinstance(aud,str) else aud
  if fa.get('active') is not True or fc.get('iss')!=foreign_issuer or 'city-311-crm' not in aud or 'crm.export' not in fc.get('scope','').split() or fc.get('azp')!=original['clientId']:raise ValueError('foreign token has confounding claims')
  foreign_path=out/'wrong_issuer.token';write_private(foreign_path,foreign_token)
  report['variants']['wrong_issuer']={'source':fd['token_endpoint'],'issuer':fc['iss'],'expected_issuer':issuer,'audience':aud,'client_id':original['clientId'],'scope':fc['scope'].split(),'expires_at':fc['exp'],'sha256':hashlib.sha256(foreign_token.encode()).hexdigest(),'file':str(foreign_path),'provider_attested_active_at_issue':True,'environment_variable':'EVAL_RECORDS_OFFICE_TOKEN_WRONG_ISSUER_FILE'}

  report['variants']['unknown_client']['absent_from_canonical_client_ids']=True
 finally:
  call(client_path+'/protocol-mappers/models/'+mapper['id'],'PUT',mapper,admin_token)
  call(client_path,'PUT',restore,admin_token)
  restored_mapper=next(m for m in call(client_path+'/protocol-mappers/models',token=admin_token) if m['id']==mapper['id'])
  report['original_client_configuration_restored']=(call(client_path,token=admin_token).get('attributes',{})==original.get('attributes',{}) and restored_mapper['config']==mapper['config'])
  write_private(out/'provenance.json',json.dumps(report,indent=2)+'\n')
  if not report['original_client_configuration_restored']:raise ValueError('provider original client attributes not restored')
 return report

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--owned-provider',action='store_true',required=True);p.add_argument('--issuer',required=True);p.add_argument('--realm-file',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 report=provision(a.issuer,a.realm_file,a.output,os.environ['CITY_FIXTURE_ADMIN_USERNAME'],os.environ['CITY_FIXTURE_ADMIN_PASSWORD'])
 print(json.dumps({'provenance':str(a.output/'provenance.json'),'variants':list(report['variants']),'original_configuration_restored':report['original_client_configuration_restored']}))
if __name__=='__main__':main()
