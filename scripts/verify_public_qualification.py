"""Hosted isolated acceptance for two worker layouts. Print only public aggregate receipts."""

import json
import shutil
import subprocess
import tempfile
from importlib.metadata import distribution
from pathlib import Path

from services.common import digest, git
from services.worker import diagnostics
from services.worker.grading import grade
from services.worker.layouts import NODE, PYTEST
from services.worker.qualify import node_layout_reasons, qualify
from services.worker.runners import DockerRunner
from services.worker.subsets import content_digest, explore
from services.worker.workspace import checkout

PYTHON_IMAGE = "python@sha256:1aaa65a85fda306ffb8b910824d4e93bdce61e212c7e87168123ea3073b41a1a"
NODE_IMAGE = "node@sha256:8607a9064d4a571140998ae9e52a3b3fcf9cff361d04642d5971e6cd76d39e27"
FORMAT_BASE_COMMIT = "106600ddff11a88554f5fa026db0f4454ec6b3ac"
FORMAT_FIX_COMMIT = "cb7836bd8cfefaacd84b412a0fba10fcc3b353b8"
SEMVER_BASE = "76416081a8413383cf6e24c82cafa438bd076d41"
SEMVER_FIX = "bea6028694a75e840f48b288ac019e9644cfe6e8"
NODE_CONTROL = "d5ea2e957842a0483a1cca9bd34af81e2af1131f"


def revisions(root, project, *commits):
    repo = root / project.split("/")[-1]
    repo.mkdir()
    git(repo, "init", "--bare", "-q")
    git(repo, "fetch", "--quiet", "--depth=1", "--no-tags", f"https://github.com/{project}.git", *commits)
    return repo


class LockedPytestRunner(DockerRunner):
    """Add only the pure-Python test dependencies from the project's locked development environment."""

    def __init__(self, lib):
        super().__init__(PYTHON_IMAGE, PYTEST, timeout=60)
        self.lib = lib
        for package in ("pytest", "iniconfig", "packaging", "pluggy", "pygments"):
            installed = distribution(package)
            for path in installed.files or ():
                if path.is_absolute() or ".." in path.parts or "__pycache__" in path.parts:
                    continue
                source = installed.locate_file(path)
                if source.is_file():
                    target = lib / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, target)

    def command(self, tree, out, paths, name):
        cmd = super().command(tree, out, paths, name)
        i = cmd.index("PYTHONPATH=/work:/work/src")
        cmd[i] += ":/runner"
        cmd[i + 1:i + 1] = ["--mount", f"type=bind,source={self.lib},target=/runner,readonly",
                            "-e", "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1"]
        return cmd


def check_python(root):
    repo = revisions(root, "asottile/tokenize-rt", FORMAT_BASE_COMMIT, FORMAT_FIX_COMMIT)
    runner = LockedPytestRunner(root / "pytest-runtime")
    result = qualify(repo, FORMAT_BASE_COMMIT, FORMAT_FIX_COMMIT, runner, runs=2)
    if not result["qualified"]:
        raise RuntimeError(f"Python qualification held: {result['reasons']}")
    counts = result["attestation"]
    if counts["fail_to_pass"] < 1 or counts["pass_to_pass"] < 1 or counts["flaky"]:
        raise RuntimeError("Missing stable behavioral evidence")
    patch = git(repo, "diff", FORMAT_BASE_COMMIT, FORMAT_FIX_COMMIT, "--", "tokenize_rt.py").decode()
    for candidate, expected in (("", "unresolved"), (patch, "resolved")):
        receipt = grade(repo, result["private"]["manifest"], candidate, runner)
        if (receipt["verdict"], receipt["runs"]) != (expected, 2):
            raise RuntimeError(f"Python grade: {receipt['verdict']} ({receipt['reason']})")
    check_selector(root, runner)
    print(json.dumps({"source": "asottile/tokenize-rt", "fix": FORMAT_FIX_COMMIT, "image": PYTHON_IMAGE,
                      **counts, "base_grade": "unresolved", "fixed_grade": "resolved",
                      "diagnostic": diagnostics.qualification(result),
                      "grade_repetitions": 2, "handoff_eligible": result["probe_suite"]["eligible"]}))


