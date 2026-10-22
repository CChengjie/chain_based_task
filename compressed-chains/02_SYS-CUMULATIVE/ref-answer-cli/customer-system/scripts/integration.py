#!/usr/bin/env python3
"""Real HTTP integration checks. Uses only the supplied City services."""
import argparse, base64, http.cookiejar, json, os, socket, time, urllib.request, urllib.parse, urllib.error
from html.parser import HTMLParser
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument("--env-file", required=True)
parser.add_argument("--federation", action="store_true")
args=parser.parse_args()
env=dict(line.split("=",1) for line in Path(args.env_file).read_text().splitlines() if line and not line.startswith("#"))
base=env["APP_BASE_URL"]
# Process-local DNS mapping for the supplied development identity origin.
resolve=socket.getaddrinfo
def local_dns(host,*a,**kw):
    if host in ("identity.city.example","mail.city.example"): host="127.0.0.1"
    return resolve(host,*a,**kw)
socket.getaddrinfo=local_dns

class Client:
    def __init__(self):
        self.jar=http.cookiejar.CookieJar()
        self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(self.jar))
    def request(self,method,path,data=None,headers=None,expected=200,raw=False):
        headers=dict(headers or {})
        if isinstance(data,dict):
            data=json.dumps(data).encode(); headers["Content-Type"]="application/json"
        req=urllib.request.Request(path if path.startswith("http") else base+path,data,headers,method=method)
        try: response=self.opener.open(req,timeout=10)
        except urllib.error.HTTPError as e: response=e
        body=response.read()
        assert response.status==expected, (method,path,response.status,body[:300])
        if raw:return body,response
        return json.loads(body)
    def login(self,name,password=None):
        return self.request("POST","/api/v1/session",{"login_identifier":name,"password":password or env["SEED_STAFF_PASSWORD"]})

def check(name,fn):
    fn();print("PASS",name,flush=True)

public=Client();admin=Client();agent=Client();resident=Client()
deadline=time.monotonic()+120
while True:
    try: public.request("GET","/healthz");break
    except Exception:
        if time.monotonic()>deadline:raise
        time.sleep(.5)
check("health",lambda: public.request("GET","/healthz"))
admin.login("platform.admin");agent.login("streets.agent");resident.login("rosa.alvarez")
def account_checks():
    accounts=admin.request("GET","/api/v1/admin/accounts")["items"]
    assert len(accounts)>=8
    assert resident.request("GET","/api/v1/account/profile")["preferred_language"] in ("ES","VI")
    agent.request("GET","/api/v1/admin/identity",expected=403)
    public.request("GET","/api/v1/account/profile",expected=401)
    resident.request("PATCH","/api/v1/account/profile",{"display_name":"Rosa Alvarez"})
    resident.request("PATCH","/api/v1/preferences/language",{"language":"VI"})
    assert resident.request("GET","/api/v1/public/help/report_creation")["content_language"]=="EN"
    vocab=public.request("GET","/api/v1/public/vocabularies")["vocabularies"]
    assert len(vocab["actor_role"])==5 and len(vocab["service_request_status"])==8
check("accounts, authorization, preference and vocabularies",account_checks)

def content_checks():
    rec=admin.request("GET","/api/v1/admin/content/HOME")
    v=rec["version"]
    admin.request("PATCH","/api/v1/admin/content/HOME",{"EN":"Integration published content"},expected=428)
    admin.request("PATCH","/api/v1/admin/content/HOME",{"EN":"Integration published content"},headers={"If-Match":f'"{v}"'})
    rec=admin.request("GET","/api/v1/admin/content/HOME")
    preview=admin.request("POST","/api/v1/admin/content/HOME/preview")
    assert preview["preview_version"]==rec["version"]+1
    admin.request("POST","/api/v1/admin/content/HOME/publish",headers={"If-Match":f'"{rec["version"]}"'})
    assert public.request("GET","/api/v1/public/content/HOME")["content"]=="Integration published content"
    help_rec=admin.request("GET","/api/v1/admin/help/staff_triage")
    assert help_rec["published"]["EN"]
    admin.request("PATCH","/api/v1/admin/help/staff_triage",{"EN":"Stored new help"},headers={"If-Match":f'"{help_rec["version"]}"'})
    rec=admin.request("GET","/api/v1/admin/help/staff_triage")
    admin.request("POST","/api/v1/admin/help/staff_triage/publish",headers={"If-Match":f'"{rec["version"]}"'})
    assert public.request("GET","/api/v1/public/help/staff_triage")["content"]=="Stored new help"
check("draft, preview, publication, persisted help",content_checks)

def mail_checks():
    message={"recipients":["integration@resident.example"],"subject":"SYS integration mail","text_body":"A real authenticated TLS message","html_body":'<p onclick="x()">Hello<script>x()</script></p>'}
    preview=agent.request("POST","/api/v1/staff/mail/preview",message)
    assert preview["html_body"]=="<p>Hellox()</p>"
    key="integration-"+str(time.time_ns())
    first=agent.request("POST","/api/v1/staff/mail",message,{"Idempotency-Key":key},202)
    again=agent.request("POST","/api/v1/staff/mail",message,{"Idempotency-Key":key},202)
    assert first["delivery_id"]==again["delivery_id"]
    deadline=time.monotonic()+25
    while time.monotonic()<deadline:
        record=agent.request("GET","/api/v1/staff/mail/"+first["delivery_id"])
        if record["state"]!="PENDING":break
        time.sleep(.2)
    assert record["state"]=="ACCEPTED",record
    captured=public.request("GET","http://127.0.0.1:18025/api/v1/messages")
    assert any(m["Subject"]=="SYS integration mail" for m in captured["messages"])
