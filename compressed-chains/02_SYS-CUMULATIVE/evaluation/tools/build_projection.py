#!/usr/bin/env python3
"""Project the normative DAG using reviewed one-owner assertion bindings.

This tool never invents a Contract, changes a weight, or treats a passing product
run as calibration. Add reviewed bindings to review/assertion-bindings.json and
explicit positive/negative evidence to review/contract-calibration.json. Missing
calibration remains visible even when existing narrow assertions happen to pass.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import sys

import yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
import evaluator_source

EVALUATION = Path(__file__).resolve().parent.parent
TASK = EVALUATION.parent


def read(path):
    return json.loads(path.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matcher_sha256(matcher):
    return hashlib.sha256(json.dumps(matcher, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def evidence_path(record):
    path = (EVALUATION / record["path"]).resolve()
    if not path.is_relative_to(EVALUATION.resolve()) or not path.is_file():
        raise ValueError(f"invalid calibration evidence path: {record['path']}")
    if record.get("sha256") != sha256(path):
        raise ValueError(f"stale calibration evidence: {record['path']}")
    return path


def probe_check_spec(assertion):
    """Recognize only the evaluator's fixed, named-check predicate, not arbitrary jq."""
    predicate = assertion.get("matcher", {}).get("predicate", "")
    try:
        names, end = json.JSONDecoder().raw_decode(predicate)
    except ValueError:
        return None
    suffix = ' as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'
    status_only_suffix = suffix.replace(' or .pass==true', '')
    if predicate[end:] not in (suffix, status_only_suffix):
        return None
    if not isinstance(names, list) or not names or any(not isinstance(n, str) for n in names) or len(names) != len(set(names)):
        raise ValueError("probe predicate must name unique checks")
    return names, predicate[end:] == status_only_suffix


@lru_cache(maxsize=1)
def observable_source_index(dag_text):
    dag = yaml.safe_load(dag_text)
    return {o['id']: (node['scope'], {p for ref in node['behavior_refs'] if ref['task_id'] == dag['task_id'] for p in ref['provisions']})
            for node in dag['nodes'] for o in node['observables']}


def observable_source_provisions(observable_id):
    """Resolve the reviewed SYS observable locator against its normative node.

    Non-clause IDs and inherited identities cannot disambiguate a scoped gap;
    callers conservatively reject them rather than using the whole node's refs.
    """
    match = re.search(r'\.(\d+)-(\d+)(?:-([a-z]))?$', observable_id or '')
    if not match:
        return None
    clause = match[1] + '.' + match[2]
    subclause = clause + '(' + match[3] + ')' if match[3] else clause
    dag_path = TASK / 'R/contract-dag.yaml'
    if not dag_path.is_file():
        return None
    scope, declared = observable_source_index(dag_path.read_text()).get(observable_id, (None, set()))
    if scope != 'delta':
        return None
    if subclause not in declared and clause not in declared:
        return None
    return {subclause}


def relevant_coverage_gap(gaps, observable_id):
    if not gaps:
        return False
    provisions = observable_source_provisions(observable_id)
    if not provisions or not isinstance(gaps, list):
        return True
    for gap in gaps:
        if not isinstance(gap, dict) or not isinstance(gap.get('reason'), str) or not gap['reason'].strip():
            return True
        provision = gap.get('provision')
        if not isinstance(provision, str) or not re.fullmatch(r'\d+\.\d+(?:\([a-z]\))?', provision):
            return True
        # A parent clause's gap blocks every child; a child gap blocks a
        # parent observable that claims the whole provision.
        if any(p == provision or p.startswith(provision + '(') or provision.startswith(p + '(') for p in provisions):
            return True
    return False


