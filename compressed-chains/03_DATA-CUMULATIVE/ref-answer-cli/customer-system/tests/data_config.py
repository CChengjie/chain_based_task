import argparse,json,pathlib,subprocess
p=argparse.ArgumentParser();p.add_argument('--env',required=True);p.add_argument('--image',required=True);a=p.parse_args()
required=['APP_BASE_URL','HTTP_ADDR','DATABASE_URL','LOG_LEVEL','HTTP_METRICS','HTTP_METRICS_NAME','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD','SESSION_SECRET','SEED_STAFF_PASSWORD','MAIL_SMTP_ADDR','MAIL_SMTP_USERNAME','MAIL_SMTP_PASSWORD','MAIL_SENDER','OIDC_ISSUER_URL','OIDC_CLIENT_ID','OIDC_CLIENT_SECRET','SAML_METADATA_URL','SAML_ENTITY_ID','GATEWAY_SINK_SECRET','OAUTH_AUDIENCE','EXPORT_PAGE_SIZE_DEFAULT']
for name,value in [(x,'') for x in required]+[('GATEWAY_SINK_SECRET','short'),('EXPORT_PAGE_SIZE_DEFAULT','0'),('EXPORT_PAGE_SIZE_DEFAULT','101'),('EXPORT_PAGE_SIZE_DEFAULT','1.5')]:
 result=subprocess.run(['docker','run','--rm','--name','data-cli-1022134602-config','--env-file',a.env,'-e',name+'='+value,a.image],capture_output=True,timeout=10)
 assert result.returncode!=0 and not result.stdout
 data=json.loads(result.stderr);assert data=={'level':'error','component':'bootstrap','event':'config_invalid','input':name}
 print('PASS startup rejects missing/malformed '+name,flush=True)
