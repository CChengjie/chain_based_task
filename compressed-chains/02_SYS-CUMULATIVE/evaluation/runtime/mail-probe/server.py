#!/usr/bin/env python3
"""Evaluator-owned SMTP protocol fixture; receipts never contain AUTH or DATA."""
import base64
import hmac
import hashlib
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import socketserver
import ssl
import threading
import time

LOCK=threading.Lock()
EVENTS=[]
MODE=250
TLS=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
TLS.load_cert_chain('/certs/mail.crt','/certs/mail.key')

class SMTP(socketserver.StreamRequestHandler):
    def setup(self):
        self.request.settimeout(15)
        super().setup()
    def handle(self):
        with LOCK:
            mode=MODE
            event={'connection':len(EVENTS)+1,'started':time.monotonic(),'tls':False,'authenticated':False,'accepted':False,'replies':[]}
            EVENTS.append(event)
        def reply(code,message='City evaluator SMTP'):
            self.wfile.write((str(code)+' '+message+'\r\n').encode());self.wfile.flush()
            with LOCK:event['replies'].append({'code':code,'at':time.monotonic()})
        def line():
            value=self.rfile.readline(65537)
            if not value or len(value)>65536:raise EOFError()
            return value.rstrip(b'\r\n')
        def decode(value):
            try:return base64.b64decode(value,validate=True)
            except ValueError:return b''
        try:
            reply(220)
            while True:
                command,*rest=line().split(b' ',1);command=command.upper();argument=rest[0] if rest else b''
                if command in (b'EHLO',b'HELO'):
                    self.wfile.write(b'250-city-evaluator\r\n')
                    self.wfile.write(b'250 AUTH PLAIN LOGIN\r\n' if event['tls'] else b'250 STARTTLS\r\n');self.wfile.flush()
                elif command==b'STARTTLS' and not event['tls']:
                    reply(220,'Begin TLS')
                    self.request=TLS.wrap_socket(self.request,server_side=True)
                    self.rfile=self.request.makefile('rb');self.wfile=self.request.makefile('wb')
                    with LOCK:event['tls']=True
                elif command==b'AUTH' and event['tls']:
                    method,*values=argument.split(b' ',1)
                    if method.upper()==b'PLAIN':
                        if not values:reply(334,'')
                        parts=decode(values[0] if values else line()).split(b'\0')
                        username,password=parts[-2:] if len(parts)>=2 else (b'',b'')
                    elif method.upper()==b'LOGIN':
                        if not values:reply(334,base64.b64encode(b'Username:').decode())
                        username=decode(values[0] if values else line());reply(334,base64.b64encode(b'Password:').decode());password=decode(line())
                    else:reply(504);continue
                    valid=hmac.compare_digest(username,os.environ['MAIL_SMTP_USERNAME'].encode()) and hmac.compare_digest(password,os.environ['MAIL_SMTP_PASSWORD'].encode())
                    with LOCK:event['authenticated']=valid
                    reply(235 if valid else 535)
                elif command in (b'MAIL',b'RCPT',b'DATA'):
                    if command==b'MAIL':
                        with LOCK:
                            mode=MODE
                            # SMTP pooling is permitted. A logical send on an
                            # existing TLS session starts a fresh observed attempt.
                            if event['accepted'] or event not in EVENTS:
                                event={'connection':len(EVENTS)+1,'started':time.monotonic(),'tls':event['tls'],'authenticated':event['authenticated'],'accepted':False,'replies':[]}
                                EVENTS.append(event)
                    if not event['tls'] or not event['authenticated']:reply(530);continue
                    if command==b'RCPT':
                        match=re.search(rb'<([^>]+)>',argument)
                        if match:
                            with LOCK:event.setdefault('recipient_sha256',[]).append(hashlib.sha256(match.group(1).lower()).hexdigest())
                        if mode in (421,451,550,553):reply(mode);return
                    if command!=b'DATA':reply(250);continue
                    reply(354,'End with dot')
                    size=0
                    while True:
                        value=line()
                        if value==b'.':break
                        size+=len(value)
                        if size>10*1024*1024:reply(552);return
                    with LOCK:event['accepted']=True;event['data_bytes']=size
                    reply(250)
                elif command==b'QUIT':reply(221);return
                elif command==b'RSET':reply(250)
                elif command==b'NOOP':reply(250)
                else:reply(500)
        except (EOFError,OSError,ssl.SSLError):
            pass

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address=True
    daemon_threads=True
    def handle_error(self,*args):pass

class HTTP(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,status,body):
        self.send_response(status);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(body).encode())
    def do_GET(self):
        if self.path!='/events':self.respond(404,{});return
        with LOCK:result={'mode':MODE,'events':list(EVENTS)}
        self.respond(200,result)
    def do_POST(self):
        global MODE
        if self.path!='/mode':self.respond(404,{});return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=64:raise ValueError()
            mode=json.loads(self.rfile.read(size))['code']
            if type(mode) is not int or mode not in (250,421,451,550,553):raise ValueError()
        except (ValueError,KeyError):self.respond(422,{});return
        with LOCK:MODE=mode;EVENTS.clear()
        self.respond(200,{'mode':mode})

if __name__=='__main__':
    smtp=Server(('0.0.0.0',1025),SMTP)
    threading.Thread(target=smtp.serve_forever,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',8025),HTTP).serve_forever()