def check_probe_receipt(receipt, step, assertion, kind, observable_id=None):
    schemas = {"semantic-matrix": "sys-semantic-matrix-v1", "long-horizon": "sys-long-horizon-v1",
               "publication-initial": "sys-publication-matrix-v1", "publication-lifecycle": "sys-publication-matrix-v1",
               "network-window": "sys-network-probe-v1", "mail": "sys-mail-probe-v1", "identity-matrix": "sys-identity-matrix-v1",
               "attachment-receipts": "sys-attachment-receipts-v1", "build-identity": "sys-build-identity-v1"}
    probe = step.get("probe")
    expected_schema = schemas.get(probe, "sys-foundation-probe-v1")
    if step.get("op") != "sys_probe" or receipt.get("schema") != expected_schema:
        raise ValueError("probe receipt does not belong to assertion operation")
    if probe not in schemas and receipt.get("case_id") != probe:
        raise ValueError("probe receipt belongs to a different case")
    if probe in {"publication-initial", "publication-lifecycle"} and receipt.get("mode") != probe.removeprefix("publication-"):
        raise ValueError("publication receipt belongs to a different phase")
    if str(receipt.get("status", "")).upper() not in {"PASS", "FAIL"} or relevant_coverage_gap(receipt.get("coverage_gaps"), observable_id):
        raise ValueError("incomplete/error probe receipt cannot certify coverage")
    checks = receipt.get("checks", [])
    if not isinstance(checks, list) or any(not isinstance(c, dict) or not isinstance(c.get("id"), str) for c in checks):
        raise ValueError("malformed probe checks")
    by_id = {c["id"]: c for c in checks}
    if len(checks) != len(by_id):
        raise ValueError("duplicate probe check identities")
    specification = probe_check_spec(assertion)
    if specification is None:
        raise ValueError("receipt does not execute the assertion's exact check inventory")
    names, require_status = specification
    if kind == "positive" and any(name not in by_id for name in names):
        raise ValueError("receipt does not execute the assertion's exact check inventory")
    outcomes = []
    for name in names:
        if name not in by_id:
            continue
        check = by_id[name]
        if "pass" in check:
            if type(check["pass"]) is not bool:
                raise ValueError("probe check pass value is not boolean")
            outcome = "PASS" if check["pass"] else "FAIL"
            if "status" in check and check["status"] != outcome:
                raise ValueError("probe check has conflicting outcomes")
        else:
            outcome = check.get("status")
        if require_status:
            outcome = check.get("status")
        if outcome not in {"PASS", "FAIL"}:
            raise ValueError("probe check was skipped, blocked, or unavailable")
        outcomes.append(outcome)
    wanted = "PASS" if kind == "positive" else "FAIL"
    # A product defect may prevent later observations. An explicit failing check
    # from this assertion still detects it; missing checks alone never do.
    observed = "FAIL" if "FAIL" in outcomes else "PASS"
    if observed != wanted:
        raise ValueError(f"probe checks do not establish {kind} assertion outcome")


def reference_files():
    root=EVALUATION.parent/'ref-answer/customer-system'
    return {str(path.relative_to(root)):sha256(path) for path in sorted(root.rglob('*'))
            if path.is_file() and '.git' not in path.parts and '__pycache__' not in path.parts}


def checked_source_binding(record, required=False):
    source=record.get('reference_source')
    if source is None:
        if required:
            raise ValueError('calibration lacks current reference source binding')
        return
    document=read(evidence_path(source))
    files=document.get('files') if document.get('schema')=='candidate-source-v1' else document
    if not isinstance(files,dict) or files!=reference_files():
        raise ValueError('calibration reference source no longer matches current tree')
    digest=hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if source.get('tree_sha256')!=digest:
        raise ValueError('calibration source manifest digest mismatch')
    if not record.get('producer') or not record.get('execution_metadata'):
        raise ValueError('calibration lacks producer or execution metadata binding')
    evidence_path(record['producer'])
    for metadata in record['execution_metadata']:
        evidence_path(metadata)
    evaluator=record.get('evaluator_source')
    if required and evaluator is None:
        raise ValueError('calibration lacks executable evaluator source binding')
    if evaluator is not None and read(evidence_path(evaluator))!=evaluator_source.snapshot(EVALUATION):
        raise ValueError('calibration executable evaluator source no longer matches')


