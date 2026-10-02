#!/usr/bin/env python3
"""Generate a real attachment one byte above the configured limit, without argv-sized data."""
import argparse, base64, json
from pathlib import Path
MARKER='{{fixture.base64_over_attachment_limit}}'
def generate(template,limit):
    if not 1<=limit<=26214400:raise ValueError('Attachment limit must be the configured legal limit')
    count=0
    def visit(v):
        nonlocal count
        if isinstance(v,dict):return {k:visit(x) for k,x in v.items()}
        if isinstance(v,list):return [visit(x) for x in v]
        if v==MARKER:count+=1;return base64.b64encode(b'x'*(limit+1)).decode()
        return v
    result=visit(template)
    if count!=1:raise ValueError('Exactly one attachment fixture marker is required')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--template',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--limit',type=int,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(generate(json.loads(a.template.read_text()),a.limit),separators=(',',':')))
