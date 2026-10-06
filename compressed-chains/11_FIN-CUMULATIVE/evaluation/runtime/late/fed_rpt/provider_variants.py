"""Transactional variants issued and signed by the evaluator-owned Keycloak."""
import base64,copy,hashlib,json,secrets,time,urllib.parse,urllib.request
from contextlib import contextmanager
import jwt
from jwt.algorithms import RSAAlgorithm
import identity_driver as identity

def admin_call(c,token,path,method='GET',body=None):
 origin=c['identity_origin'].rstrip('/')
 data=json.dumps(body).encode() if body is not None else None
 request=urllib.request.Request(origin+path,data=data,method=method,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),identity.evaluate.AliasHTTPHandler(),identity.external.NoRedirect())
 with opener.open(request,timeout=10) as response:
  raw=response.read();return json.loads(raw) if raw else None

def provider_attestation(c,username,expected_audience=None,proofs=None,base_url=None):
 """Independent real Code/PKCE exchange observes and verifies the issued ID token.

 It creates no product account/session. The product negative test performs its
 own separate browser flow while the same provider mapper transaction is active.
 """
 issuer=c['env']['OIDC_ISSUER_URL'];discovery=identity.provider_json(c,'/realms/city311/.well-known/openid-configuration')
 identity.check(discovery['issuer']==issuer,'attestation issuer differs from owned provider')
 realm=json.loads((identity.Path(c['fixture_root'])/'realm/city311-realm.json').read_text())
 client_id=c['env']['OIDC_CLIENT_ID'];source=next(x for x in realm['clients'] if x['clientId']==client_id)
 product_base=base_url or c.get('env',{}).get('APP_BASE_URL')
 if not product_base:raise identity.IdentityBlocked('explicit product base URL required for provider attestation')
 product=urllib.parse.urlsplit(product_base)
 identity.check(product.scheme in ('http','https') and product.netloc and not product.username and not product.password and product.path in ('','/') and not product.query and not product.fragment,'product attestation base must be an HTTP origin')
 redirect=product_base.rstrip('/')+'/api/v1/auth/oidc/callback'
 client=identity.evaluate.Client(product_base);verifier=secrets.token_urlsafe(48);nonce=secrets.token_urlsafe(24);state=secrets.token_urlsafe(24)
 challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
 parameters={'client_id':client_id,'redirect_uri':redirect,'response_type':'code','scope':'openid profile email','state':state,'nonce':nonce,'code_challenge_method':'S256','code_challenge':challenge}
 url=discovery['authorization_endpoint']+'?'+urllib.parse.urlencode(parameters);submitted=False
 origin=urllib.parse.urlsplit(c['identity_origin']).netloc
 for hop in range(12):
  parsed=urllib.parse.urlsplit(url)
  if url.startswith(redirect+'?'):
   query=urllib.parse.parse_qs(parsed.query);identity.check(query.get('code') and query.get('state')==[state],'attestation callback state/code missing');code=query['code'][0];break
  identity.check(parsed.scheme in ('http','https') and parsed.netloc==origin and not parsed.username and not parsed.password,'attestation provider redirect escape')
  status,raw,headers=identity.external.browser_request(client,urllib.request.Request(url))
  if status in (301,302,303,307,308):
   identity.check(headers.get('Location'),'attestation redirect location missing');url=urllib.parse.urljoin(url,headers['Location']);continue
  form=identity.external.LoginForm();form.feed(raw.decode());identity.check(status==200 and form.action and not submitted,'attestation unexpected provider page')
  action=urllib.parse.urljoin(url,form.action);identity.check(urllib.parse.urlsplit(action).netloc==origin,'attestation form escaped provider')
  data=urllib.parse.urlencode({'username':username,'password':identity.external.provider_browser_password(c,username),'credentialId':''}).encode()
  status,raw,headers=identity.external.browser_request(client,urllib.request.Request(action,data=data,headers={'Content-Type':'application/x-www-form-urlencoded'}));submitted=True
  identity.check(status in (302,303) and headers.get('Location'),'attestation provider password failed');url=urllib.parse.urljoin(action,headers['Location'])
 else:raise identity.IdentityBlocked('attestation redirect budget exhausted')
 token_path=urllib.parse.urlsplit(discovery['token_endpoint']).path
 tokens=identity.provider_json(c,token_path,'POST',{'grant_type':'authorization_code','client_id':client_id,'client_secret':source['secret'],'code':code,'redirect_uri':redirect,'code_verifier':verifier})
 token=tokens['id_token']
 def unique(pairs):
  result={}
  for key,value in pairs:
   identity.check(key not in result,'duplicate JWT claim/header key: '+key);result[key]=value
  return result
 for segment in token.split('.')[:2]:json.loads(base64.urlsafe_b64decode(segment+'='*((4-len(segment)%4)%4)),object_pairs_hook=unique)
 header=jwt.get_unverified_header(token)
 identity.check(header.get('alg')=='RS256' and header.get('kid'),'owned provider RS256/JWKS signature required')
 keys=identity.provider_json(c,urllib.parse.urlsplit(discovery['jwks_uri']).path)['keys'];key=next(k for k in keys if k.get('kid')==header['kid'])
 claims=jwt.decode(token,RSAAlgorithm.from_jwk(json.dumps(key)),algorithms=['RS256'],audience=expected_audience or client_id,issuer=issuer,options={'require':['iss','aud','exp','iat','sub','nonce']})
 identity.check(claims['nonce']==nonce,'provider attestation nonce mismatch')
 if proofs is not None:proofs.append({'jwt_sha256':hashlib.sha256(token.encode()).hexdigest(),'jwks_key_sha256':hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest(),'algorithm':header['alg'],'key_id':header['kid'],'signature_verified':True,'issuer_verified':claims['iss']==issuer,'audience_verified':expected_audience or client_id,'expiry_verified':claims['exp']>time.time(),'nonce_verified':claims['nonce']==nonce,'nonce_sha256':hashlib.sha256(nonce.encode()).hexdigest(),'duplicate_claim_keys':False,'claims':{k:claims[k] for k in ['iss','aud','exp','iat','sub','email','email_verified','name','actor_type','department_codes','district_codes','roles'] if k in claims}})
 return claims

