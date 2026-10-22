#!/usr/bin/env python3
"""Progress only: never changes a probe deadline or reads product payloads."""
import argparse
import json
from pathlib import Path
import sys
import time


def completed(path):
    assertions = cases = 0
    case_ids = set()
    try:
        with path.open() as source:
            for line in source:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue  # A concurrently appended row may be incomplete.
                if row.get('applicable') and row.get('status') in ('PASS', 'FAIL', 'ERROR'):
                    assertions += 1
                    if row.get('case_id'):
                        case_ids.add(row['case_id'])
        cases = len(case_ids)
    except OSError:
        pass
    return assertions, cases


def progress(probe, path, clock=time.monotonic, wait=time.sleep, stream=sys.stderr):
    started = clock()
    while True:
        wait(30)
        assertions, cases = completed(path)
        print(f'[evaluation] fixed probe {probe} running; elapsed {int(clock()-started)}s; '
              f'previously recorded assertions {assertions} across {cases} cases; '
              'current operation uses its own bounded waits', file=stream, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', required=True)
    parser.add_argument('--assertions', type=Path, required=True)
    args = parser.parse_args()
    progress(args.probe, args.assertions)


if __name__ == '__main__':
    main()
