"""Real Docker regressions for bounded candidate entrypoints."""

import os
import subprocess
import tempfile
import time
import unittest
import uuid
from pathlib import Path


HELPER = Path(__file__).with_name("fnd_entrypoint.sh")
IMAGE = "alpine:3.21"


@unittest.skipUnless(os.environ.get("FND_ENTRYPOINT_DOCKER_TEST") == "1",
                     "set FND_ENTRYPOINT_DOCKER_TEST=1 for Docker integration")
class BoundedEntrypointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not HELPER.is_file():
            raise RuntimeError("bounded entrypoint helper is missing")
        inspected = subprocess.run(["docker", "image", "inspect", IMAGE], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.PIPE, timeout=15)
        if inspected.returncode:
            raise RuntimeError("the controlled Alpine image must be available")

    def run_entrypoint(self, shell_command, timeout="3"):
        container = "fnd-entrypoint-check-" + uuid.uuid4().hex[:16]
        with tempfile.TemporaryDirectory(prefix="fnd-entrypoint-check-") as directory:
            output = Path(directory) / "stdout"
            error = Path(directory) / "stderr"
            state = Path(directory) / "state"
            environment = dict(os.environ, FND_ENTRYPOINT_TEST_STATE=str(state),
                               FND_ENTRYPOINT_TEST_DIRECTORY=directory)
            if timeout is None:
                environment.pop("EVAL_ENTRYPOINT_TIMEOUT", None)
            else:
                environment["EVAL_ENTRYPOINT_TIMEOUT"] = timeout
            script = '''
work_dir="$FND_ENTRYPOINT_TEST_DIRECTORY"
source "$1"
shift
run_bounded_entrypoint "$@"
printf '%s\\t%s\\t%s\\t%s\\n' "$bounded_entrypoint_rc" "$bounded_entrypoint_timed_out" "$bounded_entrypoint_elapsed" "$bounded_entrypoint_timeout" > "$FND_ENTRYPOINT_TEST_STATE"
'''
            began = time.monotonic()
            try:
                completed = subprocess.run(["bash", "-c", script, "fnd-entrypoint-check", str(HELPER),
                    container, str(output), str(error), "docker", "run", "--rm", "--name", container,
                    "--network", "none", IMAGE, "sh", "-c", shell_command],
                    env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
                self.assertEqual(completed.returncode, 0, completed.stderr.decode(errors="replace"))
                self.assertEqual((Path(directory) / "entrypoint-containers").read_text(), container + "\n")
                fields = state.read_text().strip().split("\t")
                self.assertEqual(len(fields), 4)
                result = {"rc": int(fields[0]), "timed_out": fields[1], "elapsed": float(fields[2]),
                          "timeout": int(fields[3]), "stdout": output.read_bytes(),
                          "stderr": error.read_bytes(), "wall_elapsed": time.monotonic() - began}
                inspected = subprocess.run(["docker", "container", "inspect", container],
                    stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=10)
                self.assertNotEqual(inspected.returncode, 0, "managed entrypoint container was left behind")
                processes = subprocess.run(["ps", "-ax", "-o", "pid=,command="], text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
                self.assertEqual(processes.returncode, 0)
                residual = [line for line in processes.stdout.splitlines()
                            if container in line and "docker run" in line]
                self.assertEqual(residual, [], "Docker entrypoint CLI was left behind")
                return result
            finally:
                subprocess.run(["docker", "rm", "-f", container], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=10)

    def test_immediate_output_preserves_terminating_newline(self):
        result = self.run_entrypoint("printf 'version-check\\n'")
        self.assertEqual(result["rc"], 0)
        self.assertEqual(result["timed_out"], "false")
        self.assertEqual(result["stdout"], b"version-check\n")

    def test_nonzero_product_exit_is_preserved(self):
        result = self.run_entrypoint("printf 'product-failure\\n' >&2; exit 7")
        self.assertEqual(result["rc"], 7)
        self.assertEqual(result["timed_out"], "false")
        self.assertIn(b"product-failure\n", result["stderr"])

    def test_blocked_process_times_out_and_is_fully_removed(self):
        result = self.run_entrypoint("printf 'started\\n'; exec sleep 60")
        self.assertEqual(result["stdout"], b"started\n")
        self.assertEqual(result["rc"], 124, "timeout must not masquerade as successful version output")
        self.assertEqual(result["timed_out"], "true")
        self.assertEqual(result["timeout"], 3)
        self.assertGreaterEqual(result["elapsed"], 3)
        self.assertLess(result["wall_elapsed"], 15)

    def test_invalid_timeout_uses_bounded_default(self):
        for value in (None, "0", "601", "not-a-number"):
            with self.subTest(timeout=value):
                result = self.run_entrypoint("exit 0", timeout=value)
                self.assertEqual(result["timeout"], 15)
                self.assertEqual(result["rc"], 0)
                self.assertEqual(result["timed_out"], "false")


if __name__ == "__main__":
    unittest.main()
