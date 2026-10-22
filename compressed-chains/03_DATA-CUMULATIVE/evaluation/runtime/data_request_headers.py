#!/usr/bin/env python3
"""Prepare fixed DATA Origin/CSRF/version headers for inherited runner requests."""
import argparse
import http.cookiejar
import io
import json
from pathlib import Path
import urllib.request
from data_http import DataOpener, success_version_resource
from secret_registry import install_http_observer

install_http_observer()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',required=True)
    parser.add_argument('--method',choices=('GET','HEAD','POST','PUT','PATCH','DELETE','OPTIONS'),required=True)
    parser.add_argument('--path',required=True)
    parser.add_argument('--request-headers-file',type=Path,required=True)
    parser.add_argument('--cookie-file',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    jar=http.cookiejar.MozillaCookieJar(str(args.cookie_file) if args.cookie_file else None)
    if args.cookie_file and args.cookie_file.exists() and args.cookie_file.stat().st_size:
        # Python 3.9 treats curl's HttpOnly rows as comments and its session
        # expiry 0 as 1970. Normalize transport storage for the standard parser;
        # browser cookie attributes are checked separately in Set-Cookie.
        lines=[]
        for line in args.cookie_file.read_text().splitlines():
            if line.startswith('#HttpOnly_'):line=line[len('#HttpOnly_'):]
            fields=line.split('\t')
            if len(fields)==7 and fields[4]=='0':
                fields[4]=''
                line='\t'.join(fields)
            lines.append(line+'\n')
        jar._really_load(io.StringIO(''.join(lines)),str(args.cookie_file),ignore_discard=True,ignore_expires=False)
    headers={}
    for line in args.request_headers_file.read_text().splitlines():
        key,separator,value=line.partition(':')
        if separator:headers[key]=value.lstrip()
    request=urllib.request.Request(args.base_url.rstrip('/')+args.path,method=args.method,headers=headers)
    request.data_version_resource=success_version_resource(args.method,args.path)
    opener=DataOpener(urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar)),args.base_url,jar)
    opener.prepare(request)
    existing={key.lower() for key in headers}
    args.output.write_text(json.dumps({key:value for key,value in request.header_items() if key.lower() not in existing})+'\n')
    if args.cookie_file:
        jar.save(ignore_discard=True)
        # curl requires the explicit 0, rather than Python's empty expiry cell.
        lines=[]
        for line in args.cookie_file.read_text().splitlines():
            fields=line.split('\t')
            if len(fields)==7 and fields[4]=='':
                fields[4]='0'
                line='\t'.join(fields)
            lines.append(line+'\n')
        args.cookie_file.write_text(''.join(lines))

if __name__=='__main__':main()
