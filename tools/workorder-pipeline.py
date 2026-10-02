#!/usr/bin/env python3
"""Read-only source/graph/report audit for the reusable workorder workflow.

Supports the locator ledger/DAG shape used by the specification-first pilot.
It checks traceability, not whether assertions completely implement a requirement.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


CONTRACTS = {"exact", "invariant", "normalized", "alternative", "relational"}
STATES = {"tested", "partial", "planned", "blocked_by_fixture", "documented_context"}
OUTCOMES = {"pass", "fail", "blocked", "not_run"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def inventory(text, profile):
    """Explicit Markdown profile; independent source review is still required."""
    if profile["profile"] != "numbered-markdown-v1":
        raise ValueError("unsupported inventory profile; provide/review a source adapter")
    tables = set(profile.get("independent_tables", []))
    found, current = {}, None
    table_header_seen = False
    for number, line in enumerate(text.splitlines(), 1):
        match = re.match(r"^\*\*(\d+\.\d+(?:\([a-z]\))?)\*\*", line)
        if match:
            current = match[1]
            table_header_seen = False
            if current in found:
                raise ValueError(f"duplicate source locator: {current}")
            found[current] = (number, line)
            continue
        match = re.match(r"^\*\*\(([a-z])\)\*\*", line)
        if match and current:
            locator = re.split(r"[\[(]", current)[0] + f"({match[1]})"
        elif current in tables and line.startswith("|"):
            # The first row is the header, the next is the separator.
            if not table_header_seen:
                table_header_seen = True
                continue
            key = line.split("|", 2)[1].strip().strip("`")
            if not key or re.fullmatch(r"[:\- ]+", key):
                continue
            locator = current + "[" + key + "]"
        else:
            continue
        if locator in found:
            raise ValueError(f"duplicate source locator: {locator}")
        found[locator] = (number, line)
    for locator in tables:
        if locator not in found or not any(k.startswith(locator + "[") for k in found):
            raise ValueError(f"configured independent table absent/empty: {locator}")
    if not found:
        raise ValueError("source adapter found no locators")
    return found


def audit(config_path, report_paths=()):
    config_path = Path(config_path).resolve()
    config = read(config_path)
    base = config_path.parent
    if base.name == "config" and (base / "layout.json").is_file():
        base = base.parent
    resolve = lambda value: (base / value).resolve()
    errors, warnings = [], []
    require = lambda condition, message: errors.append(message) if not condition else None
    source = resolve(config["work_order"])
    text = source.read_text()
    source_hash = digest(source)
    found = inventory(text, config["inventory"])
    dag = read(resolve(config["dag"]))
    ledger = read(resolve(config["ledger"]))
    for name, item in (("DAG", dag), ("ledger", ledger)):
        require(item.get("work_order_sha256") == source_hash, f"{name}: stale work-order hash")
    require(dag.get("work_order") == config["source_key"], "DAG source key differs")
    require(ledger.get("work_order") == config["source_key"], "ledger source key differs")

    cases, cases_by_id, fingerprints = [], {}, {}
    for name in config["registries"]:
        path = resolve(name)
        registry = read(path)
        fingerprints[path.name] = digest(path)
        require(registry.get("work_order_sha256") == source_hash, f"{name}: stale/unpinned work order")
        for annex in registry.get("annex_bindings", []):
            dependency = source.parent.parent / annex["path"]
            require(dependency.is_file() and digest(dependency) == annex["sha256"], f"{name}: stale dependency {annex['path']}")
        for case in registry["cases"]:
            require(case["id"] not in cases_by_id, f"duplicate case ID: {case['id']}")
            cases.append(case)
            cases_by_id[case["id"]] = case
            require(case.get("contract") in CONTRACTS and bool(case.get("expect")), f"invalid contract: {case['id']}")
            for locator, claim in case["provisions"].items():
                require(locator in found, f"{case['id']}: unknown source locator {locator}")
                require(claim in {"tested", "partial", "deferred"}, f"{case['id']}: unknown coverage claim {claim}")

    for label, value in (("DAG", dag), ("ledger", ledger)):
        bindings = value.get("registry_bindings", {})
        require(set(bindings) == set(fingerprints), f"{label}: registry set differs")
        for name, fingerprint in fingerprints.items():
            require(bindings.get(name, {}).get("sha256") == fingerprint, f"{label}: stale registry {name}")

    dependencies = {}
    for case_id, case in cases_by_id.items():
        if "depends_on" not in case:
            if config.get("require_explicit_dependencies", False):
                errors.append(f"{case_id}: missing explicit depends_on")
            continue
        deps = case["depends_on"]
        require(isinstance(deps, list) and all(isinstance(key, str) for key in deps), f"{case_id}: invalid depends_on")
        if not isinstance(deps, list) or not all(isinstance(key, str) for key in deps):
            continue
        require(len(set(deps)) == len(deps) and all(key in cases_by_id for key in deps), f"{case_id}: duplicate/dangling execution dependency")
        dependencies[case_id] = set(deps)
    visiting, visited = set(), set()
    def visit(case_id):
        if case_id in visiting:
            errors.append(f"execution dependency cycle: {case_id}")
            return
        if case_id in visited:
            return
        visiting.add(case_id)
        for prerequisite in dependencies.get(case_id, set()):
            visit(prerequisite)
        visiting.remove(case_id)
        visited.add(case_id)
    for case_id in dependencies:
        visit(case_id)
    if len(dependencies) != len(cases_by_id):
        warnings.append("Not all cases declare depends_on; implicit file order/shared-state prerequisites are not audited.")

    nodes = dag["nodes"]
    node_map = {n["locator"]: n for n in nodes}
    case_nodes = dag["executable_nodes"]
    case_map = {n["case_id"]: n for n in case_nodes}
    all_nodes = nodes + case_nodes
    require(len({n["node_id"] for n in all_nodes}) == len(all_nodes), "duplicate DAG node ID")
    require(len(node_map) == len(nodes) and set(node_map) == set(found), "DAG locator inventory differs from source")
    require(len(case_map) == len(case_nodes) and set(case_map) == set(cases_by_id), "DAG executable case inventory differs")
    require(set(ledger["locators"]) == set(found), "ledger locator inventory differs from source")
    supplement_dir = resolve(config["supplements"])
    for node in all_nodes:
        for index in node.get("supplement_ids", []):
            # First three components identify the document; further components
            # identify a uniquely named section inside it.
            document = supplement_dir / ("-".join(index.split("-")[:3]) + ".md")
            require(document.is_file() and index in document.read_text(), f"missing supplement index: {index}")
    for locator, (line, source_line) in found.items():
        node = node_map.get(locator)
        entry = ledger["locators"].get(locator)
        if node is None or entry is None:
            continue
        require(node.get("source") == config["source_key"] and node.get("source_sha256") == source_hash
                and node.get("line") == line and node.get("text") == source_line,
                f"DAG source binding differs: {locator}")
        require(entry == {k: v for k, v in node.items() if k not in {"kind", "locator"}}, f"ledger differs from DAG: {locator}")
        require(entry.get("status") in STATES and bool(entry.get("rationale")), f"missing disposition/reason: {locator}")
        reverse = {c["id"] for c in cases if locator in c["provisions"]}
        require(set(node.get("case_ids", [])) == reverse and len(node.get("case_ids", [])) == len(reverse), f"DAG reverse case links differ: {locator}")
        expected_claims = {c["id"]: (c["provisions"][locator], c["expect"]) for c in cases if locator in c["provisions"]}
        links = node.get("case_claims", [])
        require(len(links) == len(expected_claims) and {c["case_id"]: (c["claim"], c["expect"]) for c in links} == expected_claims,
                f"DAG case claims differ: {locator}")
        parent = re.split(r"[\[(]", locator)[0] if "[" in locator or "(" in locator else None
        children = {n["node_id"] for key, n in node_map.items() if key != locator and re.split(r"[\[(]", key)[0] == locator}
        require(node.get("parent_node_id") == (node_map.get(parent, {}).get("node_id") if parent else None)
                and set(node.get("children_node_ids", [])) == children, f"DAG structural links differ: {locator}")
    for case_id, case in cases_by_id.items():
        node = case_map.get(case_id)
        if node is None:
            continue
        require(all(node.get(k) == case[k] for k in ("contract", "expect", "provisions")), f"DAG case contract differs: {case_id}")
        expected = {node_map[k]["node_id"] for k in case["provisions"] if k in node_map}
        require(set(node.get("requirement_node_ids", [])) == expected, f"DAG case requirement links differ: {case_id}")

    reports = []
    for report_path in report_paths:
        path = Path(report_path).resolve()
        report = read(path)
        run_errors = []
        entries = report.get("cases", [])
        report_map = {c["id"]: c for c in entries}
        if report.get("work_order_sha256") != source_hash:
            run_errors.append("stale work-order hash")
        if len(report_map) != len(entries) or set(report_map) != set(cases_by_id):
            run_errors.append("case inventory differs from current registries")
        for case_id in set(report_map) & set(cases_by_id):
            if any(report_map[case_id].get(k) != cases_by_id[case_id][k] for k in ("contract", "expect", "provisions")):
                run_errors.append(f"case definition differs: {case_id}")
        if any(c.get("status") not in OUTCOMES for c in entries):
            run_errors.append("unknown/missing case outcome")
        require(not run_errors, f"report {path.name}: " + "; ".join(run_errors))
        outcomes = Counter(c.get("status", "not_run") for c in entries)
        # Full execution receipt is stronger than matching a case list. Old
        # pilot reports cannot prove which executable/fixture bytes were run.
        receipt = report.get("execution_bindings")
        receipt_verified = False
        if receipt:
            checks = {"work_order_sha256": source_hash,
                      "dag_sha256": digest(resolve(config["dag"])),
                      "registry_sha256": fingerprints}
            artifacts = receipt.get("artifacts", {})
            required_artifacts = set(config.get("execution_artifacts", []))
            receipt_verified = (all(receipt.get(key) == value for key, value in checks.items())
                                and bool(artifacts) and required_artifacts <= set(artifacts)
                                and receipt.get("unchanged_at_finish") is True)
            for relative, fingerprint in artifacts.items():
                artifact = resolve(relative)
                matches = artifact.is_file() and digest(artifact) == fingerprint
                require(matches, f"report {path.name}: changed execution artifact {relative}")
                receipt_verified = receipt_verified and matches
            require(receipt_verified, f"report {path.name}: stale/incomplete execution bindings")
            warnings.append(f"{path.name}: execution receipt does not by itself establish semantic coverage or fixture independence")
        else:
            warnings.append(f"{path.name}: legacy report has no executable/fixture execution receipt; freshness is checked only against source and case definitions")
        complete_with_passing_cases = []
        for locator, entry in ledger["locators"].items():
            linked = [case_id for case_id in entry["case_ids"] if cases_by_id[case_id]["provisions"][locator] != "deferred"]
            if entry["status"] == "tested" and linked and all(report_map.get(key, {}).get("status") == "pass" for key in linked):
                complete_with_passing_cases.append(locator)
        reports.append({"path": str(path), "sha256": digest(path), "generated_at": report.get("generated_at"),
                        "candidate": report.get("candidate"), "definition_checks_pass": not run_errors,
                        "execution_receipt_verified": receipt_verified, "case_outcomes": dict(outcomes),
                        "declared_full_locators_with_all_linked_cases_pass": len(complete_with_passing_cases),
                        "locator_scope_verified": False,
                        "note": "A case failure may stop before later assertions; no per-locator failure is inferred from it."})

    assessments = Counter(v["status"] for v in ledger["locators"].values())
    runnable = {locator for case in cases for locator, claim in case["provisions"].items() if claim != "deferred" and locator in found}
    percent = lambda count: round(100 * count / len(found), 2)
    warnings += ["The locator denominator is the configured main work order only; inherited and annex documents need separate reviewed inventories/adapters.",
                 "Inventory adapter agreement is not independent proof that unnumbered/multiline obligations and annex requirements were all extracted.",
                 "Callable bodies, assertion-set closure, fixture recovery and negative discrimination are not certified by this structural audit.",
                 "Coverage states are registry declarations; full semantic assertion coverage requires a reviewed obligation/assertion matrix."]
    return {"schema": "workorder-pipeline-audit-v1", "task_id": config["task_id"],
            "config": str(config_path), "source": str(source), "source_sha256": source_hash,
            "gate": "PASS" if not errors else "FAIL", "semantic_full_coverage_verified": False,
            "source_locators": len(found), "dag_requirement_nodes": len(nodes), "cases": len(cases),
            "coverage_declarations": dict(assessments),
            "declared_full_locator_percent": percent(assessments["tested"]),
            "locators_with_runnable_case": len(runnable), "locators_with_runnable_case_percent": percent(len(runnable)),
            "denominator": "all source locators, including documented_context; this is a locator metric, not an assertion-weighted score",
            "reports": reports, "errors": errors, "limitations": warnings}


def markdown(result):
    rows = ["# Workorder pipeline 核查", "", f"Task: `{result['task_id']}`；门禁：**{result['gate']}**。", "",
            f"来源定位点 {result['source_locators']}，case {result['cases']}。完整覆盖声明 {result['declared_full_locator_percent']}%，已有可执行 case 关联 {result['locators_with_runnable_case_percent']}%。", "",
            "以上为声明/关联统计，不是已核实的完整需求覆盖率。", "", "| 报告 | Case 结果 | 定义一致 | 执行指纹核实 |", "| --- | --- | --- | --- |"]
    for report in result["reports"]:
        rows.append(f"| {Path(report['path']).name} | {report['case_outcomes']} | {report['definition_checks_pass']} | {report['execution_receipt_verified']} |")
    rows += ["", "## 错误", ""] + ["- " + error for error in result["errors"]]
    rows += ["", "## 证据限制", ""] + ["- " + warning for warning in result["limitations"]]
    return "\n".join(rows) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--report", type=Path, action="append", default=[])
    parser.add_argument("--json", type=Path)
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.config, args.report)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"CONFIG_ERROR: {error}")
        return 30
    for path, output in ((args.json, json.dumps(result, ensure_ascii=False, indent=2) + "\n"), (args.markdown, markdown(result))):
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(output)
    print(json.dumps({key: result[key] for key in ("task_id", "gate", "source_locators", "cases", "coverage_declarations", "declared_full_locator_percent", "locators_with_runnable_case_percent", "errors")}, ensure_ascii=False))
    return 0 if result["gate"] == "PASS" else 10


if __name__ == "__main__":
    raise SystemExit(main())
