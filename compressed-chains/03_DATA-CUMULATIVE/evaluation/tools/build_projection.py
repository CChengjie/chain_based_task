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


def data_probe_inventory(receipt, step, assertion, observable_id, expected_binding):
    """Validate DATA's complete static inventory and its scoped gaps strictly."""
    from data_probe import GROUPS, planned_checks
    group = step.get('group', 'all')
    if group not in (*GROUPS, 'all'):
        raise ValueError('unknown DATA probe group')
    plan = planned_checks(group)
    definitions = {row['id']: row for row in plan}
    checks = receipt.get('checks')
    if not isinstance(checks, list) or any(not isinstance(row, dict) for row in checks):
        raise ValueError('malformed DATA check inventory')
    by_id = {row.get('id'): row for row in checks}
    if len(by_id) != len(checks) or set(by_id) != set(definitions):
        raise ValueError('DATA receipt does not contain the complete fixed check inventory')
    for name, definition in definitions.items():
        row = by_id[name]
        if any(row.get(key) != definition[key] for key in ('observable_id', 'group')):
            raise ValueError('DATA check identity has changed ownership or group')
        if definition['observable_id'] == 'CONTROL' and row.get('status') != 'PASS':
            raise ValueError('DATA control did not complete successfully')
    groups = GROUPS if group == 'all' else (group,)
    if any(receipt.get('groups', {}).get(name, {}).get('completed') is not True for name in groups):
        raise ValueError('DATA group did not reach its completion boundary')
    # Match the source-authored predicate byte-for-byte. This recognizes no
    # arbitrary jq and binds both the selected check and complete inventory.
    inventory = json.dumps(sorted(definitions))
    prefix = inventory + ' as $inventory | '
    predicate = assertion.get('matcher', {}).get('predicate', '')
    if not predicate.startswith(prefix):
        raise ValueError('DATA assertion lacks its fixed inventory predicate')
    try:
        selected, _ = json.JSONDecoder().raw_decode(predicate[len(prefix):])
    except ValueError as error:
        raise ValueError('DATA assertion check is malformed') from error
    if not isinstance(selected, str) or selected not in definitions or definitions[selected]['observable_id'] != observable_id:
        raise ValueError('DATA assertion check does not belong to its observable')
    controls = json.dumps(sorted(row['id'] for row in plan if row['observable_id'] == 'CONTROL'))
    expected = (prefix + json.dumps(selected) + ' as $wanted | ' + controls + ' as $controls | '
                '(.schema == "data-behavior-probe-v1") and (.group == ' + json.dumps(group) + ') and '
                '(.source_binding == ' + json.dumps(expected_binding, sort_keys=True) + ') and '
                '(.groups[' + json.dumps(group) + '].completed == true) and '
                '(.status == "PASS" or .status == "PARTIAL" or .status == "FAIL") and '
                '((.checks | map(.id) | sort) == $inventory) and '
                '([.checks[] | select(.id as $id | $controls | index($id) != null)] | all(.[]; .status == "PASS")) and '
                '([.checks[] | select(.id == $wanted)] | length == 1 and all(.[]; .status == "PASS"))')
    if predicate != expected:
        raise ValueError('DATA assertion does not use the exact fixed receipt predicate')
    gaps = receipt.get('coverage_gaps')
    known = observable_source_index((TASK / 'R/contract-dag.yaml').read_text())
    if not isinstance(gaps, list):
        raise ValueError('DATA coverage gaps are malformed')
    target_group = definitions[selected]['group']
    for gap in gaps:
        if not isinstance(gap, dict) or set(gap) != {'group', 'observable_ids', 'reason'}:
            raise ValueError('DATA coverage gap has unknown shape')
        ids = gap['observable_ids']
        if gap['group'] not in groups or not isinstance(gap['reason'], str) or not gap['reason'].strip() or not isinstance(ids, list) or not ids or any(not isinstance(oid, str) for oid in ids) or len(ids) != len(set(ids)) or any(oid != 'CONTROL' and oid not in known for oid in ids):
            raise ValueError('DATA coverage gap has unknown scope')
        if gap['group'] == target_group and ('CONTROL' in ids or observable_id in ids):
            raise ValueError('DATA observable has a remaining verification gap')
    if receipt.get('status') == 'PARTIAL' and not gaps:
        raise ValueError('DATA partial receipt omitted its gap explanation')
    return [selected], True


