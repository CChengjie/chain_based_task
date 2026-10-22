#!/usr/bin/env python3
"""Execute fixed configuration faults in temporary copies through the real runner."""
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

import extend_data_configuration as author

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E/'runtime'))
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot

DIAGNOSTIC = '_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})'
BLOCK = 'if invalid := validateDATAConfig(); invalid != "" {\n\t\t'+DIAGNOSTIC
STRICT = '''func validateDATAConfig() string {
 if os.Getenv("GATEWAY_SINK_SECRET") == "SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS" { return "GATEWAY_SINK_SECRET" }
 if os.Getenv("OAUTH_AUDIENCE") == "x" { return "OAUTH_AUDIENCE" }
 if os.Getenv("EXPORT_PAGE_SIZE_DEFAULT") == "1" { return "EXPORT_PAGE_SIZE_DEFAULT" }'''
VARIANTS = {
    'positive': None,
    'accepts-invalid-input': ('main.go', 'if invalid := validateDATAConfig(); invalid != "" {', 'if invalid := validateDATAConfig(); false && invalid != "" {'),
    'rejects-valid-boundary': ('data_config.go', 'func validateDATAConfig() string {', STRICT),
    'wrong-bootstrap-diagnostic': ('main.go', BLOCK, BLOCK.replace('"config_invalid"','"wrong_config_event"')),
    'leaks-database-url': ('main.go', BLOCK, BLOCK[:-2]+', "unsafe": os.Getenv("DATABASE_URL")})'),
    'secret-counts-bytes': ('data_config.go', 'utf8.RuneCountInString(os.Getenv("GATEWAY_SINK_SECRET")) < 32', '(utf8.RuneCountInString(os.Getenv("GATEWAY_SINK_SECRET")) < 32 && len(os.Getenv("GATEWAY_SINK_SECRET")) < 32)'),
}


def selected_cases(variant):
    if variant=='positive':
        return ['data-startup-configuration-variants']+[c['id'] for c in author.generate()['cases']]
    if variant=='secret-counts-bytes':
        return ['data-config-gateway-sink-secret-invalid-31-unicode']
    if variant=='rejects-valid-boundary':
        return ['data-config-gateway-sink-secret-valid-32-ascii', 'data-config-oauth-audience-valid-one-character', 'data-config-export-page-size-default-valid-minimum']
    return ['data-config-'+key.lower().replace('_','-')+'-invalid-missing' for key in author.VALID]


def dump(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--variants',nargs='+',choices=VARIANTS,default=list(VARIANTS))
    args=parser.parse_args()
    destination=args.output.resolve()
    if not destination.is_relative_to(E):
        parser.error('calibration evidence must be inside this evaluation directory')
    destination.mkdir(parents=True,exist_ok=False)
    available={c['id'] for c in json.loads((E/'config/cases.json').read_text())['cases']}
    frozen_reference=snapshot(E.parent/'ref-answer/customer-system')
    frozen_evaluator=evaluator_snapshot(E)
    results=[]
    for name in args.variants:
        selection=selected_cases(name)
        if set(selection)-available:
            raise ValueError('configuration extension has not been applied')
        if frozen_reference!=snapshot(E.parent/'ref-answer/customer-system') or frozen_evaluator!=evaluator_snapshot(E):
            raise ValueError('source changed between calibration variants; preserve results and calibrate the final version')
        folder=destination/name;folder.mkdir()
        started=time.monotonic()
        with tempfile.TemporaryDirectory(prefix='data-config-calibration-') as temporary:
            candidate=Path(temporary)/'customer-system'
            shutil.copytree(E.parent/'ref-answer/customer-system',candidate)
            dump(folder/'reference-source.json',frozen_reference)
            dump(folder/'evaluator-source.json',frozen_evaluator)
            mutation=VARIANTS[name]
            edits=[]
            if mutation:
                filename,before,after=mutation
                path=candidate/'cmd/app'/filename;original=path.read_text()
                if before==after or original.count(before)!=1:
                    raise ValueError('fixed mutation anchor is absent or ambiguous: '+name)
                changed=original.replace(before,after);path.write_text(changed)
                edits.append({'file':'cmd/app/'+filename,'before':before,'after':after,
                              'original_sha256':hashlib.sha256(original.encode()).hexdigest(),
                              'mutant_sha256':hashlib.sha256(changed.encode()).hexdigest()})
            variant_source=snapshot(candidate)
            dump(folder/'variant-source.json',variant_source)
            dump(folder/'mutation.json',{'variant':name,'edits':edits,'selected_case_ids':selection,
                                        'reference_tree_sha256':frozen_reference['tree_sha256'],
                                        'variant_tree_sha256':variant_source['tree_sha256'],
                                        'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
            environment={**os.environ,'EVAL_CASE_IDS':','.join(selection),'EVIDENCE_ROOT':str(folder)}
            with (folder/'console.log').open('w') as log:
                result=subprocess.run(['bash','./run.sh','--candidate',str(candidate)],cwd=E,env=environment,stdout=log,stderr=subprocess.STDOUT,timeout=3600)
            summaries=list(folder.glob('*-candidate/summary.json'))
            if len(summaries)!=1:
                raise ValueError('calibration did not produce exactly one candidate summary')
            summary=json.loads(summaries[0].read_text())
            rows=[json.loads(line) for line in summaries[0].with_name('assertions.jsonl').read_text().splitlines() if line]
            applicable=[r for r in rows if r.get('case_id') in selection and r.get('applicable') is True]
            failed=[r['assertion_id'] for r in applicable if r.get('status')=='FAIL']
            clean=(summary.get('build_ok') is True and summary.get('transport_ok') is True and
                   type(summary.get('cleanup_status')) is int and summary['cleanup_status']==0 and not summary.get('error') and
                   summary.get('diagnostic_original_status',summary.get('status')) not in ('CONFIG_ERROR','INFRA_ERROR') and
                   frozen_evaluator==evaluator_snapshot(E) and frozen_reference==snapshot(E.parent/'ref-answer/customer-system'))
            outcome='PASS' if name=='positive' and applicable and all(r.get('status')=='PASS' for r in applicable) else 'DETECTED' if name!='positive' and failed else 'NOT_DETECTED'
            if not clean:
                outcome='INFRA_ERROR'
            record={'variant':name,'status':outcome,'selected_case_ids':selection,'failed_assertions':failed,
                    'summary':str(summaries[0].relative_to(E)),'exit_code':result.returncode,'seconds':round(time.monotonic()-started,3)}
            results.append(record);dump(destination/'results.json',{'schema':'data-config-calibration-v1','results':results,'certifies_contracts':False})
            print(json.dumps(record),flush=True)
            if not clean:
                raise ValueError('calibration infrastructure or source binding failed; all evidence retained')
    return 0 if all(r['status'] in ('PASS','DETECTED') for r in results) else 1


if __name__=='__main__':
    raise SystemExit(main())
