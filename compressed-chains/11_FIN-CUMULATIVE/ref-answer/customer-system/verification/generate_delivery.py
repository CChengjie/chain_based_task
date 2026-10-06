#!/usr/bin/env python3
"""Regenerate from the real Go route/handler AST and compiled catalogue functions."""
import argparse,hashlib,json,pathlib,stat,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
def execute(argv):
 p=subprocess.run(argv,cwd=ROOT,capture_output=True,timeout=180)
 if p.returncode:raise RuntimeError('native definition generation failed')
 return p.stdout
def encoded(value):return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def definitions():
 api=json.loads(execute(['go','run','./verification/contractgen']))
 catalogues=json.loads(execute(['go','run','./cmd/app','generate-catalogues']))
 operations={p:sorted(m for m in methods if m in ['get','post','put','patch','delete','head','options','trace']) for p,methods in api['paths'].items()}
 # Both method/path types and dispatch calls are emitted from the same Go-derived public definition.
 lines=['// Generated from the active Go ServeMux/handler definition. Do not edit.','export type Json = null | boolean | number | string | Json[] | { [key: string]: Json };','export interface PublicOperations {']
 for path,methods in sorted(operations.items()):lines.append('  '+json.dumps(path)+': '+ ' | '.join(json.dumps(m.upper()) for m in methods)+';')
 lines+=['}','export type PublicPath = keyof PublicOperations;','export interface RequestOptions { parameters?: Record<string, string>; query?: Record<string, string>; headers?: Record<string, string>; }','export async function request<P extends PublicPath>(base: string, path: P, method: PublicOperations[P], body?: Json | string, options: RequestOptions = {}): Promise<Json | string> {','  const resource = path.replace(/\\{([A-Za-z_]+)\\}/g, (_: string, key: string) => { const value = options.parameters?.[key]; if (value === undefined) throw new Error(`Missing path parameter: ${key}`); return key === "resource_path" ? value.split("/").map(encodeURIComponent).join("/") : encodeURIComponent(value); });','  const query = new URLSearchParams(options.query).toString();','  const headers = { "Content-Type": "application/json", ...options.headers };','  const response = await fetch(base.replace(/\\/$/, "") + resource + (query ? "?" + query : ""), { method, credentials: "include", headers, body: body === undefined ? undefined : typeof body === "string" ? body : JSON.stringify(body) });','  if (!response.ok) throw new Error(`Public operation failed: ${response.status}`);','  if (response.status === 204 || method === "HEAD") return null;','  return response.headers.get("Content-Type")?.includes("application/json") ? await response.json() as Json : await response.text();','}']
 return {'generated/public-api.json':encoded(api),'cmd/app/public-api.generated.json':encoded(api),'generated/client.ts':('\n'.join(lines)+'\n').encode(),'generated/controlled-vocabularies.json':encoded(catalogues['controlled_vocabularies']),'generated/translation-catalogue.json':encoded(catalogues['translation_catalogue']),'generated/contextual-help-catalogue.json':encoded(catalogues['contextual_help_catalogue'])}
def classification(path):
 if path.startswith('generated/') or path.endswith('.generated.json'):return 'generated'
 if pathlib.PurePosixPath(path).suffix.lower() in ['.md','.adoc','.txt']:return 'documentation'
 if path in ['Dockerfile','docker-compose.yml','backup','restore','generate'] or pathlib.PurePosixPath(path).suffix in ['.yml','.yaml','.env']:return 'runtime'
 return 'source'
def manifest(overrides):
 rows={}
 for path in ROOT.rglob('*'):
  if not stat.S_ISREG(path.lstat().st_mode):continue
  name=path.relative_to(ROOT).as_posix()
  if name=='DELIVERY-MANIFEST.tsv':continue
  if any(c in name for c in ['\t','\n','\r']):raise RuntimeError('path cannot be represented in TSV')
  rows[name]=overrides.get(name,path.read_bytes())
 rows.update(overrides)
 return ('path\tsha256\tclassification\n'+''.join(name+'\t'+hashlib.sha256(rows[name]).hexdigest()+'\t'+classification(name)+'\n' for name in sorted(rows,key=lambda x:x.encode('utf-8')))).encode()
def main():
 parser=argparse.ArgumentParser();g=parser.add_mutually_exclusive_group(required=True);g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');args=parser.parse_args()
 try:
  outputs=definitions();outputs['DELIVERY-MANIFEST.tsv']=manifest(outputs)
  if any((ROOT/name).is_symlink() or not (ROOT/name).resolve().is_relative_to(ROOT) for name in outputs):raise RuntimeError('unsafe generated path')
  if args.write:
   for name,content in outputs.items():p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content)
  else:
   bad=[name for name,data in outputs.items() if not (ROOT/name).is_file() or (ROOT/name).read_bytes()!=data]
   if bad:print(json.dumps({'status':'FAIL','mismatching_artifacts':bad}));return 1
  print(json.dumps({'status':'PASS','mode':'write' if args.write else 'check','generated_artifacts':len(outputs)-1,'regular_files_in_manifest':len(outputs['DELIVERY-MANIFEST.tsv'].splitlines())-1,'definition_source':'actual Go ServeMux/handlers and compiled catalogue functions','dynamic_route_family_limit':True}));return 0
 except (RuntimeError,OSError,ValueError,subprocess.TimeoutExpired) as e:
  print(json.dumps({'status':'FAIL','reason':'definition generation or delivery validation unavailable','error_class':type(e).__name__}));return 1
if __name__=='__main__':sys.exit(main())