check("SMTP STARTTLS authentication, delivery, replay and City observation",mail_checks)

def attachment_checks():
    boundary="CITY311TESTBOUNDARY";body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="evidence.txt"\r\nContent-Type: text/plain\r\n\r\nprivate file\r\n--{boundary}--\r\n').encode()
    staged=resident.request("POST","/api/v1/portal/attachments",body,{"Content-Type":"multipart/form-data; boundary="+boundary},201)
    path="/api/v1/attachments/"+staged["attachment_id"]
    downloaded=resident.request("GET",path)
    assert base64.b64decode(downloaded["body"])==b"private file"
    agent.request("GET",path,expected=403)
    account=resident.request("GET","/api/v1/session")["actor_id"]
    admin.request("PATCH","/api/v1/admin/accounts/"+account,{"active":False})
    resident.request("GET",path,expected=401)
    admin.request("PATCH","/api/v1/admin/accounts/"+account,{"active":True})
    resident.login("rosa.alvarez")
check("attachment bytes, ownership, active-state reauthorization",attachment_checks)

def export_checks():
    data,_=admin.request("POST","/api/v1/staff/contact-email-export",raw=True)
    assert data.startswith(b"email,display_name,contact_category,preferred_language\r\n")
    assert b"linh.tran" not in data and data.endswith(b"\r\n")
    data,_=admin.request("POST","/api/v1/staff/audit-events/export",raw=True)
    assert data.startswith(b"event_id,entity_type,entity_id,event_type,actor_type,actor_id,occurred_at,source_channel,before_values,after_values,correlation_id\r\n")
    assert b"password_hash" not in data
    agent.request("POST","/api/v1/staff/audit-events/export",expected=403)
check("scope, audit and exact CSV schemas",export_checks)
def identity_admin_checks():
    config=admin.request("GET","/api/v1/admin/identity")
    assert config["oidc"]["client_secret_configured"] is True
    admin.request("PATCH","/api/v1/admin/identity",{"oidc":{"enabled":False}},headers={"If-Match":f'"{config["version"]}"'})
    public.request("GET","/api/v1/auth/oidc/start",expected=403)
    current=admin.request("GET","/api/v1/admin/identity")
    admin.request("PATCH","/api/v1/admin/identity",{"oidc":{"enabled":True}},headers={"If-Match":f'"{current["version"]}"'})
    records=admin.request("GET","/api/v1/admin/integrations")["items"]
    assert sorted(r["kind"] for r in records)==["IDENTITY","MAIL"]
    issued=admin.request("POST","/api/v1/admin/integrations/mail/rotate")
    assert issued["rotated"]
    later=admin.request("GET","/api/v1/admin/integrations/mail")
    assert "credential" not in later
    if "credential" in issued: assert issued["credential"] not in json.dumps(later)
check("identity concurrency, enablement, integrations and one-time rotation",identity_admin_checks)


class Form(HTMLParser):
    def __init__(self):super().__init__();self.action=None;self.fields={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="form" and self.action is None:self.action=a.get("action")
        if tag=="input" and a.get("name"):self.fields[a["name"]]=a.get("value","")
def federated(provider,username,expected=200):
    client=Client()
    page,response=client.request("GET","/api/v1/auth/"+provider+"/start",raw=True)
    form=Form();form.feed(page.decode())
    assert form.action,"login form missing"
    form.fields.update(username=username,password=os.environ["CITY_FEDERATED_PASSWORD"])
    page,response=client.request("POST",form.action,urllib.parse.urlencode(form.fields).encode(),{"Content-Type":"application/x-www-form-urlencoded"},expected=expected,raw=True)
    if expected!=200:
        assert json.loads(page)["error"]=="UNAUTHENTICATED"
        assert client.request("GET","/api/v1/session")["actor_id"] is None
        return
    if provider=="saml":
        form=Form();form.feed(page.decode())
        assert "SAMLResponse" in form.fields,"SAML response missing"
        page,response=client.request("POST",form.action,urllib.parse.urlencode(form.fields).encode(),{"Content-Type":"application/x-www-form-urlencoded"},raw=True)
    result=json.loads(page)
    if result.get("link_pending"):
        result=client.request("POST","/api/v1/auth/account-link/confirm",{"link_token":result["link_token"]})
    assert result["actor_id"],result
    client.request("DELETE","/api/v1/session")
    assert client.request("GET","/api/v1/session")["actor_id"] is None
if args.federation:
    check("OIDC authorization code, PKCE, real signed token and logout",lambda:federated("oidc","federated.agent"))
    check("OIDC matching-email explicit account linking",lambda:federated("oidc","federated.manager"))
    check("SAML signed assertion, persistent NameID and logout",lambda:federated("saml","federated.agent"))
    check("unverified federated email refuses session",lambda:federated("oidc","federated.unverified",401))
    public.request("GET","/api/v1/auth/oidc/callback?state=unknown&code=invalid",expected=401)
    public.request("POST","/api/v1/auth/saml/callback",b"RelayState=unknown&SAMLResponse=invalid",{"Content-Type":"application/x-www-form-urlencoded"},401)
    print("PASS invalid federation callbacks rejected",flush=True)
print("ALL INTEGRATION CHECKS PASSED",flush=True)