def check_probe_receipt(receipt, step, assertion, kind, observable_id=None):
    schemas = {"semantic-matrix": "sys-semantic-matrix-v1", "long-horizon": "sys-long-horizon-v1",
               "publication-initial": "sys-publication-matrix-v1", "publication-lifecycle": "sys-publication-matrix-v1",
               "network-window": "sys-network-probe-v1", "mail": "sys-mail-probe-v1", "identity-matrix": "sys-identity-matrix-v1",
               "attachment-receipts": "sys-attachment-receipts-v1", "build-identity": "sys-build-identity-v1"}
    probe = step.get("probe")
    data_probe = step.get("op") == "data_probe"
    expected_schema = "data-behavior-probe-v1" if data_probe else schemas.get(probe, "sys-foundation-probe-v1")
    if step.get("op") not in {"sys_probe", "data_probe"} or receipt.get("schema") != expected_schema:
        raise ValueError("probe receipt does not belong to assertion operation")
    if not data_probe and probe not in schemas and receipt.get("case_id") != probe:
        raise ValueError("probe receipt belongs to a different case")
    if data_probe:
        if receipt.get("group") != step.get("group", "all"):
            raise ValueError("DATA receipt belongs to a different fixed group")
        expected_binding = {"task_id": "03_DATA-CUMULATIVE",
                            "work_order_sha256": sha256(TASK / "R/work-order.md"),
                            "behavior_sha256": sha256(TASK / "R/acceptance-behavior.md"),
                            "integration_boundary_sha256": sha256(TASK / "annexes/integration-boundary.md")}
        if receipt.get("source_binding") != expected_binding:
            raise ValueError("DATA receipt does not bind the current normative inputs")
    if probe in {"publication-initial", "publication-lifecycle"} and receipt.get("mode") != probe.removeprefix("publication-"):
        raise ValueError("publication receipt belongs to a different phase")
    valid_statuses = {"PASS", "PARTIAL", "FAIL"} if data_probe else {"PASS", "FAIL"}
    status = receipt.get("status") if data_probe else str(receipt.get("status", "")).upper()
    if status not in valid_statuses or (not data_probe and relevant_coverage_gap(receipt.get("coverage_gaps"), observable_id)):
        raise ValueError("incomplete/error probe receipt cannot certify coverage")
    checks = receipt.get("checks", [])
    if not isinstance(checks, list) or any(not isinstance(c, dict) or not isinstance(c.get("id"), str) for c in checks):
        raise ValueError("malformed probe checks")
    by_id = {c["id"]: c for c in checks}
    if len(checks) != len(by_id):
        raise ValueError("duplicate probe check identities")
    specification = data_probe_inventory(receipt, step, assertion, observable_id, expected_binding) if data_probe else probe_check_spec(assertion)
    if specification is None:
        raise ValueError("receipt does not execute the assertion's exact check inventory")
    names, require_status = specification
    if probe in {"publication-initial", "publication-lifecycle"}:
        from publication_matrix import validate_calibration_selection
        validate_calibration_selection(receipt, kind, names)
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
        source_required=True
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
                if step.get("op") in {"sys_probe", "data_probe"}:
                    check_probe_receipt(read(raw_path), step, assertion, kind, binding.get('observable_id'))
        else:
            raise ValueError("calibration requires actual assertions-jsonl or probe-json receipt")
        observed.update(aids)
    return observed


def checked_certification_blockers(readiness, nodes, calibration):
    """Unresolved semantic gaps cannot be overwritten by a calibration claim."""
    blockers = readiness.get("active_certification_blockers", {})
    if not isinstance(blockers, dict):
        raise ValueError("active certification blockers must be an object")
    for cid, blocker in blockers.items():
        statements = {o["id"]: hashlib.sha256(o["statement"].encode()).hexdigest()
                      for o in nodes.get(cid, {}).get("observables", [])}
        reviewed = blocker.get("observable_statement_sha256") if isinstance(blocker, dict) else None
        if (not statements or not isinstance(reviewed, dict) or not reviewed
                or any(statements.get(oid) != digest for oid, digest in reviewed.items())
                or not isinstance(blocker.get("reason"), str) or not blocker["reason"].strip()):
            raise ValueError("stale or malformed active certification blocker: " + cid)
        claimed = set(calibration.get(cid, {}).get("verified_observable_ids", []))
        if claimed.intersection(reviewed):
            raise ValueError("unresolved semantic certification blocker: " + cid + ": " + blocker["reason"])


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


