"""A stub shell script stands in for the agents: no model, no container, no network."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from services.testing import make_repo
from services.worker.layouts import NODE
from services.worker.agents import RUNNERS, compare, docker_command, run_agent, script
from services.worker.test_grading import patch_from
from services.worker.workspace import InvalidPatch, checkout

IMAGE = "img@sha256:" + "0" * 64


class ScriptTest(unittest.TestCase):
    """Runs the real container script on the host with stub `aider`/`opencode` on PATH."""

    def execute(self, runner, initial):
        repo, (base,) = make_repo(self, {"a.txt": "one\n", "b.txt": "one\n"})
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        tree, io, stub = root / "tree", root / "io", root / "bin"
        for path in (tree, io / "in", io / "out", stub):
            path.mkdir(parents=True)
        checkout(repo, base, tree)
        (stub / runner).write_text("#!/bin/sh\n[ \"$1\" = --version ] && echo stub 1.0 && exit 0\n"
                                   "echo two > b.txt\n")
        (stub / "timeout").write_text("#!/bin/sh\nshift 2\nexec \"$@\"\n")
        for file in stub.iterdir():
            file.chmod(0o755)
        (io / "in/prompt.md").write_text("p")
        (io / "in/initial.patch").write_text(initial and patch_from(repo, base, {"a.txt": "inherited\n"}))
        if initial == "broken":
            (io / "in/initial.patch").write_text("garbage\n")
        done = subprocess.run(
            ["bash", "-c", script(runner, 30, str(tree), str(io))], capture_output=True,
            env={"PATH": f"{stub}:{os.environ['PATH']}", "ROUTER_URL": "x", "ROUTER_TOKEN": "t",
                 "GIT_CONFIG_GLOBAL": os.devnull})
        patch = io / "out/raw.patch"
        return done.returncode, patch.read_text() if patch.exists() else None

    def test_net_patch_includes_inherited_work_for_both_runners(self):
        for runner in RUNNERS:
            code, patch = self.execute(runner, "yes")
            self.assertEqual(code, 0, runner)
            self.assertIn("+inherited", patch)
            self.assertIn("+two", patch)

    def test_failed_initial_patch_stops_the_attempt(self):
        code, patch = self.execute("aider", "broken")
        self.assertEqual((code, patch), (90, None))


class EnvelopeTest(unittest.TestCase):
    def test_sandbox_arguments(self):
        command = " ".join(docker_command(IMAGE, "router-only", "/t", "/io", "n"))
        self.assertIn("--network router-only", command)
        self.assertNotIn("ROUTER_TOKEN=", command)
        for image, network in (("img:latest", "router-only"), (IMAGE, "host"), (IMAGE, "bridge")):
            with self.assertRaises(ValueError):
                docker_command(image, network, "/t", "/io", "n")

    def test_unsafe_inherited_patch_never_reaches_an_agent(self):
        repo, (base,) = make_repo(self, {"a.txt": "one\n"})
        envelope = {"base": base, "prompt": "p", "image": IMAGE, "model_config": "m",
                    "wall_seconds": 5, "max_steps": 3}

        def launch(*args, **kwargs):
            raise AssertionError("must not run")

        for files in ({"conftest.py": "x\n"}, {"tests/t.py": "x\n"}):
            with self.assertRaises(InvalidPatch):
                run_agent("aider", repo, envelope, "router-only",
                          patch_from(repo, base, files), launch)
        with self.assertRaises(InvalidPatch):
            run_agent("opencode", repo, envelope, "router-only",
                      patch_from(repo, base, {"package.json": "{}\n"}), launch, layout=NODE)

    def test_no_claim_without_observed_model_and_price(self):
        repo, (base,) = make_repo(self, {"a.txt": "one\n"})
        envelope = {"base": base, "prompt": "p", "image": IMAGE, "model_config": "m",
                    "wall_seconds": 5, "max_steps": 3}
        attempts = [run_agent(r, repo, envelope, "router-only", launch=lambda *a, **k: None)
                    for r in RUNNERS]
        result = compare(attempts, {})
        self.assertFalse(result["comparable"])
        self.assertEqual(result["problems"],
                         ["patch_not_captured", "model_unobserved", "missing_price"])
        for attempt in attempts:
            attempt.update(state="captured", observed_model="m",
                           ledger=[{"id": attempt["runner"], "usd": "0.1", "status": "settled"}])
        self.assertFalse(compare(attempts, {})["comparable"])
        from services.common import digest
        for attempt in attempts:
            attempt["patch"] = ""
        receipts = {a["runner"]: {"verdict": "resolved", "patch_digest": digest("")} for a in attempts}
        self.assertTrue(compare(attempts, receipts)["comparable"])


if __name__ == "__main__":
    unittest.main()
