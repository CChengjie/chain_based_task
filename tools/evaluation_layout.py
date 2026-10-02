"""Resolve node-local evaluator files; legacy flat packages remain readable."""
import json
from pathlib import Path

def relative(root, name):
    root = Path(root)
    layout = root / 'config/layout.json'
    if not layout.is_file():
        return str(name)
    name = str(name)
    paths = json.loads(layout.read_text())['paths']
    first, sep, tail = name.partition('/')
    return paths.get(first, first) + (sep + tail if sep else '')

def path(root, name):
    return Path(root) / relative(root, name)