def checked_evidence(records, kind, allowed, assertion_map):
    if not records:
        raise ValueError(f"calibration requires {kind} evidence")
    observed = set()
    for record in records:
        path = evidence_path(record)
        wanted = "PASS" if kind == "positive" else "DETECTED"
        if record.get("result") != wanted:
            raise ValueError(f"{kind} evidence lacks {wanted}: {record['path']}")
        aids = record.get("assertion_ids", [])
        if not aids or len(aids) != len(set(aids)) or not set(aids) <= set(allowed):
            raise ValueError(f"{kind} evidence must name unique assertions owned by this Contract's verified observables")
        source_required=any(assertion_map[aid][1].get('probe','').startswith('publication-') or assertion_map[aid][1].get('probe')=='identity-matrix' for aid in aids)
        checked_source_binding(record,source_required)
        if record.get("format") == "probe-json":
            receipt = read(path)
            for aid in aids:
                _, step, assertion = assertion_map[aid]
                check_probe_receipt(receipt, step, assertion, kind, allowed[aid].get('observable_id'))
        elif record.get("format") == "assertions-jsonl":
            rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            if any(not isinstance(row, dict) or not row.get("assertion_id") for row in rows):
                raise ValueError("malformed assertion receipt")
            by_id = {row["assertion_id"]: row for row in rows}
            if len(rows) != len(by_id):
                raise ValueError("duplicate assertion receipt identities")
            for aid in aids:
                row = by_id.get(aid, {})
                case, step, assertion = assertion_map[aid]
                binding = allowed[aid]
                expected = {"case_id": case["id"], "contract_id": binding["contract_id"],
                            "observable_id": binding["observable_id"],
                            "applicable": True, "status": "PASS" if kind == "positive" else "FAIL"}
                if any(row.get(k) != v for k, v in expected.items()):
                    raise ValueError(f"receipt assertion does not match current definition/outcome: {aid}")
                digest = row.get('matcher_sha256')
                digest_matches = digest == matcher_sha256(assertion['matcher'])
                if (digest is not None and not digest_matches) or (row.get('matcher') != assertion['matcher'] and not digest_matches):
                    raise ValueError(f"receipt matcher does not match current definition: {aid}")
                if row.get("failure_category") in {"INFRA_ERROR", "CONFIG_ERROR", "infra", "configuration"}:
                    raise ValueError("infrastructure/configuration failure is not a detected product defect")
                observation = record.get("observations", {}).get(aid)
                if not observation:
                    raise ValueError(f"assertion receipt lacks hash-bound raw observation: {aid}")
                raw_path = evidence_path(observation)
                if Path(row.get("evidence", "")).resolve() != raw_path:
                    raise ValueError(f"assertion receipt points to different raw evidence: {aid}")
                if step.get("op") == "sys_probe":
                    check_probe_receipt(read(raw_path), step, assertion, kind, binding.get('observable_id'))
        else:
            raise ValueError("calibration requires actual assertions-jsonl or probe-json receipt")
        observed.update(aids)
    return observed


def checked_semantic_review(node, calibration, verified, by_observable):
    reviews = calibration.get("semantic_reviews", {})
    for observable in node["observables"]:
        oid = observable["id"]
        if oid not in verified:
            continue
        review = reviews.get(oid, {})
        expected_hash = hashlib.sha256(observable["statement"].encode()).hexdigest()
        if review.get("statement_sha256") != expected_hash or review.get("complete") is not True:
            raise ValueError(f"certified observable lacks current complete semantic review: {oid}")
        if set(review.get("assertion_ids", [])) != set(by_observable.get(oid, [])):
            raise ValueError(f"semantic review does not cover current assertion inventory: {oid}")
        if not review.get("rationale", "").strip() or not review.get("scenarios") or review.get("limitations") != []:
            raise ValueError(f"semantic review lacks scenario justification or has remaining gaps: {oid}")


