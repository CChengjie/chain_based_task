#!/usr/bin/env python3
"""Run the unchanged shutdown probe against isolated single-defect products."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import calibrate_public_api as runner

E = Path(__file__).resolve().parents[1]
VARIANTS = {
    'positive': ('main.go', '', ''),
    'immediate-close': ('main.go', '\t_ = server.Shutdown(ctx)\n', '\t_ = ctx\n\t_ = server.Close() // calibration: omit graceful opportunity\n'),
    'late-sigterm': ('main.go', '\t<-sig\n', '\t<-sig\n\ttime.Sleep(11*time.Second) // calibration: accept requests and exit beyond the deadline\n'),
}


def execute_probe(base, context):
    with tempfile.TemporaryDirectory(prefix='sys-shutdown-context-') as directory:
        path = Path(directory) / 'context.json'
        path.write_text(json.dumps({key: str(value) if isinstance(value, Path) else value
                                    for key, value in context.items()}))
        result = subprocess.run(['python3', str(runner.PROBE_SOURCE), '--case-id', 'shutdown',
                                 '--base-url', base, '--context-json', str(path)],
                                check=True, capture_output=True, text=True, timeout=180)
        return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    runner.VARIANTS = VARIANTS
    runner.PROBE_SOURCE = E / 'runtime/sys_foundation_probe.py'
    runner.PROBE_MODE = 'shutdown'
    runner.CALIBRATOR_SOURCE = Path(__file__).resolve()
    runner.execute_probe = execute_probe
    for source, name in ((runner.PROBE_SOURCE, 'executed-probe.py'),
                         (Path(__file__), 'executed-calibrator.py'),
                         (Path(runner.__file__), 'executed-harness.py')):
        shutil.copyfile(source, args.output / name)
    results = [runner.run(name, args.output) for name in VARIANTS]
    (args.output / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    return 0 if all(row['status'] in ('PASS', 'DETECTED') for row in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
