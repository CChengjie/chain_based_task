#!/usr/bin/env python3
"""Calibrate distinct configuration defects using isolated product copies.

Run only after the acceptance bundle has been integrated and hashes finalized.
Every run uses the normal runner, and every attempt remains in its own directory.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import sys

import calibrate_configuration as initial
import extend_configuration_acceptance as author

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
STRICT_HELPER='''
// Deliberately over-strict temporary calibration variant.
func calibrationRejectValidBoundary(name, value string) bool {
 switch name {
 case "SESSION_SECRET":
  return utf8.RuneCountInString(value) <= 32 || utf8.RuneCountInString(value) != len(value)
 case "SEED_STAFF_PASSWORD", "MAIL_SMTP_USERNAME", "MAIL_SMTP_PASSWORD", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET", "SAML_ENTITY_ID":
  return utf8.RuneCountInString(value) < 3 || utf8.RuneCountInString(value) != len(value)
 case "MAIL_SMTP_ADDR":
  _, port, err := net.SplitHostPort(value)
  n, _ := strconv.Atoi(port)
  return err == nil && (n == 1 || n == 65535)
 case "MAIL_SENDER":
  return strings.Contains(value, "+") || value != strings.ToLower(value)
 case "OIDC_ISSUER_URL":
  return strings.HasPrefix(value, "https:")
 case "SAML_METADATA_URL":
  u, err := url.Parse(value)
  return err == nil && (u.User != nil || u.RawQuery != "" || u.Fragment != "")
 }
 return false
}
'''
DATABASE_PASSWORD_HELPER='''
// Deliberately expose only the credential component in a temporary variant.
func calibrationDatabasePassword() string {
 u, err := url.Parse(os.Getenv("DATABASE_URL"))
 if err != nil || u.User == nil { return "" }
 password, _ := u.User.Password()
 return password
}
'''
MUTATIONS={**initial.MUTATIONS,
 'rejects-valid-boundary':('12_sys_config.go','if !input.valid(os.Getenv(input.name)) {',
                          'if !input.valid(os.Getenv(input.name)) || calibrationRejectValidBoundary(input.name, os.Getenv(input.name)) {'),
 'bootstrap-leaks-invalid-input':('main.go',initial.DIAGNOSTIC,initial.DIAGNOSTIC[:-1]+', "unsafe_input": os.Getenv(invalid)}'),
 'bootstrap-leaks-database-password':('main.go',initial.DIAGNOSTIC,initial.DIAGNOSTIC[:-1]+', "unsafe_database_password": calibrationDatabasePassword()}'),
}


def selected_cases(variant):
    if variant=='rejects-valid-boundary':
        labels={**{key:'one-character' for key in author.PLAIN},'SESSION_SECRET':'32-ascii','MAIL_SMTP_ADDR':'port-1',
                'MAIL_SENDER':'plus-local','OIDC_ISSUER_URL':'https-path','SAML_METADATA_URL':'query'}
        return ['config-valid-'+key.lower().replace('_','-')+'-'+labels[key] for key in author.KEYS]
    if variant=='bootstrap-leaks-invalid-input':
        return ['core-invalid-session_secret','config-form-mail-smtp-addr-nonnumeric-port',
                'core-invalid-mail_sender','core-invalid-oidc_issuer_url','core-invalid-saml-metadata-url']
    return ['config-boundary-'+key.lower().replace('_','-')+'-missing' for key in author.KEYS]


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--variants',nargs='+',choices=MUTATIONS,default=list(MUTATIONS));args=parser.parse_args()
    args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=False)
    inventory={case['id'] for case in json.loads((E/'config/cases.json').read_text())['cases']}
    for variant in args.variants:
        missing=set(selected_cases(variant))-inventory
        if missing:raise ValueError('acceptance bundle has not been integrated: '+','.join(sorted(missing)))
    results=[]
    for variant in args.variants:
        destination=args.output/variant;destination.mkdir();filename,before,after=MUTATIONS[variant];started=time.monotonic()
        with tempfile.TemporaryDirectory(prefix='sys-config-complete-calibration-') as tmp:
            candidate=Path(tmp)/'customer-system';shutil.copytree(E.parent/'ref-answer/customer-system',candidate)
            reference_source=snapshot(candidate)
            (destination/'reference-source.json').write_text(json.dumps(reference_source,sort_keys=True,indent=2)+'\n')
            source=candidate/'cmd/app'/filename;original=source.read_text()
            if original.count(before)!=1:raise ValueError('mutation target is no longer unique: '+variant)
            changed=original.replace(before,after)+(STRICT_HELPER if variant=='rejects-valid-boundary' else '')
            source.write_text(changed)
            metadata={'file':filename,'before':before,'after':after,'appended_helper':STRICT_HELPER if variant=='rejects-valid-boundary' else None,
                      'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'mutant_sha256':hashlib.sha256(changed.encode()).hexdigest(),
                      'selected_case_ids':selected_cases(variant),
                      'reference_tree_sha256':reference_source['tree_sha256'],
                      'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
            if variant=='bootstrap-leaks-database-password':
                helper_source=candidate/'cmd/app/12_sys_config.go';helper_original=helper_source.read_text()
                helper_changed=helper_original+DATABASE_PASSWORD_HELPER;helper_source.write_text(helper_changed)
                metadata['additional_files']=[{'file':'12_sys_config.go','appended_helper':DATABASE_PASSWORD_HELPER,
                    'original_sha256':hashlib.sha256(helper_original.encode()).hexdigest(),
                    'mutant_sha256':hashlib.sha256(helper_changed.encode()).hexdigest()}]
            variant_source=snapshot(candidate)
            (destination/'variant-source.json').write_text(json.dumps(variant_source,sort_keys=True,indent=2)+'\n')
            metadata['variant_tree_sha256']=variant_source['tree_sha256']
            (destination/'mutation.json').write_text(json.dumps(metadata,indent=2)+'\n')
            env={**os.environ,'EVAL_CASE_IDS':','.join(selected_cases(variant)),'EVIDENCE_ROOT':str(destination)}
            with (destination/'runner.log').open('w') as log:
                process=subprocess.run(['bash','./run.sh','--candidate',str(candidate)],cwd=E,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1800)
            summaries=list(destination.glob('*/summary.json'))
            if len(summaries)!=1:raise ValueError('runner did not produce exactly one summary: '+variant)
            summary=json.loads(summaries[0].read_text())
            actual=summary.get('diagnostic_original_status',summary.get('status'))
            clean=actual not in ('CONFIG_ERROR','INFRA_ERROR') and not summary.get('error') and summary.get('build_ok') is True and summary.get('transport_ok') is True and type(summary.get('cleanup_status')) is int and summary['cleanup_status']==0
            result={'variant':variant,'summary':str(summaries[0].relative_to(E)),'exit_code':process.returncode,
                    'status':summary.get('status'),'actual_status':actual,'clean_observation':clean,'seconds':round(time.monotonic()-started,3)}
            results.append(result);(args.output/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(result),flush=True)
            if not clean:raise ValueError('calibration run had an infrastructure/configuration or cleanup error; evidence preserved')


if __name__=='__main__':main()
