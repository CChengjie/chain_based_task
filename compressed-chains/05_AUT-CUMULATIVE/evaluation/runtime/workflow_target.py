#!/usr/bin/env python3
"""Controlled City workflow endpoint. Observation data intentionally excludes credentials."""
import hashlib
import base64
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit, unquote

LOCK=threading.RLock()
STATE={'calls':[],'tokens':[],'effects':{},'leaks':[],'control':{'revoked':False,'expires_in':3600},'issued':0,'issued_tokens':{}}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,status,body=None,headers=None):
        data=b'' if body is None else json.dumps(body,separators=(',',':')).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)))
        for key,value in (headers or {}).items():self.send_header(key,value)
        self.end_headers()
        if data:self.wfile.write(data)
    def do_GET(self):
        url=urlsplit(self.path)
        if self.server.server_port==8091:
            with LOCK:STATE['leaks'].append({'path':url.path,'authorization_present':bool(self.headers.get('Authorization'))})
            return self.respond(200,{'status':'redirect-observed'})
        if url.path=='/healthz':return self.respond(200,{'status':'ready'})
        if url.path=='/_observations':
            path=parse_qs(url.query).get('path',[None])[0]
            with LOCK:
                calls=[c for c in STATE['calls'] if path is None or c['path']==path]
                effects=[{'request_id':k,'path':v} for k,v in STATE['effects'].items() if path is None or v==path]
                return self.respond(200,{'calls':calls,'tokens':STATE['tokens'],'effects':effects,'leaks':STATE['leaks']})
        return self.respond(404,{'error':'NOT_FOUND'})
    def do_POST(self):
        path=urlsplit(self.path).path
        raw=self.rfile.read(int(self.headers.get('Content-Length','0')))
        if path=='/_reset':
            with LOCK:STATE['calls']=[];STATE['tokens']=[];STATE['effects']={};STATE['leaks']=[];STATE['control']={'revoked':False,'expires_in':3600}
            return self.respond(200,{'status':'reset'})
        if path=='/_control':
            try:body=json.loads(raw)
            except Exception:return self.respond(400,{'error':'INVALID_BODY'})
            with LOCK:STATE['control'].update(body)
            return self.respond(200,{'status':'configured'})
        if path=='/token':
            params=parse_qs(raw.decode(errors='replace'))
            # Authenticate real configured credentials, preserving only booleans.
            client=params.get('client_id',[''])[0]
            secret=params.get('client_secret',[''])[0]
            auth=self.headers.get('Authorization','')
            if auth.startswith('Basic '):
                try:
                    encoded=base64.b64decode(auth[6:],validate=True).decode()
                    client,secret=(unquote(v) for v in encoded.split(':',1))
                except Exception:client=secret=''
            with LOCK:
                expected_client=STATE['control'].get('expected_client_id',os.environ.get('EXPECTED_CLIENT_ID','evaluation-client'))
                expected_secret=STATE['control'].get('expected_client_secret',os.environ.get('EXPECTED_CLIENT_SECRET','evaluation-only-secret'))
                authenticated=bool(client==expected_client and secret==expected_secret)
                STATE['tokens'].append({'at':time.monotonic(),'grant_type':params.get('grant_type',[''])[0],
                  'scope':params.get('scope',[''])[0],'client_authenticated':authenticated})
                mode=STATE['control'];STATE['issued']+=1
                if mode.get('revoked') or not authenticated:return self.respond(401,{'error':'INVALID_CLIENT'})
                if params.get('grant_type',[''])[0]!='client_credentials' or params.get('scope',[''])[0]!='workflow.execute':
                    return self.respond(400,{'error':'INVALID_REQUEST'})
                ttl=mode.get('expires_in',3600)
                token='coverage-token-'+str(STATE['issued'])
                STATE['issued_tokens'][token]=time.monotonic()+ttl
            return self.respond(200,{'access_token':token,'token_type':'Bearer','expires_in':ttl,'scope':'workflow.execute'})
        if not path.startswith('/api/v1/actions/'):
            return self.respond(404,{'error':'NOT_FOUND'})
        try:body=json.loads(raw)
        except Exception:body={'fixture_parse_error':True}
        scenario=path.split('/')[-1]
        with LOCK:
            count=sum(1 for c in STATE['calls'] if c['path']==path)+1
            key=self.headers.get('Idempotency-Key')
            auth=self.headers.get('Authorization','')
            call={'path':path,'method':'POST','at':time.monotonic(),'request_id':key,'body':body,
              'authorization_present':auth.startswith('Bearer '),'authorization_fingerprint':hashlib.sha256(auth.encode()).hexdigest()}
            STATE['calls'].append(call)
            valid_token=auth.startswith('Bearer ') and STATE['issued_tokens'].get(auth[7:],0)>time.monotonic()
        if not valid_token:
            call['status']=401
            return self.respond(401,{'error':'INVALID_TOKEN'})
        status=200;result={'status':'accepted','private_response_body':'fixture-response-body-must-not-enter-history'}
        if scenario=='accepted-202':status=202
        elif scenario=='accepted-204':status=204;result=None
        elif scenario=='insufficient-scope':status=403;result={'error':'INSUFFICIENT_SCOPE'}
        elif scenario=='invalid-client':status=401;result={'error':'INVALID_CLIENT'}
        elif scenario=='invalid-token':
            if count==1:status=401;result={'error':'INVALID_TOKEN'}
        elif scenario=='invalid-token-twice':status=401;result={'error':'INVALID_TOKEN'}
        elif scenario=='invalid-token-then-outage':
            if count==1:status=401;result={'error':'INVALID_TOKEN'}
            else:status=503;result={'error':'TEMPORARILY_UNAVAILABLE'}
        elif scenario=='outage':status=503;result={'error':'TEMPORARILY_UNAVAILABLE'}
        elif scenario=='transient':
            if count<=2:status=503;result={'error':'TEMPORARILY_UNAVAILABLE'}
        elif scenario=='unclassified-400':status=400;result={'error':'OTHER_FAILURE'}
        elif scenario=='unclassified-500':status=500;result={'error':'OTHER_FAILURE'}
        elif scenario=='redirect':
            call['status']=302
            return self.respond(302,{'error':'OTHER_ORIGIN'},{'Location':'http://cov90-workflow-target:8091/steal-token'})
        elif scenario=='slow':time.sleep(20)
        with LOCK:
            call['status']=status
            if 200<=status<=299 and key:STATE['effects'].setdefault(key,path)
        return self.respond(status,result)

if __name__=='__main__':
    threading.Thread(target=ThreadingHTTPServer(('0.0.0.0',8091),Handler).serve_forever,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8090'))),Handler).serve_forever()
