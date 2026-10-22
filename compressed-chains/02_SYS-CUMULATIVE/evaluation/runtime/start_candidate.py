#!/usr/bin/env python3
"""Bound Compose build/start and emit progress without exposing service output."""
import argparse
from pathlib import Path
import subprocess
import sys
import time
import json
import network_probe


def run(command, output, started, label):
    process = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT)
    try:
        while True:
            try:
                return process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                elapsed = int(time.monotonic()-started)
                print(f'[evaluation] {label}: {elapsed}s (combined limit 900s)', file=sys.stderr, flush=True)
                if elapsed >= 900:
                    process.terminate()
                    try:process.wait(timeout=5)
                    except subprocess.TimeoutExpired:process.kill();process.wait(timeout=5)
                    return 124
    finally:
        if process.poll() is None:process.kill();process.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True)
    parser.add_argument('--compose', required=True)
    parser.add_argument('--log', required=True, type=Path)
    parser.add_argument('--network-state',required=True,type=Path)
    parser.add_argument('--network-context',required=True,type=Path)
    args = parser.parse_args()
    started = time.monotonic()
    with args.log.open('w') as output:
        compose=Path(args.compose)
        prefix=['docker','compose','--project-name',args.project,'--file',args.compose]
        result=run(prefix+['build'],output,started,'candidate build')
        if result:return result
        result=run(['docker','build','--tag',network_probe.IMAGE,str(Path(__file__).parent/'network-probe')],output,started,'passive observer build')
        if result:
            print('controlled network probe unavailable: observer image build',file=output,flush=True)
            return 20
        original=compose.read_bytes()
        try:
            network_probe.prepare(compose,args.project,args.network_state,json.loads(args.network_context.read_text())['env'])
            result=run(prefix+['up','--detach'],output,started,'candidate startup')
            if result:return result
            network_probe.attach(args.network_state)
            return 0
        except (network_probe.ProbeError,OSError,ValueError,KeyError,subprocess.SubprocessError) as error:
            print('controlled network probe unavailable: '+type(error).__name__,file=output,flush=True)
            return 20
        finally:
            # Only the first running container uses the gate. Later CLI/version
            # operations must retain the candidate's original entrypoint/CMD.
            compose.write_bytes(original)

if __name__ == '__main__': sys.exit(main())
