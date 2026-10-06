"""Scan raw artifacts; report only relative paths and sentinel hashes."""
import fnmatch, hashlib, json, sys, importlib.util
from pathlib import Path
OWNED = {
    "city-services-context.json", "late-context.json", "foundation-context.json",
    "generated-predicate-values.json", "coverage90-original-compose.json",
    "coverage90-compose.json", "compose-config.raw", "generated-compose.yml",
}
PATTERNS = ("startup-variant-*.env", "startup-variant-*-compose.raw.json",
            "startup-variant-*-compose.json", "startup-variant-*-owned.json", "entrypoint-*.env")
def scan(work, evidence, values, owner=None):
    hits, owned = [], []
    registered_paths=set(); registry_status='absent'
    registry=Path(work)/'ops-owned-projects.json'
    if registry.exists():
        try:
            if not owner: raise ValueError('owned project required')
            spec=importlib.util.spec_from_file_location('ops_cleanup_bindings',Path(__file__).with_name('cleanup_ops_projects.py'))
            bindings=importlib.util.module_from_spec(spec);spec.loader.exec_module(bindings)
            registered_paths={Path(command[command.index('-f')+1]).resolve() for command in bindings.commands(Path(work),owner)}
            registry_status='validated'
        except (ValueError,OSError,TypeError):
            registry_status='invalid_no_exemption'

    for category, root in (("work", Path(work)), ("evidence", Path(evidence))):
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            # Only direct evaluator input artifacts qualify. Nested files and
            # identically named published evidence remain scanned.
            is_owned = category == "work" and (path.resolve() in registered_paths or relative in OWNED or
                ("/" not in relative and any(fnmatch.fnmatchcase(relative, p) for p in PATTERNS)))
            data = path.read_bytes()
            for value in values:
                if not value or value.encode() not in data:
                    continue
                receipt = {"root": category, "path": relative,
                           "sentinel_sha256": hashlib.sha256(value.encode()).hexdigest()}
                (owned if is_owned else hits).append(receipt)
    return {"schema": "c311-sentinel-scan-v2", "raw_hit_count": len(hits),
            "hits": hits, "owned_input_hits": owned,"ops_registry_status":registry_status,"validated_private_ops_config_basenames":sorted(x.name for x in registered_paths)}
if __name__ == "__main__":
    context = json.load(sys.stdin)
    result = scan(context["work"], context["evidence"], context["values"],context.get("owner"))
    result["sentinel_hashes"] = context["hashes"]
    json.dump(result, sys.stdout, indent=2)
    print()
