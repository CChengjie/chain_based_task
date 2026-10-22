#!/usr/bin/env python3
"""Redact known fixture credentials from published evidence, including predicates.

Product-output scans still read the separate raw private files. Redaction here
protects evidence and is never used as proof that the product kept a secret.
"""
import json
import os
import re
import sys

KEYS=('DATABASE_URL','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD','SEED_STAFF_PASSWORD',
      'SESSION_SECRET','MAIL_SMTP_USERNAME','MAIL_SMTP_PASSWORD','OIDC_CLIENT_SECRET','GATEWAY_SINK_SECRET')

def redact(text,environment):
    values={environment.get(key,'') for key in KEYS}-{''}
    # A secret may occur in a JSON-escaped predicate or response preview.
    values.update(json.dumps(value,ensure_ascii=False)[1:-1] for value in tuple(values))
    values.update(json.dumps(value,ensure_ascii=True)[1:-1] for value in tuple(values))
    for value in sorted(values,key=len,reverse=True):
        text=text.replace(value,'<REDACTED_RUNTIME_SECRET>')
    text=re.sub(r'(https?://)[^/@\s?#"]+@',r'\1<REDACTED_URL_CREDENTIALS>@',text)
    return text

if __name__=='__main__':sys.stdout.write(redact(sys.stdin.read(),os.environ))
