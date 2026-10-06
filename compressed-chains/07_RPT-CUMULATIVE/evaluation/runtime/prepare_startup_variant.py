#!/usr/bin/env python3
"""Bind expanded startup-case inputs to a resolved deployment copy.

Preserve the original deployment, fixture/network bindings, and all non-case
inputs. In particular an explicit empty value must remain empty, rather than
being replaced by Compose ${VAR:-default} fallback or observer preparation.
"""
import argparse
import json
import re
from pathlib import Path


def prepare(config, service, env_text):
    inputs = {}
    for line in env_text.splitlines():
        key, separator, value = line.partition('=')
        if not separator or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key):
            raise ValueError('Invalid evaluator-owned startup environment input')
        inputs[key] = value
    environment = config['services'][service].setdefault('environment', {})
    if not isinstance(environment, dict):
        raise ValueError('Startup deployment must contain resolved environment mapping')
    environment.update(inputs)
    return config


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('target', type=Path)
    p.add_argument('service')
    p.add_argument('env_file', type=Path)
    args = p.parse_args()
    config = prepare(json.loads(args.source.read_text()), args.service, args.env_file.read_text())
    args.target.write_text(json.dumps(config, indent=2) + '\n')