def source_clause(ref, provision):
    paths = {
        ("01_FND-CUMULATIVE", "R/work-order.md"): EVALUATION / "runtime/foundation/source-snapshots/C311-REF-FND/R/work-order.md",
        ("02_SYS-CUMULATIVE", "R/work-order.md"): EVALUATION / "runtime/foundation/R/work-order.md",
        ("03_DATA-CUMULATIVE", "R/work-order.md"): TASK / "R/work-order.md",
        ("03_DATA-CUMULATIVE", "R/acceptance-behavior.md"): TASK / "R/acceptance-behavior.md",
    }
    path = paths.get((ref.get("task_id"), ref.get("artifact")))
    if path is None or not isinstance(provision, str):
        raise ValueError("supersession source is not a bound normative work order")
    match = re.fullmatch(r"(\d+\.\d+)(?:\(([a-z])\))?", provision)
    if not match:
        raise ValueError("supersession source clause is malformed")
    text = path.read_text()
    found = re.search(r"(?m)^\*\*" + re.escape(match[1]) + r"\*\*", text)
    if not found:
        raise ValueError("supersession references missing source clause: " + provision)
    tail = text[found.start():]
    following = re.search(r"(?m)^\*\*\d+\.\d+\*\*", tail[len(found[0]):])
    section = tail[:len(found[0]) + following.start()] if following else tail
    if match[2] and "**(" + match[2] + ")**" not in section:
        raise ValueError("supersession references missing source subclause: " + provision)
    return section


def resolve_applicability(dag, review):
    nodes = {node["contract_id"]: node for node in dag["nodes"]}
    owners = {item["id"]: cid for cid, node in nodes.items() for item in node["observables"]}
    rules = {rule["contract_id"]: rule for rule in review["rules"]}
    if len(rules) != len(review["rules"]):
        raise ValueError("duplicate supersession rule")
    mappings = {}
    for cid, rule in rules.items():
        if cid not in nodes or nodes[cid]["scope"] != "inherited":
            raise ValueError("only inherited identities may be superseded: " + cid)
        entries = rule.get("observable_replacements", [])
        expected = {item["id"] for item in nodes[cid]["observables"]}
        if len(entries) != len(expected) or {item.get("observable_id") for item in entries} != expected:
            raise ValueError("incomplete supersession observable mapping: " + cid)
        if not rule.get("source_refs") or not rule.get("reason", "").strip():
            raise ValueError("supersession lacks normative explanation: " + cid)
        concrete = False
        for ref in rule["source_refs"]:
            if not ref.get("provisions"):
                raise ValueError("supersession has no source provision")
            for provision in ref["provisions"]:
                source_clause(ref, provision)
                concrete = concrete or provision not in {"1.1", "1.2", "1.3"}
        if not concrete:
            raise ValueError("general delivery priority alone cannot supersede an obligation")
        mapped = set()
        for entry in entries:
            targets = entry.get("replacement_observable_ids")
            if not isinstance(targets, list) or len(targets) != len(set(targets)) or any(oid not in owners for oid in targets):
                raise ValueError("unknown or duplicate replacement observable: " + entry["observable_id"])
            if not targets:
                retirement = rule.get("retirement", {})
                schema = retirement.get("schema_contract_id")
                preserved = retirement.get("preserved_product_contract_ids", [])
                if (entry.get("disposition") != "retired" or not entry.get("reason", "").strip()
                        or retirement.get("kind") != "removed_declaration_member"
                        or retirement.get("member") != "seed_accounts"
                        or schema != "DATA-DELIVERY-DECLARATION" or schema not in nodes or schema in rules
                        or set(preserved) != {"SYS-CITY-PEOPLE-PROVISIONING", "SYS-ACCOUNT-RECORD"}
                        or any(target not in nodes or target in rules for target in preserved)):
                    raise ValueError("unexplained or non-declaration retirement: " + entry["observable_id"])
                declaration_refs = [ref for ref in rule["source_refs"] if ref.get("task_id") == dag["task_id"] and "17.2" in ref["provisions"]]
                if not declaration_refs:
                    raise ValueError("retirement must cite the new exact declaration schema")
                declaration = source_clause(declaration_refs[0], "17.2")
                if "top-level keys" not in declaration or "seed_accounts" in declaration:
                    raise ValueError("source does not remove the declared member")
            mappings[entry["observable_id"]] = targets
            mapped.update(owners[target] for target in targets)
        if mapped != set(rule.get("replacement_contract_ids", [])):
            raise ValueError("replacement Contract and observable inventories differ: " + cid)
    def terminals(oid, visiting=()):
        if oid in visiting:
            raise ValueError("observable replacement chain contains a cycle")
        if owners[oid] not in rules:
            return {oid}
        return {target for intermediate in mappings[oid] for target in terminals(intermediate, visiting + (oid,))}
    resolved = {oid: sorted(terminals(oid)) for oid in mappings}
    terminal_contracts = {cid: sorted({owners[target] for item in rule["observable_replacements"]
                                     for target in resolved[item["observable_id"]]}) for cid, rule in rules.items()}
    incoming = {cid: [] for cid in nodes}
    for edge in dag["edges"]:
        incoming[edge["to"]].append(edge["from"])
    effective = {cid: sorted({target for dependency in dependencies
                              for target in terminal_contracts.get(dependency, [dependency])})
                 for cid, dependencies in incoming.items()}
    order = []; remaining = set(nodes)
    while remaining:
        ready = [node["contract_id"] for node in dag["nodes"] if node["contract_id"] in remaining
                 and not (set(effective[node["contract_id"]]) & remaining)]
        if not ready:
            raise ValueError("effective prerequisite graph contains a cycle")
        order.extend(ready); remaining.difference_update(ready)
    for key, value in (("effective_prerequisites", effective), ("terminal_replacement_contracts", terminal_contracts)):
        declared = review.get(key)
        if key == "effective_prerequisites" and isinstance(declared, dict) and set(declared) <= set(nodes):
            declared = {cid: declared.get(cid, []) for cid in nodes}
        if declared != value:
            raise ValueError("reviewed " + key + " differs from recursive current obligations")
    return {"rules": rules, "incoming": incoming, "effective_prerequisites": effective,
            "terminal_replacement_contracts": terminal_contracts, "resolved_observables": resolved,
            "topological_order": order}


