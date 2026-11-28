"""Execute tests. `DockerRunner` is for anything real; `LocalRunner` is for fixtures we wrote.

The code under test runs in the same process as the test runner, so it can forge its own report.
Treat a single grade of adversarial code accordingly.
"""

import os
import re
import subprocess
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path

DIGEST_PINNED = re.compile(r"(?:[A-Za-z0-9][A-Za-z0-9._:/-]*@)?sha256:[0-9a-f]{64}")


@dataclass
class Run:
    status: str                     # ok | collection_error | timeout | resource | infrastructure
    results: dict = field(default_factory=dict)


def classify(code, layout, report):
    results, collection_errors = layout.parse(report)
    if code == 137:
        return Run("resource", results)
    if code not in (0, 1, 2, 3, 4, 5):
        return Run("infrastructure")
    if collection_errors or code in (2, 3, 4):
        return Run("collection_error", results)
    if not results or Path(report).is_symlink():
        return Run("infrastructure")
    return Run("ok", results)


class DockerRunner:
    """No network, read-only checkout and root filesystem, no capabilities, bounded resources."""

    isolation = "docker: network none, read-only, cap-drop all"

    def __init__(self, image, layout, timeout=900, memory="4g", cpus="2"):
        if not DIGEST_PINNED.fullmatch(image):
            raise ValueError("image must be pinned by sha256 digest")
        self.image, self.layout, self.timeout, self.memory, self.cpus = image, layout, timeout, memory, cpus

    def command(self, tree, out, paths, name):
        return ["docker", "run", "--rm", "--name", name, "--pull", "never", "--network", "none",
                "--read-only", "--tmpfs", "/tmp", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", "--user", "65534:65534",
                "--memory", self.memory, "--cpus", self.cpus, "--pids-limit", "512",
                "-v", f"{tree}:/work:ro", "-v", f"{out}:/out", "-w", "/work",
                "-e", "HOME=/tmp", "-e", "PYTHONPATH=/work:/work/src",
                "-e", "PYTHONDONTWRITEBYTECODE=1", self.image,
                self.layout.interpreter, *self.layout.command("/out/report.xml", paths)]

    def __call__(self, tree, paths=None):
        name = f"cutin-{uuid.uuid4().hex}"
        with tempfile.TemporaryDirectory() as out:
            os.chmod(out, 0o777)
            os.chmod(tree, 0o755)
            command = self.command(tree, out, paths or self.layout.default_paths, name)
            try:
                code = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                      timeout=self.timeout).returncode
            except subprocess.TimeoutExpired:
                subprocess.run(["docker", "kill", name], capture_output=True)
                return Run("timeout")
            except OSError:
                return Run("infrastructure")
            return classify(code, self.layout, Path(out) / "report.xml")


class LocalRunner:
    """NO sandbox and NO network block. Only for code written by this repository's tests."""

    isolation = "none"

    def __init__(self, interpreter, layout, *, trusted_fixture, timeout=120):
        if trusted_fixture is not True:
            raise ValueError("LocalRunner runs code unsandboxed; use DockerRunner")
        self.interpreter, self.layout, self.timeout = interpreter, layout, timeout

    def __call__(self, tree, paths=None):
        with tempfile.TemporaryDirectory() as out:
            report = Path(out) / "report.xml"
            env = {"PATH": os.environ.get("PATH", ""), "HOME": out, "PYTHONDONTWRITEBYTECODE": "1",
                   "PYTHONPATH": os.pathsep.join([str(tree), str(Path(tree) / "src")])}
            command = [self.interpreter,
                       *self.layout.command(str(report), paths or self.layout.default_paths)]
            try:
                code = subprocess.run(command, cwd=tree, env=env, capture_output=True,
                                      timeout=self.timeout).returncode
            except subprocess.TimeoutExpired:
                return Run("timeout")
            except OSError:
                return Run("infrastructure")
            return classify(code, self.layout, report)