def check_selector(root, runner):
    repo = root / "controlled-selector"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "sum.py").write_text("def add(a, b): return a - b\n")
    (repo / "label.py").write_text("def label(): return 'ok'\n")
    (repo / "tests").mkdir()
    (repo / "tests/test_label.py").write_text("from label import label\ndef test_label(): assert label() == 'ok'\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "controlled base")
    base = git(repo, "rev-parse", "HEAD").decode().strip()
    (repo / "sum.py").write_text("def add(a, b): return a + b\n")
    (repo / "label.py").write_text("def label(): return 'changed'\n")
    patch = git(repo, "diff", base).decode()
    raw = {"probes": [{"id": "add", "kind": "reproduction", "source": "controlled",
                       "node_id": "probes.test_sum::test_add"},
                      {"id": "label", "kind": "preservation", "source": "preexisting_test",
                       "node_id": "tests.test_label::test_label"}],
           "files": {"probes/test_sum.py": "from sum import add\ndef test_add(): assert add(1, 2) == 3\n"}}
    suite = {**raw, "eligible": True, "suite_digest": digest(raw)}
    checkpoint = {"checkpoint_id": "controlled-arithmetic", "draft_digest": content_digest(patch.encode()),
                  "base_digest": content_digest(git(repo, "rev-parse", f"{base}^{{tree}}").strip()),
                  "probe_suite_digest": "sha256:" + suite["suite_digest"], "image_digest": runner.image.split("@")[-1],
                  "grouping_version": "whole-files-v1", "bounds_version": "groups3-repeats2-v1"}
    report = explore(repo, base, patch, suite, runner, checkpoint=checkpoint)
    selection = report["selection"]
    if (selection["result"]["status"] != "selected" or selection["tested_variants"] != 4
            or "sum.py" not in report["selected_patch"] or "label.py" in report["selected_patch"]):
        raise RuntimeError(f"Unexpected controlled selection: {selection}, {report['limitations']}")
    print(json.dumps({"origin": "controlled", "selection": selection, "variants": report["variants"]}))


def check_node(root):
    semver = revisions(root, "npm/node-semver", SEMVER_BASE, SEMVER_FIX)
    expected = ["no_tests_directory", "unlocked_dependencies", "unsupported_test_runner"]

    def never_run(*args):
        raise RuntimeError("Unsupported layout dispatched")

    for _ in range(2):
        result = qualify(semver, SEMVER_BASE, SEMVER_FIX, never_run, runs=2, layout=NODE)
        disposition = diagnostics.qualification(result)
        if result != {"qualified": False, "reasons": expected} or disposition["state"] != "unsupported":
            raise RuntimeError("Unexpected node-semver disposition")
    print(json.dumps({"source": "npm/node-semver", "fix": SEMVER_FIX, "layout_repetitions": 2,
                      "qualified": False, "reasons": expected, "diagnostic": disposition}))
    # Test an independently authored, supported Node suite. This correctness control is separate
    # from the genuine node-semver task above and is excluded from the model evaluation cohort.
    repo = revisions(root, "petergyang/space-shooter-game", NODE_CONTROL)
    if node_layout_reasons(repo, NODE_CONTROL):
        raise RuntimeError("Node control layout changed")
    runner = DockerRunner(NODE_IMAGE, NODE, timeout=60)
    counts = {}
    for altered in (False, True):
        vectors = []
        for _ in range(2):
            with tempfile.TemporaryDirectory(dir=root) as tree:
                checkout(repo, NODE_CONTROL, tree)
                if altered:
                    module = Path(tree) / "src/gameLogic.js"
                    original = module.read_text()
                    before = "return 3 + level;"
                    if original.count(before) != 1:
                        raise RuntimeError("Node arithmetic control drift")
                    module.write_text(original.replace(before, "return 4 + level;"))
                result = runner(tree)
            if result.status != "ok" or not result.results:
                raise RuntimeError(f"Node execution: {result.status}")
            vectors.append(result.results)
        if vectors[0] != vectors[1]:
            raise RuntimeError("Unstable Node control")
        failed = sum(status == "failed" for status in vectors[0].values())
        passed = sum(status == "passed" for status in vectors[0].values())
        if bool(failed) != altered or not passed or passed + failed != len(vectors[0]):
            raise RuntimeError("Unexpected Node control verdict")
        counts["altered" if altered else "original"] = {"passed": passed, "failed": failed}
    print(json.dumps({"source": "petergyang/space-shooter-game", "revision": NODE_CONTROL,
                      "image": NODE_IMAGE, "repetitions_per_control": 2, **counts}))


def main():
    for image in (PYTHON_IMAGE, NODE_IMAGE):
        subprocess.run(["docker", "pull", "--platform", "linux/amd64", image], check=True)
    with tempfile.TemporaryDirectory() as directory:
        check_python(Path(directory))
        check_node(Path(directory))


if __name__ == "__main__":
    main()