def case_assertions(cases):
    for case in cases:
        for step in case["steps"]:
            for operation in step.get("requests", []) if step.get("op") == "sequence" else [step]:
                for assertion in operation.get("assertions", []):
                    yield case, operation, assertion


def observable_gap_report(node, observations, unverified, calibration, reviewed):
    """Explain missing evidence without changing certification or judging product behavior."""
    result = []
    for observation in observations:
        oid = observation["observable_id"]
        if oid not in unverified:
            continue
        aids = observation["assertion_ids"]
        if not aids:
            categories = ["missing_executable_observation"]
            detail = "No executable assertion is bound to this requirement; no product result is inferred."
        else:
            categories = ["missing_current_calibration"]
            missing = [name for name, present in (
                ("complete semantic review", oid in calibration.get("semantic_reviews", {})),
                ("positive receipts", bool(calibration.get("positive_evidence"))),
                ("core-defect negative receipts", bool(calibration.get("negative_evidence")))) if not present]
            detail = ("Bound assertions: " + ", ".join(aids) + ". " +
                      ("Missing " + ", ".join(missing) + ". " if missing else "") +
                      "This observable has not passed the current complete certification checks; mapped assertions alone do not establish semantic completeness.")
        result.append({"observable_id": oid, "statement": observation["statement"],
                       "source_refs": node["behavior_refs"], "assertion_ids": aids,
                       "categories": categories, "detail": detail,
                       "contract_review_gaps": reviewed.get("remaining_semantic_gaps", []),
                       "review_gap_scope": "Contract-level review boundaries, not an independently adjudicated defect in every observable.",
                       "product_failure_inferred": False})
    return result