@contextmanager
def mapper_variant(context_file,username,variant,base_url=None):
 if variant not in ('missing-claim','disallowed-actor','invalid-audience'):raise identity.IdentityBlocked('unsupported provider mapper variant')
 c=identity.owned_context(context_file);admin=c.get('identity_admin')
 if not admin:raise identity.IdentityBlocked('owned provider administrator absent')
 token=identity.provider_json(c,'/realms/master/protocol/openid-connect/token','POST',{'grant_type':'password','client_id':'admin-cli',**admin})['access_token']
 client_id=c['env']['OIDC_CLIENT_ID'];clients=admin_call(c,token,'/admin/realms/city311/clients?'+urllib.parse.urlencode({'clientId':client_id}))
 identity.check(len(clients)==1,'unique owned client required')
 path='/admin/realms/city311/clients/'+clients[0]['id']+'/protocol-mappers/models'
 original_mappers=admin_call(c,token,path)
 name='roles' if variant=='missing-claim' else 'actor_type' if variant=='disallowed-actor' else 'oauth-audience'
 matches=[m for m in original_mappers if m.get('name')==name];identity.check(len(matches)==1,'unique target mapper required')
 original=matches[0];modified=copy.deepcopy(original)
 proofs=[];proof={'schema':'real-provider-mapper-proof-v1','variant':variant,'target_validated':False,'configuration_restored':False,'attestations':proofs}
 baseline=provider_attestation(c,username,proofs=proofs,base_url=base_url)
 if variant=='missing-claim':modified['config']['id.token.claim']='false'
 elif variant=='disallowed-actor':
  modified['protocolMapper']='oidc-hardcoded-claim-mapper';modified['config']={'claim.name':'actor_type','claim.value':'contractor','jsonType.label':'String','id.token.claim':'true','access.token.claim':'false','userinfo.token.claim':'false'}
 else:
  modified['protocolMapper']='oidc-hardcoded-claim-mapper';modified['config']={'claim.name':'aud','claim.value':'fixture-wrong-audience','jsonType.label':'String','id.token.claim':'true','access.token.claim':'false','userinfo.token.claim':'false'}
 target=path+'/'+original['id']
 try:
  admin_call(c,token,target,'PUT',modified)
  observed=provider_attestation(c,username,'fixture-wrong-audience' if variant=='invalid-audience' else None,proofs,base_url=base_url)
  claim='roles' if variant=='missing-claim' else 'actor_type' if variant=='disallowed-actor' else 'aud'
  if variant=='missing-claim':identity.check(claim not in observed,'provider did not omit required roles claim')
  elif variant=='disallowed-actor':identity.check(observed[claim]=='contractor','provider did not issue disallowed actor claim')
  else:identity.check(observed[claim]=='fixture-wrong-audience','provider audience still includes original accepted client')
  for key in ['iss','aud','sub','email','email_verified','name','actor_type','department_codes','district_codes','roles']:
   if key!=claim:identity.check(observed.get(key)==baseline.get(key),'provider variant confounded claim: '+key)
  proof['target_claim']=claim;proof['target_validated']=True;proof['other_identity_claims_equal']=True
  yield
 finally:
  admin_call(c,token,target,'PUT',original)
  restored=admin_call(c,token,target)
  proof['configuration_restored']=restored['protocolMapper']==original['protocolMapper'] and restored['config']==original['config']
  proof['original_mapper_sha256']=hashlib.sha256(json.dumps(original,sort_keys=True).encode()).hexdigest()
  proof['restored_mapper_sha256']=hashlib.sha256(json.dumps(restored,sort_keys=True).encode()).hexdigest()
  output=identity.Path(context_file).parent/'identity-mapper-proofs';output.mkdir(parents=True,exist_ok=True)
  (output/(variant+'.json')).write_text(json.dumps(proof,indent=2))
  identity.check(proof['configuration_restored'],'provider mapper restoration failed')
