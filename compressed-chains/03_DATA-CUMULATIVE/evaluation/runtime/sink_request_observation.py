#!/usr/bin/env python3
"""Retain sink timing evidence without copying a signature or arbitrary headers."""
import argparse
from datetime import timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import time

MODES=('valid','invalid','expired','future','near-past','near-future','tampered')

def observation(mode,timestamp,started,headers,finished):
    if mode not in MODES:raise ValueError('unsupported signing mode')
    server_date=None
    for line in headers.splitlines():
        if line.lower().startswith('date:'):
            try:
                value=parsedate_to_datetime(line.split(':',1)[1].strip())
                server_date=value.astimezone(timezone.utc).isoformat() if value.tzinfo else None
            except (ValueError,OverflowError,TypeError):server_date=None
    return {'signing_mode':mode,'signed_timestamp':int(timestamp),
            'client_request_started_unix':float(started),'client_response_observed_unix':float(finished),
            'client_wall_elapsed_seconds':round(float(finished)-float(started),6),
            'response_date_utc':server_date,
            'boundary':'Response Date has HTTP precision; client duration includes dispatch/read overhead and is not server validation time.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--mode',required=True,choices=MODES);parser.add_argument('--timestamp',required=True,type=int);parser.add_argument('--started-at',required=True,type=float);parser.add_argument('--headers-file',required=True,type=Path);args=parser.parse_args()
    finished=time.time()
    print(json.dumps(observation(args.mode,args.timestamp,args.started_at,args.headers_file.read_text(errors='replace'),finished)))

if __name__=='__main__':main()