def build():
    dag_path = TASK / "R/contract-dag.yaml"
    dag = yaml.safe_load(dag_path.read_text())
    bindings = read(EVALUATION / "review/assertion-bindings.json")
    if bindings["dag_sha256"] != sha256(dag_path):
        raise ValueError("assertion bindings target a different DAG")
    if bindings.get("unbound_assertions"):
        raise ValueError("unbound legacy assertions require an explicit disposition")
    supersession = {r["contract_id"]: r for r in read(EVALUATION / "review/supersession.json")["rules"]}
    calibration_path = EVALUATION / "review/contract-calibration.json"
    calibration = read(calibration_path).get("contracts", {}) if calibration_path.exists() else {}
    cases = read(EVALUATION / "config/cases.json")["cases"]
    node_map = {n["contract_id"]: n for n in dag["nodes"]}
    observable_map = {o["id"]: n["contract_id"] for n in dag["nodes"] for o in n["observables"]}
    assertion_map = {a["id"]: (c, s, a) for c in cases for s in c["steps"] for a in s.get("assertions", [])}
    bound = {}
    by_observable = {}
    for binding in bindings["bindings"]:
        aid, oid, cid = binding["assertion_id"], binding["observable_id"], binding["contract_id"]
        if aid in bound or aid not in assertion_map:
            raise ValueError(f"duplicate or nonexistent assertion binding: {aid}")
        if observable_map.get(oid) != cid or cid in supersession:
            raise ValueError(f"invalid or superseded assertion owner: {aid}")
        if assertion_map[aid][0]["id"] != binding["case_id"]:
            raise ValueError(f"assertion moved between cases without review: {aid}")
        bound[aid] = binding
        by_observable.setdefault(oid, []).append(aid)
    if set(assertion_map) != set(bound):
        raise ValueError("case assertions and reviewed bindings differ: " + ", ".join(sorted(set(assertion_map) ^ set(bound))))
    for cid, rule in supersession.items():
        if cid not in node_map or node_map[cid]["scope"] != "inherited":
            raise ValueError(f"only inherited identities may be superseded: {cid}")
        expected = {o["id"] for o in node_map[cid]["observables"]}
        actual = {o["observable_id"] for o in rule["observable_replacements"]}
        if expected != actual:
            raise ValueError(f"incomplete supersession observable mapping: {cid}")
        mapped_contracts = {observable_map.get(oid) for entry in rule["observable_replacements"] for oid in entry["replacement_observable_ids"]}
        if mapped_contracts != set(rule["replacement_contract_ids"]):
            raise ValueError(f"replacement Contract and observable inventories differ: {cid}")
        for entry in rule["observable_replacements"]:
            if not entry["replacement_observable_ids"]:
                raise ValueError(f"empty replacement for {entry['observable_id']}")
            for oid in entry["replacement_observable_ids"]:
                if oid not in observable_map or observable_map[oid] in supersession:
                    raise ValueError(f"unresolved or superseded replacement: {oid}")
        if not rule.get("source_refs") or not rule.get("reason"):
            raise ValueError(f"supersession lacks normative explanation: {cid}")
    incoming = {cid: [] for cid in node_map}
    for edge in dag["edges"]:
        incoming[edge["to"]].append(edge["from"])
    effective = {}
    for cid, dependencies in incoming.items():
        effective[cid] = sorted({target for dependency in dependencies
                                 for target in supersession.get(dependency, {}).get("replacement_contract_ids", [dependency])})
    order = []
    remaining = set(node_map)
    while remaining:
        ready = [n["contract_id"] for n in dag["nodes"] if n["contract_id"] in remaining and not (set(effective[n["contract_id"]]) & remaining)]
        if not ready:
            raise ValueError("effective prerequisite graph contains a cycle")
        order.extend(ready)
        remaining.difference_update(ready)
    projection_nodes = []
    ledger = []
    for node in dag["nodes"]:
        cid = node["contract_id"]
        observation_ids = [o["id"] for o in node["observables"]]
        observations = []
        classes = set()
        for observable in node["observables"]:
            aids = by_observable.get(observable["id"], [])
            kinds = {"integration" if assertion_map[aid][1]["op"] not in {"static", "hash"} else "static" for aid in aids}
            classes.update(kinds)
            observations.append({"observable_id": observable["id"], "statement": observable["statement"],
                                 "evaluator_kind": "integration" if "integration" in kinds or not kinds else "static",
                                 "assertion_ids": aids})
        node_calibration = calibration.get(cid, {})
        verified = set(node_calibration.get("verified_observable_ids", []))
        if not verified <= set(observation_ids):
            raise ValueError(f"unknown certified observable: {cid}")
        if verified:
            if any(not by_observable.get(oid) for oid in verified):
                raise ValueError(f"certified observable has no executable assertion: {cid}")
            checked_semantic_review(node, node_calibration, verified, by_observable)
            allowed = {aid: bound[aid] for oid in verified for aid in by_observable[oid]}
            positives = checked_evidence(node_calibration.get("positive_evidence", []), "positive", allowed, assertion_map)
            negatives = checked_evidence(node_calibration.get("negative_evidence", []), "negative", allowed, assertion_map)
            if positives != set(allowed):
                raise ValueError(f"positive receipts do not pass every verified assertion: {cid}")
            if any(not (set(by_observable[oid]) & negatives) for oid in verified):
                raise ValueError(f"negative receipts do not detect a core defect in every verified observable: {cid}")
        unverified = [oid for oid in observation_ids if oid not in verified]
        has_assertions = any(o["assertion_ids"] for o in observations)
        state = "partial" if has_assertions else "deferred"
        if not unverified and has_assertions:
            state = "active"
        is_superseded = cid in supersession
        projection_node = {
            "contract_id": cid, "title": node["title"], "scope": node["scope"], "weight": node["weight"],
            "prerequisites": incoming[cid], "effective_prerequisites": effective[cid],
            "applicability": "superseded" if is_superseded else "applicable",
            "coverage": None if is_superseded else state, "aggregation": "all_observables",
            "requirement_source_refs": node["behavior_refs"],
            "validation_expectations": {"ref": None if is_superseded else "PASS", "B": None if is_superseded else node_calibration.get("baseline_expectation", "PASS" if node["scope"] == "inherited" else None)},
            "observables": observations, "evidence_classes": sorted(classes),
            "evidence_strength": "strong" if state == "active" and not is_superseded else "none" if not has_assertions else "medium",
            "limitations": [] if state == "active" else ([supersession[cid]["reason"]] if is_superseded else ["Existing assertions are narrow observations; unverified observable IDs require complete semantic review and recorded positive/negative calibration."]),
            "unverified_observable_ids": [] if is_superseded else unverified,
            "coverage_reason": supersession[cid]["reason"] if is_superseded else "All observables have reviewed executable evidence and positive/negative calibration." if state == "active" else "Missing calibrated evidence for: " + ", ".join(unverified),
        }
        if is_superseded:
            projection_node["supersession"] = supersession[cid]
        projection_nodes.append(projection_node)
        ledger.append({"contract_id": cid, "applicability": projection_node["applicability"],
                       "source_refs": node["behavior_refs"], "outcome": node["outcome"],
                       "coverage": projection_node["coverage"], "observables": observations,
                       "positive_evidence": node_calibration.get("positive_evidence", []),
                       "negative_evidence": node_calibration.get("negative_evidence", []),
                       "unverified_observable_ids": projection_node["unverified_observable_ids"]})
    pmap = {n["contract_id"]: n for n in projection_nodes}
    for cid in order:
        node = pmap[cid]
        if node["coverage"] == "active" and any(pmap[dependency]["coverage"] != "active" for dependency in effective[cid]):
            raise ValueError(f"active Contract has uncertified effective prerequisite: {cid}")
    controls = [{"assertion_id": "lifecycle." + name, "purpose": "Evaluator " + name + " precondition", "applies_to": ["candidate", "B", "ref"]} for name in ("build", "startup", "readiness")]
    projection = {"schema": "c311-contract-evaluators-v4", "task_id": dag["task_id"], "profile": dag["profile"],
                  "sources": {"behavior": None, "dag": {"path": "R/contract-dag.yaml", "sha256": sha256(dag_path)}},
                  "topological_order": order, "nodes": projection_nodes,
                  "controls": {"aggregation": "all", "assertions": controls, "assertion_ids": [a["assertion_id"] for a in controls]},
                  "reference_gaps": dag["reference_gaps"],
                  "evidence_policy": {"historical_results_reused": False, "coverage_requires_positive_and_negative_calibration": True,
                                      "unresolved_source_refs": dag["source_resolution"]["unresolved_source_refs"]}}
    case_scopes = {c["id"]: sorted({bound[a["id"]]["scope"] for s in c["steps"] for a in s.get("assertions", [])}) for c in cases}
    records = {"schema": "sys-requirement-validation-ledger-v1", "dag_sha256": sha256(dag_path), "contracts": ledger,
               "source_obligations": dag["source_obligations"], "case_scopes": case_scopes,
               "unresolved_source_refs": dag["source_resolution"]["unresolved_source_refs"],
               "note": "Coverage counts are certification counts, not product pass counts. MAY, framing and unresolved external exact forms are not inferred as completed tests."}
    return {EVALUATION / "config/contract-evaluators.json": projection, EVALUATION / "review/requirement-validation-ledger.json": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify deterministic generated files without writing")
    args = parser.parse_args()
    for path, data in build().items():
        content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if args.check:
            if not path.exists() or path.read_text() != content:
                raise ValueError(f"stale generated projection: {path}")
        else:
            path.write_text(content)
    print("projection valid" if args.check else "projection and requirement ledger written")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError) as error:
        print(f"projection error: {error}", file=sys.stderr)
        sys.exit(1)
