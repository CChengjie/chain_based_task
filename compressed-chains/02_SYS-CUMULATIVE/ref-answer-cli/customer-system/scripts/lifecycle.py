#!/usr/bin/env python3
"""Bounded lifecycle checks against explicitly named test Compose projects."""
import argparse,base64,http.cookiejar,json,pathlib,subprocess,time,urllib.request,urllib.error
p=argparse.ArgumentParser()
p.add_argument("--env-file",required=True)
p.add_argument("--city-compose",required=True)
p.add_argument("--product-project",required=True)
p.add_argument("--city-project",required=True)
a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
envfile=pathlib.Path(a.env_file).resolve()
cityfile=pathlib.Path(a.city_compose).resolve()
env=dict(line.split("=",1) for line in envfile.read_text().splitlines() if line and not line.startswith("#"))
base=env["APP_BASE_URL"]
def compose(which,*args):
    project=a.product_project if which=="product" else a.city_project
    file=root/"docker-compose.yml" if which=="product" else cityfile
    return subprocess.run(["docker","compose","-p",project,"--env-file",str(envfile),"-f",str(file),*args],capture_output=True,text=True,timeout=60,check=True).stdout
jar=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar))
def req(method,path,data=None,headers=None,expected=200):
    h=dict(headers or {})
    if data is not None:data=json.dumps(data).encode();h["Content-Type"]="application/json"
    r=urllib.request.Request(base+path,data,h,method=method)
    try:response=op.open(r,timeout=6)
    except urllib.error.HTTPError as e:response=e
    body=response.read()
    assert response.status==expected,(path,response.status,body[:200])
    return json.loads(body)
def wait_health(limit=120):
    end=time.monotonic()+limit
    while time.monotonic()<end:
        try:req("GET","/healthz");return
        except Exception:time.sleep(.5)
    raise AssertionError("health timeout")
wait_health()
login=req("POST","/api/v1/session",{"login_identifier":"platform.admin","password":env["SEED_STAFF_PASSWORD"]})
account_id=login["actor_id"]
before=req("GET","/api/v1/admin/content/HOME")
req("POST","/api/v1/store/migrations")
assert req("GET","/api/v1/admin/content/HOME")==before
print("PASS repeat provisioning preserves content and identity",flush=True)

compose("product","up","-d","--force-recreate","application")
wait_health()
assert req("GET","/api/v1/session")["actor_id"]==account_id
assert req("GET","/api/v1/admin/content/HOME")==before
print("PASS application recreation preserves IDs, session, draft, publication and timestamps",flush=True)

try:
    compose("city","stop","mail")
    start=time.monotonic()
    msg={"recipients":["outage@resident.example"],"subject":"Outage test","text_body":"Recorded during outage"}
    sent=req("POST","/api/v1/staff/mail",msg,{"Idempotency-Key":"outage-"+str(time.time_ns())},202)
    while time.monotonic()-start<28:
        failed=req("GET","/api/v1/staff/mail/"+sent["delivery_id"])
        if failed["state"]=="FAILED":break
        time.sleep(.25)
    assert failed["state"]=="FAILED" and failed["attempts"]==3,failed
    req("GET","/healthz")
    print("PASS mail outage: accepted, retained, three attempts, FAILED within 30 seconds; health remains OK",flush=True)
finally:compose("city","start","mail")
assert req("GET","/api/v1/staff/mail/"+sent["delivery_id"])["state"]=="FAILED"
sent=req("POST","/api/v1/staff/mail",msg,{"Idempotency-Key":"recovered-"+str(time.time_ns())},202)
end=time.monotonic()+25
while time.monotonic()<end:
    rec=req("GET","/api/v1/staff/mail/"+sent["delivery_id"])
    if rec["state"]!="PENDING":break
    time.sleep(.25)
assert rec["state"]=="ACCEPTED",rec
print("PASS old failed mail readable after recovery; new key delivers",flush=True)

try:
    compose("city","stop","identity")
    started=time.monotonic()
    for path in ("/api/v1/auth/oidc/start","/api/v1/auth/saml/start"):
        failure=req("GET",path,expected=503)
        assert failure["error"]=="TEMPORARILY_UNAVAILABLE" and failure["retryable"]
    assert time.monotonic()-started<30
    req("GET","/healthz")
    print("PASS identity outage typed 503 within 30 seconds; healthy process retained",flush=True)
finally:compose("city","start","identity")

try:
    compose("product","stop","postgresql")
    failure=req("GET","/healthz",expected=503)
    assert failure["retryable"] and "database" in failure["message"]
    assert not any(env[k] in json.dumps(failure) for k in ("DATABASE_URL","POSTGRES_PASSWORD"))
    req("GET","/api/v1/account/profile",expected=503)
    print("PASS database outage typed errors and no credential leakage",flush=True)
finally:compose("product","start","postgresql")
started=time.monotonic();wait_health()
assert time.monotonic()-started<120
print("PASS database recovery within 120 seconds",flush=True)

# Metrics and request logs must never expose caller paths, bodies, or runtime secrets.
req("GET","/api/v1/nonexistent-private-sentinel?token=private-query-sentinel",expected=404)
req("PATCH","/api/v1/account/profile",{"display_name":"PrivateBodySentinel"})
auth=base64.b64encode((env["HTTP_METRICS_USERNAME"]+":"+env["HTTP_METRICS_PASSWORD"]).encode()).decode()
response=op.open(urllib.request.Request(base+"/metrics",headers={"Authorization":"Basic "+auth}),timeout=5)
metrics=response.read().decode()
logs=compose("product","logs","--no-color","application")
for marker in ["nonexistent-private-sentinel","private-query-sentinel","PrivateBodySentinel"]+[env[k] for k in ("DATABASE_URL","POSTGRES_PASSWORD","SESSION_SECRET","SEED_STAFF_PASSWORD","MAIL_SMTP_PASSWORD","OIDC_CLIENT_SECRET","HTTP_METRICS_PASSWORD")]:
    assert marker not in logs and marker not in metrics,"observability leaked sensitive value"
req("PATCH","/api/v1/account/profile",{"display_name":"Jordan Ellis"})
print("PASS bounded metrics and structured logs exclude sentinel content and runtime secrets",flush=True)

started=time.monotonic();compose("product","stop","-t","10","application")
assert time.monotonic()-started<10
compose("product","start","application");wait_health()
assert req("GET","/api/v1/session")["actor_id"]==account_id
print("PASS graceful SIGTERM under 10 seconds and session survives restart",flush=True)
print("ALL LIFECYCLE CHECKS PASSED",flush=True)
