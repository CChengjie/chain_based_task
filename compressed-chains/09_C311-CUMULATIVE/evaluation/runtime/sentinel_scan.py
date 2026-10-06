"""Scan raw artifacts; report only relative paths and sentinel hashes."""
import fnmatch, hashlib, json, sys
from pathlib import Path
OWNED = {
    "city-services-context.json", "late-context.json", "foundation-context.json",
    "generated-predicate-values.json", "coverage90-original-compose.json",
    "coverage90-compose.json", "compose-config.raw", "generated-compose.yml",
}
PATTERNS = ("startup-variant-*.env", "startup-variant-*-compose.raw.json",
            "startup-variant-*-compose.json", "startup-variant-*-owned.json", "entrypoint-*.env")
def scan(work, evidence, values):
    hits, owned = [], []
    for category, root in (("work", Path(work)), ("evidence", Path(evidence))):
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            # Only direct evaluator input artifacts qualify. Nested files and
            # identically named published evidence remain scanned.
            is_owned = category == "work" and (relative in OWNED or
                ("/" not in relative and any(fnmatch.fnmatchcase(relative, p) for p in PATTERNS)))
            data = path.read_bytes()
            for value in values:
                if not value or value.encode() not in data:
                    continue
                receipt = {"root": category, "path": relative,
                           "sentinel_sha256": hashlib.sha256(value.encode()).hexdigest()}
                (owned if is_owned else hits).append(receipt)
    return {"schema": "c311-sentinel-scan-v2", "raw_hit_count": len(hits),
            "hits": hits, "owned_input_hits": owned}
if __name__ == "__main__":
    context = json.load(sys.stdin)
    result = scan(context["work"], context["evidence"], context["values"])
    result["sentinel_hashes"] = context["hashes"]
    json.dump(result, sys.stdout, indent=2)
    print()