def supplemental_source_resolutions(unresolved, resolutions, manifest, task, task_id):
    """Retain compiler diagnostics and resolve only explicit, local source bindings."""
    reviewed = {item["artifact"]: item for item in resolutions["sources"]}
    sources = {item["artifact"]: item for item in manifest["sources"]}
    allowed = {"B/current-system.md", "annexes/city-directory.json", "annexes/export-schemas.md",
               "annexes/integration-boundary.md", "annexes/translation-catalogue.json",
               "runtime/README.md", "runtime/city-services.yml"}
    result = []
    for compiler in unresolved:
        artifact = compiler["artifact"]
        row = {"compiler_reference": compiler, "certification_evidence": False}
        if artifact in {"DELIVERY-NOTES.md", "docker-compose.yml"}:
            row.update(status="candidate_output_not_normative_input",
                       explanation="This is a required candidate output. The compiler does not load it; its presence and behavior require candidate assertions, not a missing normative attachment finding.")
        elif artifact == "B/current-system.md" and compiler["task_id"] != task_id:
            row.update(status="inherited_description_not_rebound",
                       explanation="The current DATA baseline description is explicitly bound, but is not evidence for the historical SYS baseline description. The inherited compiler diagnostic is retained.")
        elif artifact in reviewed and reviewed[artifact].get("sha256"):
            if artifact not in allowed or not (task / artifact).resolve().is_relative_to(task.resolve()):
                raise ValueError(f"unsupported source resolution: {artifact}")
            record = reviewed[artifact]
            actual = sha256(task / artifact)
            if actual != record["sha256"] or (artifact in sources and actual != sources[artifact]["sha256"]):
                raise ValueError(f"source resolution hash mismatch: {artifact}")
            row.update(status="explicit_current_source_binding", resolution=record["resolution"],
                       artifact=artifact, sha256=actual,
                       resolution_record="review/data-source-resolutions.json",
                       source_manifest_record=sources.get(artifact),
                       explanation="Current task bytes match the explicit reviewed binding. This resolves source availability only; it does not certify product behavior or replace the compiler's inherited diagnostic.")
        else:
            row.update(status="unresolved_normative_source",
                       explanation="No explicit reviewed local source binding was supplied; source availability remains unresolved.")
        result.append(row)
    return result


