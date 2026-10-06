import json,re,hashlib,argparse,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('audit',type=Path);p.add_argument('output',type=Path);p.add_argument('--source-freeze',type=Path);args=p.parse_args()
audit=json.loads(args.audit.read_text());ev=Path('/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/11_FIN-CUMULATIVE/evaluation');source=json.loads((ev/'config/cases.json').read_text());manifest=json.loads((ev/'config/manifest.json').read_text());
if args.source_freeze:
 with tarfile.open(args.source_freeze,'r:gz') as archive:
  source=json.load(archive.extractfile('evaluation/config/cases.json'));manifest=json.load(archive.extractfile('evaluation/config/manifest.json'))
predicates=set();literals={}
def discover(v):
 if isinstance(v,dict):
  if isinstance(v.get('predicate'),str):
   predicates.add(v['predicate'])
   for raw in re.findall(r'"(?:\\.|[^"\\])*"',v['predicate']):
    try:value=json.loads(raw)
    except ValueError:continue
    if value:literals[hashlib.sha256(value.encode()).hexdigest()]=value
  for k,x in v.items():discover(x)
 elif isinstance(v,list):
  for x in v:discover(x)
discover(source)
metadata=audit.get('credential_value_metadata',[]);classified=[]
def occurrences(v,value,path=''):
 if isinstance(v,str):
  if value in v:yield {'json_path':path,'exact_declared_matcher_predicate':(path.endswith('/matcher/predicate') or path.endswith('/expected')) and v in predicates}
 elif isinstance(v,dict):
  for k,x in v.items():yield from occurrences(x,value,path+'/'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from occurrences(x,value,path+'/'+str(i))
for hit in audit['raw_private_credential_hits']:
 target=Path(audit['evidence'])/hit['public_file'];raw=target.read_bytes();records=[]
 try:
  records=[json.loads(raw)] if target.suffix=='.json' else [json.loads(line) for line in raw.splitlines()]
 except ValueError:pass
 known=[]
 for entry in metadata:
  if not set(entry['private_field_paths']).intersection(hit['private_field_paths']):continue
  value=literals.get(entry['value_sha256'])
  if value is None or value.encode() not in raw:continue
  found=[x for record in records for x in occurrences(record,value)]
  rule_only=target.name in {'summary.json','contracts.jsonl','assertions.jsonl'} and bool(found) and all(x['exact_declared_matcher_predicate'] for x in found)
  known.append({'value_sha256':entry['value_sha256'],'value_length':entry['value_length'],'occurrence_count':len(found),'public_occurrence_paths':[x['json_path'] for x in found],'exact_declared_rule_only':rule_only})
 classification='declared_public_test_canary_rule_reference' if known and all(x['exact_declared_rule_only'] for x in known) else 'unclassified_or_product_evidence_literal_hit'
 classified.append({**hit,'classification':classification,'known_source_candidates':known})
rule_count=sum(x['classification']=='declared_public_test_canary_rule_reference' for x in classified)
report={'schema':'fin-literal-hit-source-classification-v1','audit_source':str(args.audit),'evidence':audit['evidence'],'classification_reference_case_bundle_sha256':manifest['case_fingerprint'],'run_case_bundle_sha256':json.loads((Path(audit['evidence'])/'evaluator-version.json').read_text())['case_fingerprint'],'source_freeze_sha256':hashlib.sha256(args.source_freeze.read_bytes()).hexdigest() if args.source_freeze else None,'raw_literal_hit_count':audit['raw_credential_hit_count'],'declared_public_test_canary_rule_only_hit_count':rule_count,'other_or_unclassified_literal_hit_count':len(classified)-rule_count,'classified_hits':classified,'raw_values_saved_or_printed':False,'scope_limit':'Each literal hit is retained. Exact source-declared matcher/predicate and mirrored expected-rule references only are classified as public test rules; same canary in product response/log/raw output remains a hit. No global privacy proof.'}
args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['raw_literal_hit_count','declared_public_test_canary_rule_only_hit_count','other_or_unclassified_literal_hit_count']}))
