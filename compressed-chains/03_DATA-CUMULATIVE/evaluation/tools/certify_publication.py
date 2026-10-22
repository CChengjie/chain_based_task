#!/usr/bin/env python3
"""Assemble publication certification only from compatible executed receipts.

Run after extend_publication_cases and the current reference's positive evaluator
run. Missing or failing assertions abort without writing. This tool never changes
cases, bindings, scoring formulas, or coverage states directly.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import build_projection as gate
E=Path(__file__).resolve().parents[1]
TARGETS=('SYS-BRANDING-FONTS','SYS-PUBLICATION-DRAFT','SYS-PUBLICATION-PREVIEW',
         'SYS-PUBLICATION-CONCURRENCY','SYS-PUBLICATION-COMMIT','SYS-PUBLICATION-ROLLBACK',
         'SYS-PUBLICATION-RECORDS','SYS-PUBLICATION-HISTORY','SYS-PUBLICATION-ADMIN-AUTHORITY')
SCENARIOS={
 'SYS-PUBLICATION-RECORDS':['All 14 records; exact five content keys; all ten brand fields; positive integer version and both states; PATCH/publish/rollback update timestamps observed within response Date intervals; two distinct PATCHes separated by over one second require time progression.'],
 'SYS-PUBLICATION-ADMIN-AUTHORITY':['All 14 records and content listing; all six administration operation types; five nonadministrator role categories; distinct valid denied PATCH bodies; HTTP403, FORBIDDEN, inherited error envelope keys and complete unchanged record snapshots.'],
 'SYS-BRANDING-FONTS':['All three listed fonts accepted in live draft; unsupported font denied without changing record.'],
 'SYS-PUBLICATION-DRAFT':['All 14 brand/content/help records; two distinct draft changes; admin published state and public text remain unchanged before publication.'],
 'SYS-PUBLICATION-PREVIEW':['All 14 records; two previews; kind/key/state/version/timestamp examined; both admin and public snapshots unchanged.'],
 'SYS-PUBLICATION-CONCURRENCY':['All 14 records; PATCH/publish/rollback; missing/stale/future/unquoted/wildcard/weak If-Match; distinct valid PATCH bodies; exact error/current_version; complete record snapshot unchanged; valid quoted live versions exercise success paths.'],
 'SYS-PUBLICATION-COMMIT':['All 14 records; two distinct publications; exact draft-to-published transition and +1 version; superseded history entry plus actual rollback retrieves retained state.'],
 'SYS-PUBLICATION-HISTORY':['All 14 records; exact previous-plus-new published version inventory in descending order; every prior publisher identity and timestamp instant preserved; latest two exact versions and account IDs; new publication timestamps within each observed request clock window, accepting second-resolution and explicit-offset instants; prerequisite commit is certified.'],
 'SYS-PUBLICATION-ROLLBACK':['All 14 records without prior history deny rollback unchanged; later two publications restore immediately previous state and increment once; prerequisite commit is certified.'],
}
CORE_FAULTS={
 'sys-publication-records.13-1':['missing-help-record'],
 'sys-publication-records.13-2':['missing-brand-field'],
 'sys-publication-records.13-3':['duplicate-content-key'],
 'sys-publication-records.13-5':['invalid-record-version','stale-updated-time','unchanged-updated-time','publish-keeps-updated-time','rollback-keeps-updated-time'],
 'sys-publication-admin-authority.13-32':['publication-allows-nonadmin','forbidden-missing-message','forbidden-missing-retryable','denied-patch-applies-body'],
 'sys-branding-fonts.13-4':['accepts-unsupported-font'],
 'sys-publication-draft.13-7':['patch-publishes-draft'],
 **{'sys-publication-preview.'+p:['preview-invalid-representation'] for p in ('13-8','13-37','13-38','13-39','13-40')},
 'sys-publication-preview.13-9':['preview-publishes-draft'],
 'sys-publication-commit.13-10':['publish-ignores-draft'],
 'sys-publication-commit.13-11':['publish-keeps-version'],
 'sys-publication-commit.13-12':['publication-discards-history','history-discards-older-payload'],
 'sys-publication-history.13-13':['history-wrong-publisher','publication-discards-history','stale-publication-time','history-drops-older-only','history-rewrites-older-actor','history-rewrites-older-time'],
 'sys-publication-rollback.13-14':['rollback-keeps-latest'],
 'sys-publication-rollback.13-15':['rollback-keeps-version'],
 'sys-publication-rollback.13-16':['rollback-without-history-succeeds'],
 **{'sys-publication-concurrency.'+p:['accepts-missing-version'] for p in ('13-17','13-19')},
 'sys-publication-concurrency.13-18':['accepts-malformed-version'],
 'sys-publication-concurrency.13-20':['accepts-stale-version'],
 'sys-publication-concurrency.13-21':['accepts-stale-version','conflict-patch-applies-body'],
}


def ref(path):
    path=path.resolve()
    if not path.is_relative_to(E):raise ValueError('certification evidence must remain inside evaluation')
    return {'path':str(path.relative_to(E)),'sha256':gate.sha256(path)}


def tree(root):
    return {str(path.relative_to(root)):gate.sha256(path) for path in sorted(root.rglob('*'))
            if path.is_file() and '.git' not in path.parts and '__pycache__' not in path.parts}


def tree_hash(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def validate_current_producer(archive, result):
    current = Path(__file__).with_name('calibrate_publication.py')
    if result.get('calibrator_sha256') != gate.sha256(archive) or gate.sha256(archive) != gate.sha256(current):
        raise ValueError('calibration producer differs from current controlled execution logic')


def validate_calibration(receipt, kind):
    folder=receipt.parent
    read=lambda path:json.loads(path.read_text())
    result=read(folder/'results.json')
    evaluator=folder.parent/'evaluator-source.json'
    if result.get('evaluator_source_sha256')!=gate.sha256(evaluator) or result.get('evaluator_source_unchanged') is not True or read(evaluator)!=gate.evaluator_source.snapshot(E):
        raise ValueError('calibration executable evaluator source is stale or changed: '+str(folder))
    expected_status='PASS' if kind=='positive' else 'DETECTED'
    if result.get('schema')!='sys-publication-calibration-v3' or result.get('variant')!=folder.name or result.get('status')!=expected_status:
        raise ValueError('calibration metadata lacks the expected schema, variant or outcome: '+str(folder))
    if result.get('cleanup') is not True:
        raise ValueError('calibration cleanup did not succeed: '+str(folder))
    for name in ('city-startup.log','build.log','cleanup.log','network-cleanup.log'):
        if not (folder/name).is_file() or not (folder/name).stat().st_size:
            raise ValueError('calibration execution log missing: '+str(folder/name))
    probe=E/'runtime/publication_matrix.py'
    if result.get('probe_sha256')!=gate.sha256(probe) or result['probe_sha256']!=gate.sha256(folder.parent/'executed-probe.py'):
        raise ValueError('calibration probe differs from current or archived probe: '+str(folder))
    validate_current_producer(folder.parent/'executed-calibrator.py', result)
    reference=E.parent/'ref-answer/customer-system'
    baseline=read(folder/'reference-tree.json')
    if baseline!=tree(reference) or result.get('reference_tree_sha256')!=tree_hash(baseline):
        raise ValueError('calibration reference tree differs from current candidate: '+str(folder))
    mutation=read(folder/'mutation.json')
    from calibrate_publication import mutation_plan, mutated_modules
    if result.get('mutation_sha256')!=gate.sha256(folder/'mutation.json') or mutation != {'patches': mutation_plan(folder.name)}:
        raise ValueError('calibration mutation definition hash mismatch: '+str(folder))
    changed = mutated_modules(reference, folder.name)
    hashes = {path: {'original_sha256': baseline[path], 'variant_sha256': hashlib.sha256(text.encode()).hexdigest()}
              for path, text in changed.items()}
    expected = dict(baseline)
    expected.update({path: row['variant_sha256'] for path, row in hashes.items()})
    if result.get('module_hashes') != hashes:
        raise ValueError('calibration mutation source hash mismatch: '+str(folder))
    if read(folder/'variant-tree.json')!=expected or result.get('variant_tree_sha256')!=tree_hash(expected):
        raise ValueError('calibration contains unexplained candidate changes: '+str(folder))
    observation=read(receipt)
    from publication_matrix import calibration_selection, validate_calibration_selection
    selection = None if kind == 'positive' else calibration_selection(folder.name)
    if result.get('calibration_selection') != selection:
        raise ValueError('calibration selection differs from the controlled variant: '+str(folder))
    detected = validate_calibration_selection(observation, kind)
    if kind == 'negative' and (observation.get('calibration', {}).get('selection') != selection or
                              result.get('detected_target_checks') != sorted(detected)):
        raise ValueError('calibration did not execute its selected target checks: '+str(folder))
    observed=result.get('probe_results',{}).get(observation.get('mode'),{})
    if observed.get('sha256')!=gate.sha256(receipt) or observed.get('status')!=observation.get('status'):
        raise ValueError('calibration receipt differs from executed observation: '+str(receipt))
    metadata=[folder/name for name in ('results.json','reference-tree.json','variant-tree.json','mutation.json','city-startup.log','build.log','cleanup.log','network-cleanup.log')]
    metadata += [folder.parent/'executed-probe.py',folder.parent/'executed-calibrator.py']
    return {'evaluator_source':ref(evaluator),'reference_source':{**ref(folder/'reference-tree.json'),'tree_sha256':tree_hash(baseline)},
            'producer':ref(probe),'execution_metadata':[ref(path) for path in metadata]}


def runner_source_binding(run):
    summary_path=run.parent/'summary.json'
    source_path=run.parent/'candidate-source.json'
    summary=json.loads(summary_path.read_text())
    source=json.loads(source_path.read_text())
    evaluator=run.parent/'evaluator-source.json'
    if summary.get('evaluator_source_sha256')!=gate.sha256(evaluator) or summary.get('evaluator_source_unchanged') is not True or json.loads(evaluator.read_text())!=gate.evaluator_source.snapshot(E):
        raise ValueError('current evaluator executable input snapshot is stale or changed')
    if summary.get('build_ok') is not True or summary.get('transport_ok') is not True or type(summary.get('cleanup_status')) is not int or summary['cleanup_status']!=0:
        raise ValueError('current evaluator build, transport or cleanup did not complete successfully')
    if summary.get('diagnostic_original_status',summary.get('status')) in ('INFRA_ERROR','CONFIG_ERROR') or summary.get('error') or summary.get('candidate_source_unchanged') is not True:
        raise ValueError('current evaluator source changed or run has an infrastructure/configuration error')
    if summary.get('candidate_source_sha256')!=gate.sha256(source_path) or source.get('schema')!='candidate-source-v1':
        raise ValueError('current evaluator candidate-source binding is missing or invalid')
    files=tree(E.parent/'ref-answer/customer-system')
    if source.get('files')!=files or source.get('tree_sha256')!=tree_hash(files):
        raise ValueError('current evaluator was executed against a different candidate source tree')
    return {'evaluator_source':ref(evaluator),'reference_source':{**ref(source_path),'tree_sha256':tree_hash(files)},
            'execution_metadata':[ref(summary_path)]}


def assemble(run,positive,negative_roots,targets,scenarios=SCENARIOS,core_faults=CORE_FAULTS,receipt_files=('initial.json','lifecycle.json'),calibration_validator=None):
    source_binding=runner_source_binding(run)
    dag=gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())
    nodes={n['contract_id']:n for n in dag['nodes']}
    cases=json.loads((E/'config/cases.json').read_text())['cases']
    definitions={a['id']:(c,s,a) for c,s,a in gate.case_assertions(cases)}
    bindings=json.loads((E/'review/assertion-bindings.json').read_text())['bindings']
    by_id={b['assertion_id']:b for b in bindings}
    rows={r['assertion_id']:r for r in (json.loads(line) for line in run.read_text().splitlines() if line.strip())}
    negatives=[p for root in negative_roots for p in root.glob('*/*.json') if p.name in receipt_files and not p.parent.name.startswith('positive')]
    contracts={}
    applicable={n['contract_id'] for n in json.loads((E/'config/contract-evaluators.json').read_text())['nodes']
                if n.get('applicability','applicable')=='applicable'}
    for cid in targets:
        if cid not in applicable:raise ValueError('superseded Contract cannot be recertified: '+cid)
        node=nodes[cid];positive_records=[];negative_records=[];reviews={}
        for observable in node['observables']:
            oid=observable['id'];aids=[b['assertion_id'] for b in bindings if b['observable_id']==oid]
            if not aids:raise ValueError('observable has no assertion: '+oid)
            covered=set()
            for aid in aids:
                case,step,assertion=definitions[aid]
                allowed={aid:by_id[aid]}
                row=rows.get(aid)
                if not row or row.get('status')!='PASS':raise ValueError('current evaluator run did not pass assertion: '+aid)
                current_record={**ref(run),'format':'assertions-jsonl','result':'PASS','assertion_ids':[aid],
                                'observations':{aid:ref(Path(row['evidence']))}}
                producer='runtime/identity_matrix.py' if step.get('probe')=='identity-matrix' else 'runtime/publication_matrix.py' if step.get('probe','').startswith('publication-') else 'config/cases.json'
                current_record.update(source_binding,producer=ref(E/producer))
                gate.checked_evidence([current_record],'positive',allowed,definitions)
                positive_records.append(current_record)
                probe_file={'publication-initial':'initial.json','publication-lifecycle':'lifecycle.json','identity-matrix':'identity-matrix.json'}.get(step.get('probe'))
                if step.get('op')=='sys_probe' and probe_file in receipt_files:
                    record={**ref(positive/probe_file),'format':'probe-json','result':'PASS','assertion_ids':[aid]}
                    if step.get('probe','').startswith('publication-'):
                        record.update(validate_calibration(positive/probe_file,'positive'))
                    elif calibration_validator:
                        record.update(calibration_validator(positive/probe_file,'positive'))
                    gate.checked_evidence([record],'positive',allowed,definitions)
                    positive_records.append(record)
                # Negative calibration needs an actual failing named check;
                # unrelated failures and missing-only inventories are rejected.
                rejected=[]
                for path in negatives:
                    if step.get('op')!='sys_probe':continue
                    if path.parent.name not in core_faults[oid]:continue
                    candidate={**ref(path),'format':'probe-json','result':'DETECTED','assertion_ids':[aid]}
                    try:
                        if step.get('probe','').startswith('publication-'):
                            candidate.update(validate_calibration(path,'negative'))
                        elif calibration_validator:
                            candidate.update(calibration_validator(path,'negative'))
                        gate.checked_evidence([candidate],'negative',allowed,definitions)
                    except (ValueError,KeyError,TypeError,OSError) as error:
                        rejected.append(str(path)+': '+str(error))
                        continue
                    negative_records.append(candidate);covered.add(path.parent.name)
            missing=set(core_faults[oid])-covered
            if missing:raise ValueError('no core negative detection for observable '+oid+': '+', '.join(sorted(missing))+'; rejected receipts: '+' | '.join(rejected))
            rationale = 'The listed protocol scenarios exercise the complete statement; current positive receipts and named temporary product faults are checked against exact assertion owners and check identities.'
            if any(definitions[aid][1].get('probe','').startswith('publication-') for aid in aids):
                rationale += ' Publication positives retain all 14 resources and five nonadministrator roles. Focused negatives reuse unchanged checks for a fixed core-fault scenario and require successful setup, executed target failure, source bindings and cleanup.'
            reviews[oid]={'statement_sha256':hashlib.sha256(observable['statement'].encode()).hexdigest(),
                          'complete':True,'assertion_ids':aids,'rationale':rationale,
                          'scenarios':scenarios[cid],'limitations':[]}
        contracts[cid]={'verified_observable_ids':[o['id'] for o in node['observables']],
                        'semantic_reviews':reviews,'positive_evidence':positive_records,'negative_evidence':negative_records}
    return {'schema':'sys-contract-calibration-v1','contracts':contracts,
            'review_note':'Publication evidence covers the explicitly adapted state representations. Unknown candidate layouts report probe errors and cannot pass. This is not whole-work-order conformance.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positive-assertions',required=True,type=Path)
    parser.add_argument('--positive-probes',required=True,type=Path)
    parser.add_argument('--negative-root',action='append',required=True,type=Path)
    parser.add_argument('--contracts',nargs='+',choices=TARGETS)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    applicable={n['contract_id'] for n in json.loads((E/'config/contract-evaluators.json').read_text())['nodes']
                if n.get('applicability','applicable')=='applicable'}
    targets=args.contracts or [cid for cid in TARGETS if cid in applicable]
    value=assemble(args.positive_assertions,args.positive_probes,args.negative_root,targets)
    if args.output.exists():
        previous=json.loads(args.output.read_text())
        previous.setdefault('contracts',{}).update(value['contracts']);value=previous
    args.output.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print('Evidence verified for '+str(len(value['contracts']))+' publication Contracts; regenerate projection to apply certification.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError) as error:
        print('certification refused: '+str(error),file=sys.stderr);raise SystemExit(1)
