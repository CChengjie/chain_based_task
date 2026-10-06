"""Run one owned command and bound cleanup of its entire process group."""
import os
import signal
import subprocess
import time


def _signal_group(pid, sig):
    try:
        os.killpg(pid, sig)
    except ProcessLookupError:
        pass


def execute_owned(argv, *, cwd, env=None, timeout=180, term_grace=1, kill_grace=2):
    """Return the real result, or None after a timeout and bounded cleanup.

    The child starts a fresh session: no caller or unrelated process belongs to
    the group we signal. Raw output is returned only to the internal matcher.
    """
    process = subprocess.Popen(
        argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout)
        return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        _signal_group(process.pid, signal.SIGTERM)
        try:
            process.communicate(timeout=term_grace)
        except subprocess.TimeoutExpired:
            pass
        finally:
            # A child can close its inherited pipes while continuing to run.
            # Kill the owned group even when its parent already exited.
            _signal_group(process.pid, signal.SIGKILL)
        kill_deadline = time.monotonic() + kill_grace
        try:
            process.communicate(timeout=kill_grace)
        except subprocess.TimeoutExpired:
            # Do not wait forever on a pipe inherited by a detached descendant.
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
            try:
                process.wait(timeout=max(0, kill_deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                pass
        return None
