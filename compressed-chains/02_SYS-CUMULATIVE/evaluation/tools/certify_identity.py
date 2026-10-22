#!/usr/bin/env python3
"""Certify federated signout; OIDC exchange remains outside certified coverage."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from certify_publication import assemble, ref, tree, tree_hash
import calibrate_identity as calibration
import build_projection as gate

E=Path(__file__).resolve().parents[1]

SCENARIOS = {
    'SYS-FEDERATED-SIGNOUT': ['For both OIDC and SAML, establish two independent sessions; capture and replay the first cookie before signout; sign out; replay the unchanged original cookie and require the public visitor session projection plus 401 on profile and audit endpoints, while the independent session remains usable.'],
}
EXCLUDED = {'SYS-OIDC-FLOW': 'SYS 11.4 requires direct independent City code-redemption and matching-verifier evidence. An authenticated application callback does not prove the exchange occurred.'}
FAULTS = {
    'sys-oidc-flow.11-1': ['oidc-start-unavailable'],
    'sys-oidc-flow.11-2': ['oidc-callback-unavailable'],
    'sys-oidc-flow.11-4': ['oidc-omits-pkce'],
    'sys-oidc-flow.11-5': ['oidc-omits-email-scope'],
    'sys-federated-signout.11-21': ['signout-keeps-server-session','signout-only-profile-denied'],
}


def validate_calibration(receipt, kind):
    folder=receipt.parent
    read=lambda path:json.loads(path.read_text())
    result=read(folder/'results.json')
    evaluator=folder.parent/'evaluator-source.json'
    if result.get('evaluator_source_sha256')!=gate.sha256(evaluator) or result.get('evaluator_source_unchanged') is not True or read(evaluator)!=gate.evaluator_source.snapshot(E):
        raise ValueError('identity executable evaluator source is stale or changed: '+str(folder))
    if result.get('schema')!='sys-identity-calibration-v2' or result.get('variant')!=folder.name or result.get('status')!=('PASS' if kind=='positive' else 'DETECTED'):
        raise ValueError('identity calibration schema, variant or outcome is invalid: '+str(folder))
    if result.get('cleanup') is not True:
        raise ValueError('identity calibration cleanup did not succeed: '+str(folder))
    for name in ('build-launch.log','cleanup.log','city-cleanup.log','network-cleanup.log'):
        if not (folder/name).is_file() or not (folder/name).stat().st_size:
            raise ValueError('identity execution log is missing: '+str(folder/name))
    producers={name:gate.sha256(E/name) for name in calibration.PRODUCERS}
    if result.get('producer_files')!=producers:
        raise ValueError('identity producer dependencies differ from current evaluator: '+str(folder))
    for name,digest in producers.items():
        if gate.sha256(folder.parent/'executed-producers'/name)!=digest:
            raise ValueError('identity archived producer hash mismatch: '+name)
    if result.get('calibrator_sha256')!=gate.sha256(folder.parent/'executed-calibrator.py'):
        raise ValueError('identity calibration runner archive hash mismatch: '+str(folder))
    runtime=read(folder/'runtime-tree.json')
    if runtime!=tree(E.parent/'runtime') or result.get('runtime_tree_sha256')!=tree_hash(runtime):
        raise ValueError('identity City input tree changed: '+str(folder))
    reference=E.parent/'ref-answer/customer-system'
    baseline=read(folder/'reference-tree.json')
    if baseline!=tree(reference) or result.get('reference_tree_sha256')!=tree_hash(baseline):
        raise ValueError('identity candidate tree differs from current reference: '+str(folder))
    module=calibration.module_path(folder.name)
    mutation=read(folder/'mutation.json')
    if result.get('module_path')!=module or mutation!={'edits':calibration.edits(folder.name)} or result.get('mutation_sha256')!=gate.sha256(folder/'mutation.json'):
        raise ValueError('identity mutation differs from the controlled named fault: '+str(folder))
    changed=(reference/module).read_text()
    for edit in mutation['edits']:
        if edit['before']:
            if edit['before'] not in changed:
                raise ValueError('identity mutation no longer applies to current product: '+str(folder))
            changed=changed.replace(edit['before'],edit['after'])
    digest=hashlib.sha256(changed.encode()).hexdigest()
    variant=dict(baseline);variant[module]=digest
    if result.get('original_module_sha256')!=baseline[module] or result.get('variant_module_sha256')!=digest or result.get('variant_tree_sha256')!=tree_hash(variant) or read(folder/'variant-tree.json')!=variant:
        raise ValueError('identity variant source hashes contain unexplained changes: '+str(folder))
    if result.get('receipt_sha256')!=gate.sha256(receipt):
        raise ValueError('identity observation differs from executed receipt: '+str(receipt))
    metadata=[folder/name for name in ('results.json','reference-tree.json','variant-tree.json','runtime-tree.json','mutation.json','build-launch.log','cleanup.log','city-cleanup.log','network-cleanup.log')]
    metadata += [folder.parent/'executed-calibrator.py']+[folder.parent/'executed-producers'/name for name in producers]+[E/name for name in producers]
    return {'evaluator_source':ref(evaluator),'reference_source':{**ref(folder/'reference-tree.json'),'tree_sha256':tree_hash(baseline)},
            'producer':ref(E/'runtime/identity_matrix.py'),'execution_metadata':[ref(path) for path in metadata]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positive-assertions', required=True, type=Path)
    parser.add_argument('--calibration-root', required=True, type=Path)
    parser.add_argument('--negative-root', action='append', default=[], type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = assemble(args.positive_assertions, args.calibration_root / 'positive-matrix', [args.calibration_root]+args.negative_root, list(SCENARIOS), SCENARIOS, FAULTS, ('identity-matrix.json',),validate_calibration)
    result['review_note'] = 'Federated local session revocation only. OIDC code redemption/PKCE verifier, issuer/audience/claim validation, account linkage, provider outage atomicity and long lifetimes require separate evidence.'
    if args.output.exists():
        previous = json.loads(args.output.read_text())
        previous.setdefault('contracts', {}).update(result['contracts']); result = previous
    for contract in EXCLUDED:
        result.get('contracts', {}).pop(contract, None)
    result['excluded_contracts'] = EXCLUDED
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print('Federated signout has verified proposal evidence; OIDC flow remains uncertified pending independent City exchange observations.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError) as error:
        print('certification refused: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
