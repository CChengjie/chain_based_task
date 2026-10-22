#!/usr/bin/env python3
import argparse,json,pathlib,subprocess
p=argparse.ArgumentParser();p.add_argument("--env-file",required=True);p.add_argument("--project",required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
envfile=pathlib.Path(a.env_file).resolve()
env=dict(x.split("=",1) for x in envfile.read_text().splitlines() if x and not x.startswith("#"))
active="APP_BASE_URL HTTP_ADDR DATABASE_URL LOG_LEVEL HTTP_METRICS HTTP_METRICS_NAME HTTP_METRICS_USERNAME HTTP_METRICS_PASSWORD SESSION_SECRET SEED_STAFF_PASSWORD MAIL_SMTP_ADDR MAIL_SMTP_USERNAME MAIL_SMTP_PASSWORD MAIL_SENDER OIDC_ISSUER_URL OIDC_CLIENT_ID OIDC_CLIENT_SECRET SAML_METADATA_URL SAML_ENTITY_ID".split()
base=["docker","compose","-p",a.project,"--env-file",str(envfile),"-f",str(root/"docker-compose.yml"),"run","--rm","--no-deps","-T"]
for key in active:
 r=subprocess.run(base+["-e",key+"=","application"],capture_output=True,text=True,timeout=20)
 assert r.returncode!=0,key+" incorrectly started"
 events=[]
 for line in (r.stdout+"\n"+r.stderr).splitlines():
  try:events.append(json.loads(line))
  except ValueError:pass
 matches=[e for e in events if e.get("event")=="config_invalid" and e.get("input")==key]
 assert len(matches)==1 and matches[0]["level"]=="error" and matches[0]["component"]=="bootstrap",key
 diagnostic=json.dumps(matches)
 assert all(env[k] not in diagnostic for k in ["SESSION_SECRET","SEED_STAFF_PASSWORD","MAIL_SMTP_PASSWORD","OIDC_CLIENT_SECRET","HTTP_METRICS_PASSWORD","DATABASE_URL"]),key
 print("PASS missing input exits with redacted diagnostic:",key,flush=True)
r=subprocess.run(base+["application","version"],capture_output=True,text=True,timeout=20,check=True)
assert r.stdout.strip()==env["BUILD_VERSION"]
print("PASS compiled release identity",flush=True)
