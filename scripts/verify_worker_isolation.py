"""Integration test for DockerRunner on a Linux CI host using an already published image."""

from dataclasses import replace
from pathlib import Path
import sys
import tempfile

from services.common import git
from services.worker.grading import grade
from services.worker.layouts import PYTEST
from services.worker.runners import DockerRunner


# This trusted fixture runs inside the container. Failure before report creation
# produces an unavailable grade on both inputs and fails the outer test.
CHECK = """
import os
import socket
import sys
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree

assert os.getuid() == 65534
assert {name for _, name in socket.if_nameindex()} == {"lo"}
status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
assert int(status["CapEff"].strip(), 16) == 0 and status["NoNewPrivs"].strip() == "1"
for path in ("/", "/work"):
    assert os.statvfs(path).f_flag & os.ST_RDONLY
assert not os.statvfs("/out").f_flag & os.ST_RDONLY
from example import answer
case = Element("testcase", classname="synthetic", name="addition")
if answer != 42:
    SubElement(case, "failure")
ElementTree(case).write(sys.argv[1])
sys.exit(int(answer != 42))
"""


def main(image):
    layout = replace(PYTEST, command=lambda report, paths: ["-c", CHECK, report])
    runner = DockerRunner(image, layout, timeout=40, memory="128m", cpus="1")
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git(repo, "init", "-q")
        module = repo / "example.py"
        module.write_text("answer = 40 + 1\n")
        git(repo, "add", "example.py")
        git(repo, "commit", "-qm", "synthetic base")
        base = git(repo, "rev-parse", "HEAD").decode().strip()
        module.write_text("answer = 40 + 2\n")
        patch = git(repo, "diff", "HEAD").decode()
        manifest = {"base": base, "layout": "pytest", "overlay": {}, "mandatory": ["synthetic::addition"], "runs": 2}
        for candidate, expected in (("", "unresolved"), (patch, "resolved")):
            receipt = grade(repo, manifest, candidate, runner)
            if receipt["verdict"] != expected or receipt["runs"] != 2:
                raise RuntimeError(f"{expected}: observed {receipt['verdict']} ({receipt['reason']})")
            print(f"{expected}: two isolated executions, image {image}")


if __name__ == "__main__":
    main(sys.argv[1])

