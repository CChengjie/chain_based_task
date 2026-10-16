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
sys.path.append(str(Path(__file__).resolve().parents[2] / 'tools'))
import build_projection as gate
E=Path(__file__).resolve().parents[2]
TARGETS=('SYS-BRANDING-FONTS','SYS-PUBLICATION-DRAFT','SYS-PUBLICATION-PREVIEW',
         'SYS-PUBLICATION-CONCURRENCY','SYS-PUBLICATION-COMMIT','SYS-PUBLICATION-ROLLBACK',
         'SYS-PUBLICATION-RECORDS','SYS-PUBLICATION-HISTORY','SYS-PUBLICATION-ADMIN-AUTHORITY')
SCENARIOS={
 'SYS-PUBLICATION-RECORDS':['All 14 records; exact five content keys; all ten brand fields; positive integer version and both states; PATCH/publish/rollback update timestamps observed within response Date intervals; two distinct PATCHes separated by over one second require time progression.'],
 'SYS-PUBLICATION-ADMIN-AUTHORITY':['All 14 records and content listing; all six administration operation types; five nonadministrator role categories; HTTP403, FORBIDDEN, inherited error envelope keys and complete unchanged record snapshots.'],
 'SYS-BRANDING-FONTS':['All three listed fonts accepted in live draft; unsupported font denied without changing record.'],
 'SYS-PUBLICATION-DRAFT':['All 14 brand/content/help records; two distinct draft changes; admin published state and public text remain unchanged before publication.'],
 'SYS-PUBLICATION-PREVIEW':['All 14 records; two previews; kind/key/state/version/timestamp examined; both admin and public snapshots unchanged.'],
 'SYS-PUBLICATION-CONCURRENCY':['All 14 records; PATCH/publish/rollback; missing/stale/future/unquoted/wildcard/weak If-Match; exact error/current_version; complete record snapshot unchanged; valid quoted live versions exercise success paths.'],
 'SYS-PUBLICATION-COMMIT':['All 14 records; two distinct publications; exact draft-to-published transition and +1 version; superseded history entry plus actual rollback retrieves retained state.'],
 'SYS-PUBLICATION-HISTORY':['All 14 records; unique descending published versions; latest two exact versions and account IDs; publication timestamps within each observed publication request clock window, accepting second-resolution and explicit-offset instants; prerequisite commit is certified.'],
 'SYS-PUBLICATION-ROLLBACK':['All 14 records without prior history deny rollback unchanged; later two publications restore immediately previous state and increment once; prerequisite commit is certified.'],
}
CORE_FAULTS={
 'sys-publication-records.13-1':['missing-help-record'],
 'sys-publication-records.13-2':['missing-brand-field'],
 'sys-publication-records.13-3':['duplicate-content-key'],
 'sys-publication-records.13-5':['invalid-record-version','stale-updated-time','unchanged-updated-time'],
 'sys-publication-admin-authority.13-32':['publication-allows-nonadmin','forbidden-missing-message','forbidden-missing-retryable'],
 'sys-branding-fonts.13-4':['accepts-unsupported-font'],
 'sys-publication-draft.13-7':['patch-publishes-draft'],
 **{'sys-publication-preview.'+p:['preview-invalid-representation'] for p in ('13-8','13-37','13-38','13-39','13-40')},
 'sys-publication-preview.13-9':['preview-publishes-draft'],
 'sys-publication-commit.13-10':['publish-ignores-draft'],
 'sys-publication-commit.13-11':['publish-keeps-version'],
 'sys-publication-commit.13-12':['publication-discards-history'],
 'sys-publication-history.13-13':['history-wrong-publisher','publication-discards-history','stale-publication-time'],
 'sys-publication-rollback.13-14':['rollback-keeps-latest'],
 'sys-publication-rollback.13-15':['rollback-keeps-version'],
 'sys-publication-rollback.13-16':['rollback-without-history-succeeds'],
 **{'sys-publication-concurrency.'+p:['accepts-missing-version'] for p in ('13-17','13-19')},
 **{'sys-publication-concurrency.'+p:['accepts-stale-version'] for p in ('13-18','13-20','13-21')},
}


def ref(path):
    path=path.resolve()
    if not path.is_relative_to(E):raise ValueError('certification evidence must remain inside evaluation')
    return {'path':str(path.relative_to(E)),'sha256':gate.sha256(path)}


def assemble(run,positive,negative_roots,targets,scenarios=SCENARIOS,core_faults=CORE_FAULTS,receipt_files=('initial.json','lifecycle.json')):
    dag=gate.yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())
    nodes={n['contract_id']:n for n in dag['nodes']}
    cases=json.loads((E/'config/cases.json').read_text())['cases']
    definitions={a['id']:(c,s,a) for c in cases for s in c['steps'] for a in s.get('assertions',[])}
    bindings=json.loads((E/'review/assertion-bindings.json').read_text())['bindings']
    by_id={b['assertion_id']:b for b in bindings}
    rows={r['assertion_id']:r for r in (json.loads(line) for line in run.read_text().splitlines() if line.strip())}
    negatives=[p for root in negative_roots for p in root.glob('*/*.json') if p.name in receipt_files and not p.parent.name.startswith('positive')]
    contracts={}
    for cid in targets:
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
                gate.checked_evidence([current_record],'positive',allowed,definitions)
                positive_records.append(current_record)
                probe_file={'publication-initial':'initial.json','publication-lifecycle':'lifecycle.json','identity-matrix':'identity-matrix.json'}.get(step.get('probe'))
                if step.get('op')=='sys_probe' and probe_file in receipt_files:
                    record={**ref(positive/probe_file),'format':'probe-json','result':'PASS','assertion_ids':[aid]}
                    gate.checked_evidence([record],'positive',allowed,definitions)
                    positive_records.append(record)
                # Negative calibration needs an actual failing named check;
                # unrelated failures and missing-only inventories are rejected.
                for path in negatives:
                    if step.get('op')!='sys_probe':continue
                    if path.parent.name not in core_faults[oid]:continue
                    candidate={**ref(path),'format':'probe-json','result':'DETECTED','assertion_ids':[aid]}
                    try:gate.checked_evidence([candidate],'negative',allowed,definitions)
                    except (ValueError,KeyError,TypeError):continue
                    negative_records.append(candidate);covered.add(path.parent.name)
            missing=set(core_faults[oid])-covered
            if missing:raise ValueError('no core negative detection for observable '+oid+': '+', '.join(sorted(missing)))
            reviews[oid]={'statement_sha256':hashlib.sha256(observable['statement'].encode()).hexdigest(),
                          'complete':True,'assertion_ids':aids,'rationale':'The listed protocol scenarios exercise the complete statement; current positive receipts and named temporary product faults are checked against exact assertion owners and check identities.',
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
    parser.add_argument('--contracts',nargs='+',choices=TARGETS,default=list(TARGETS))
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    value=assemble(args.positive_assertions,args.positive_probes,args.negative_root,args.contracts)
    if args.output.exists():
        previous=json.loads(args.output.read_text())
        previous.setdefault('contracts',{}).update(value['contracts']);value=previous
    args.output.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print('Evidence verified for '+str(len(value['contracts']))+' publication Contracts; regenerate projection to apply certification.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError) as error:
        print('certification refused: '+str(error),file=sys.stderr);raise SystemExit(1)
