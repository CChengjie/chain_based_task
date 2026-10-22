#!/usr/bin/env python3
"""Run hash-bound real inherited configuration mutants in disposable source copies."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import extend_inherited_configuration as author
import calibrate_configuration as initial
import calibrate_configuration_complete as sys_calibration

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
STRICT_HELPER='''
// Deliberately over-strict inherited configuration calibration variant.
func calibrationRejectInheritedBoundary(name, value string) bool {
 switch name {
 case "APP_BASE_URL": return strings.HasPrefix(value, "https:")
 case "HTTP_ADDR":
  _, port, err := net.SplitHostPort(value)
  n, _ := strconv.Atoi(port)
  return err == nil && (n == 1 || n == 65535)
 case "DATABASE_URL": return strings.HasPrefix(value, "postgresql:")
 case "LOG_LEVEL": return value == "debug"
 case "HTTP_METRICS_NAME", "HTTP_METRICS_USERNAME", "HTTP_METRICS_PASSWORD": return len(value) == 1
 }
 return false
}
'''
DEFAULTS='''
 // Deliberately supply defaults for missing required inputs in this temporary mutant.
 for name, value := range map[string]string{
  "APP_BASE_URL":"http://city.example", "HTTP_ADDR":":8080",
  "DATABASE_URL":"postgres://calibration@postgresql:5432/city311?sslmode=disable",
  "LOG_LEVEL":"info", "HTTP_METRICS":"true", "HTTP_METRICS_NAME":"calibration",
  "HTTP_METRICS_USERNAME":"calibration", "HTTP_METRICS_PASSWORD":"calibration",
 } {
  if os.Getenv(name) == "" || (name == "HTTP_METRICS" && os.Getenv(name) == "false") { _ = os.Setenv(name, value) }
 }
'''
VARIANTS=('rejects-valid-inherited-boundary','accepts-invalid-inherited-input','wrong-bootstrap-diagnostic',
          'bootstrap-leaks-credentials','bootstrap-leaks-invalid-input','bootstrap-leaks-database-password')


def edits(variant):
    if variant=='rejects-valid-inherited-boundary':
        return [('12_sys_config.go','if !input.valid(os.Getenv(input.name)) {',
                 'if !input.valid(os.Getenv(input.name)) || calibrationRejectInheritedBoundary(input.name, os.Getenv(input.name)) {',STRICT_HELPER)]
    if variant=='accepts-invalid-inherited-input':
        before='\tif invalid := validateSYSConfig(); invalid != "" {'
        return [('main.go',before,DEFAULTS+before,'')]
    if variant=='bootstrap-leaks-invalid-input':
        return [('main.go',initial.DIAGNOSTIC,initial.DIAGNOSTIC[:-1]+', "unsafe_input": os.Getenv(invalid)}','')]
    if variant=='bootstrap-leaks-database-password':
        return [('main.go',initial.DIAGNOSTIC,initial.DIAGNOSTIC[:-1]+', "unsafe_database_password": calibrationDatabasePassword()}',''),
                ('12_sys_config.go',None,None,sys_calibration.DATABASE_PASSWORD_HELPER)]
    filename,before,after=initial.MUTATIONS[variant]
    return [(filename,before,after,'')]


def changed_text(original,before,after,helper):
    if before is not None:
        if original.count(before)!=1:raise ValueError('mutation target is not unique')
        original=original.replace(before,after)
    return original+helper


def selected_cases(variant):
    if variant=='rejects-valid-inherited-boundary':
        labels={'APP_BASE_URL':'https-root','HTTP_ADDR':'port-1','DATABASE_URL':'postgresql','LOG_LEVEL':'debug',
                **{key:'one-character' for key in author.PLAIN}}
        return [author.valid_case(key,label) for key,label in labels.items()]
    if variant=='bootstrap-leaks-invalid-input':
        return ['base-invalid-'+key.lower() for key in author.KEYS if key not in author.PLAIN]
    result=['config-boundary-'+key.lower().replace('_','-')+'-missing' for key in author.KEYS]
    if variant=='bootstrap-leaks-database-password':
        result[result.index('config-boundary-database-url-missing')]=author.form_case('DATABASE_URL','credentialed-missing-database')
    if variant=='accepts-invalid-inherited-input':result.append('base-invalid-http_metrics')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--variants',nargs='+',choices=VARIANTS,default=list(VARIANTS));args=parser.parse_args()
    args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=False)
    inventory={case['id'] for case in json.loads((E/'config/cases.json').read_text())['cases']}
    for variant in args.variants:
        if set(selected_cases(variant))-inventory:raise ValueError('inherited acceptance cases are not integrated')
    results=[]
    for variant in args.variants:
        destination=args.output/variant;destination.mkdir();started=time.monotonic()
        with tempfile.TemporaryDirectory(prefix='inherited-config-calibration-') as temporary:
            candidate=Path(temporary)/'customer-system';shutil.copytree(E.parent/'ref-answer/customer-system',candidate)
            reference=snapshot(candidate);records=[]
            (destination/'reference-source.json').write_text(json.dumps(reference,sort_keys=True,indent=2)+'\n')
            for filename,before,after,helper in edits(variant):
                path=candidate/'cmd/app'/filename;original=path.read_text();changed=changed_text(original,before,after,helper);path.write_text(changed)
                records.append({'file':filename,'before':before,'after':after,'appended_helper':helper,
                                'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'mutant_sha256':hashlib.sha256(changed.encode()).hexdigest()})
            changed=snapshot(candidate);(destination/'variant-source.json').write_text(json.dumps(changed,sort_keys=True,indent=2)+'\n')
            metadata={'variant':variant,'edits':records,'selected_case_ids':selected_cases(variant),'reference_tree_sha256':reference['tree_sha256'],
                      'variant_tree_sha256':changed['tree_sha256'],'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      'author_sha256':hashlib.sha256(Path(author.__file__).read_bytes()).hexdigest()}
            (destination/'mutation.json').write_text(json.dumps(metadata,indent=2)+'\n')
            env={**os.environ,'EVAL_CASE_IDS':','.join(selected_cases(variant)),'EVIDENCE_ROOT':str(destination)}
            with (destination/'runner.log').open('w') as log:
                result=subprocess.run(['bash','./run.sh','--candidate',str(candidate)],cwd=E,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1800)
            summaries=list(destination.glob('*-candidate/summary.json'))
            if len(summaries)!=1:raise ValueError('runner did not produce exactly one summary: '+variant)
            summary=json.loads(summaries[0].read_text());status=summary.get('diagnostic_original_status',summary.get('status'))
            clean=status not in ('CONFIG_ERROR','INFRA_ERROR') and not summary.get('error') and summary.get('build_ok') is True and summary.get('transport_ok') is True and type(summary.get('cleanup_status')) is int and summary['cleanup_status']==0
            row={'variant':variant,'summary':str(summaries[0].relative_to(E)),'exit_code':result.returncode,'status':status,
                 'clean_observation':clean,'seconds':round(time.monotonic()-started,3)}
            results.append(row);(args.output/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(row),flush=True)
            if not clean:raise ValueError('calibration has an infrastructure/evaluator/cleanup error; evidence retained')


if __name__=='__main__':main()
