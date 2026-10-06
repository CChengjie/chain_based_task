#!/usr/bin/env python3
"""Mask exact SMTP credential values from owned runtime inputs in evidence only."""
import argparse,json,sys
from pathlib import Path

KEYS={'MAIL_SMTP_USERNAME','C311_SMTP_FAULT_USERNAME'}

def credential_values(document):
    result=set()
    if isinstance(document,dict):
        for key,value in document.items():
            if key in KEYS and isinstance(value,str) and len(value)>=8:
                result.add(value)
            elif isinstance(value,(dict,list)):
                result.update(credential_values(value))
    elif isinstance(document,list):
        for value in document:result.update(credential_values(value))
    return result

def scrub(text,documents):
    values=set()
    for document in documents:values.update(credential_values(document))
    for value in sorted(values,key=len,reverse=True):
        for representation in {value,json.dumps(value,ensure_ascii=True)[1:-1],json.dumps(value,ensure_ascii=False)[1:-1]}:
            text=text.replace(representation,'<REDACTED>')
    return text

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--response',type=Path,required=True);p.add_argument('--input',type=Path,action='append',default=[]);p.add_argument('--max-bytes',type=int,default=1024);a=p.parse_args()
    if a.max_bytes<0:p.error('max-bytes must be non-negative')
    documents=[]
    for path in a.input:
        if path.is_file() and not path.is_symlink():documents.append(json.loads(path.read_text()))
    truncated=scrub(a.response.read_text(errors='replace'),documents).encode('utf-8')[:a.max_bytes]
    sys.stdout.buffer.write(truncated.decode('utf-8',errors='ignore').encode('utf-8'))