def build():
    dag_path = TASK / "R/contract-dag.yaml"
    dag = yaml.safe_load(dag_path.read_text())
    bindings = read(EVALUATION / "review/assertion-bindings.json")
    if bindings["dag_sha256"] != sha256(dag_path):
        raise ValueError("assertion bindings target a different DAG")
    if bindings.get("unbound_assertions"):
        raise ValueError("unbound legacy assertions require an explicit disposition")
    applicability = resolve_applicability(dag, read(EVALUATION / "review/data-supersession.json"))
    readiness = read(EVALUATION / "review/data-certification-readiness.json")
    if readiness["dag_sha256"] != sha256(dag_path):
        raise ValueError("reporting readiness targets a different DAG")
    readiness_nodes = {node["contract_id"]: node for node in readiness["contracts"]}
    source_observables = {node["contract_id"]: {item["id"]: item["statement"] for item in node["observables"]} for node in dag["nodes"]}
    for cid, reviewed in readiness_nodes.items():
        for observation in reviewed["observables"]:
            statement = source_observables.get(cid, {}).get(observation["observable_id"])
            if statement != observation["statement"] or hashlib.sha256(statement.encode()).hexdigest() != observation["statement_sha256"]:
                raise ValueError(f"reporting readiness observable differs from DAG: {cid}")
    source_resolutions = supplemental_source_resolutions(
        dag["source_resolution"]["unresolved_source_refs"],
        read(EVALUATION / "review/data-source-resolutions.json"),
        read(EVALUATION / "review/data-source-manifest.json"), TASK, dag["task_id"])
    supersession = applicability["rules"]
    calibration_path = EVALUATION / "review/contract-calibration.json"
    calibration = read(calibration_path).get("contracts", {}) if calibration_path.exists() else {}
    cases = read(EVALUATION / "config/cases.json")["cases"]
    node_map = {n["contract_id"]: n for n in dag["nodes"]}
    checked_certification_blockers(readiness, node_map, calibration)
    observable_map = {o["id"]: n["contract_id"] for n in dag["nodes"] for o in n["observables"]}
    assertion_map = {a["id"]: (c, step, a) for c, step, a in case_assertions(cases)}
    if len(assertion_map) != sum(1 for _ in case_assertions(cases)):
        raise ValueError("duplicate executable assertion identity")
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
    incoming = applicability["incoming"]
    effective = applicability["effective_prerequisites"]
    order = applicability["topological_order"]
    projection_nodes = []
    ledger = []
    for node in dag["nodes"]:
        cid = node["contract_id"]
        observation_ids = [o["id"] for o in node["observables"]]
        observations = []
        classes = set()
        for observable in node["observables"]:
            aids = by_observable.get(observable["id"], [])
            kinds = {"integration" if assertion_map[aid][1].get("op", "request") not in {"static", "hash"} else "static" for aid in aids}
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
        gaps = [] if is_superseded else observable_gap_report(
            node, observations, unverified, node_calibration, readiness_nodes.get(cid, {}))
        limitations = [f"{gap['observable_id']} ({'; '.join(ref['task_id'] + ':' + ','.join(ref['provisions']) for ref in gap['source_refs'])}): {gap['statement']} {gap['detail']}" for gap in gaps]
        limitations += ["Recorded Contract-level semantic boundary (not certification): " + gap
                        for gap in readiness_nodes.get(cid, {}).get("remaining_semantic_gaps", [])] if gaps else []
        projection_node = {
            "contract_id": cid, "title": node["title"], "scope": node["scope"], "weight": node["weight"],
            "prerequisites": incoming[cid], "effective_prerequisites": effective[cid],
            "applicability": "superseded" if is_superseded else "applicable",
            "coverage": None if is_superseded else state, "aggregation": "all_observables",
            "requirement_source_refs": node["behavior_refs"],
            "validation_expectations": {"ref": None if is_superseded else "PASS", "B": None if is_superseded else node_calibration.get("baseline_expectation", "PASS" if node["scope"] == "inherited" else None)},
            "observables": observations, "evidence_classes": sorted(classes),
            "evidence_strength": "strong" if state == "active" and not is_superseded else "none" if not has_assertions else "medium",
            "limitations": [] if state == "active" else ([supersession[cid]["reason"]] if is_superseded else limitations),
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
                       "unverified_observable_ids": projection_node["unverified_observable_ids"],
                       "observable_evidence_gaps": gaps})
    pmap = {n["contract_id"]: n for n in projection_nodes}
    for cid in order:
        node = pmap[cid]
        if node["coverage"] == "active" and any(pmap[dependency]["coverage"] != "active" for dependency in effective[cid]):
            raise ValueError(f"active Contract has uncertified effective prerequisite: {cid}")
    controls = [{"assertion_id": "lifecycle." + name, "purpose": "Evaluator " + name + " precondition", "applies_to": ["candidate", "B", "ref"]} for name in ("build", "startup", "readiness")]
    projection = {"schema": "c311-contract-evaluators-v4", "task_id": dag["task_id"], "profile": dag["profile"],
                  "sources": {"behavior": {"path": "R/acceptance-behavior.md", "sha256": sha256(TASK / "R/acceptance-behavior.md")}, "dag": {"path": "R/contract-dag.yaml", "sha256": sha256(dag_path)}},
                  "topological_order": order, "nodes": projection_nodes,
                  "controls": {"aggregation": "all", "assertions": controls, "assertion_ids": [a["assertion_id"] for a in controls]},
                  "reference_gaps": dag["reference_gaps"],
                  "evidence_policy": {"historical_results_reused": False, "coverage_requires_positive_and_negative_calibration": True,
                                      "unresolved_source_refs": dag["source_resolution"]["unresolved_source_refs"]}}
    case_scopes = {c["id"]: sorted({bound[a["id"]]["scope"] for _, _, a in case_assertions([c])}) for c in cases}
    records = {"schema": "data-requirement-validation-ledger-v1", "dag_sha256": sha256(dag_path), "contracts": ledger,
               "source_obligations": dag["source_obligations"], "case_scopes": case_scopes,
               "unresolved_source_refs": dag["source_resolution"]["unresolved_source_refs"],
               "supplemental_source_resolutions": source_resolutions,
               "reporting_review_boundary": {
                   "path": "review/data-certification-readiness.json", "sha256": sha256(EVALUATION / "review/data-certification-readiness.json"),
                   "reviewed_at_utc": readiness.get("reviewed_at_utc"), "recorded_source_hashes": readiness.get("source_hashes", {}),
                   "note": "The recorded review and its historical source hashes describe evidence gaps. They are not current product implementation or passing calibration evidence; current certification is checked separately."},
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
