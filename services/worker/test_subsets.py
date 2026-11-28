"""Bounded visible matrices on locally authored fixtures; the production CLI uses DockerRunner."""

import unittest
from pathlib import Path

from services.common import digest, git
from services.testing import make_repo
from services.worker.runners import Run
from services.worker.subsets import content_digest, explore
from services.worker.test_grading import patch_from


class SubsetTest(unittest.TestCase):
    def setUp(self):
        self.repo, (self.base,) = make_repo(self, {name + ".py": "v = 0\n" for name in "abc"})
        self.probes = [{"id": key, "node_id": key, "kind": kind, "source": "controlled"}
                       for key, kind in (("repro", "reproduction"), ("keep", "preservation"))]
        raw = {"probes": self.probes, "files": {}}
        self.suite = {**raw, "eligible": True, "suite_digest": digest(raw)}
        self.image = "sha256:" + "1" * 64

    def matrix(self, observe, keys="abc", bound=8, extra=None, patch=None, suite=None):
        if patch is None:
            patch = patch_from(self.repo, self.base, {k + ".py": "v = 1\n" for k in keys})
        calls = []
        def runner(tree, paths):
            self.assertFalse((Path(tree) / ".git").exists())
            changed = "".join(k for k in "abc" if (Path(tree) / (k + ".py")).read_text() == "v = 1\n")
            calls.append(changed)
            return observe(changed, len(calls))
        runner.image = self.image
        checkpoint = {"checkpoint_id": "controlled", "base_digest": content_digest(
            git(self.repo, "rev-parse", self.base + "^{tree}").strip()), "image_digest": self.image,
            "draft_digest": content_digest(patch.encode()), "grouping_version": "whole-files-v1",
            "bounds_version": "groups3-repeats2-v1", "probe_suite_digest": "sha256:" + self.suite["suite_digest"]}
        return explore(self.repo, self.base, patch, suite or self.suite, runner,
                       checkpoint={**checkpoint, **(extra or {})}, max_variants=bound), calls

    @staticmethod
    def vector(repro, keep=True):
        return Run("ok", {"repro": "passed" if repro else "failed", "keep": "passed" if keep else "failed"})

    def test_interacting_groups_and_regression_flip_are_reproducible(self):
        observe = lambda changed, _: self.vector("a" in changed and "b" in changed, "c" not in changed)
        result, calls = self.matrix(observe)
        self.assertEqual(result, self.matrix(observe)[0])
        self.assertEqual((len(calls), len(result["variants"])), (16, 8))
        selected = result["selection"]["result"]
        row = next(v for v in result["variants"] if v["variant_digest"] == selected["variant_digest"])
        self.assertEqual(row["identity"]["group_ids"], ["g1", "g2"])
        self.assertEqual(selected["changed_lines"], 4)
        self.assertEqual(content_digest(result["selected_patch"].encode()), row["identity"]["patch_digest"])
        self.assertEqual(selected["restored_probes"], 1)
        from services.control.cut_in_control.replay_contracts import PatchVariant, Selection
        for variant in result["variants"]:
            PatchVariant.model_validate(variant)
        Selection.model_validate(result["selection"])

    def test_stable_tie_and_explicit_abstentions(self):
        result, _ = self.matrix(lambda s, _: self.vector("a" in s or "b" in s))
        self.assertIn("a.py", result["selected_patch"])
        self.assertNotIn("b.py", result["selected_patch"])
        for keys, observation, limit, reason in (
            ("a", lambda s, _: self.vector(bool(s)), 8, "full_only"),
            ("", lambda s, _: self.vector(False), 8, "no_improvement"),
            ("abc", lambda s, _: self.vector("a" in s), 3, "incomplete"),
            ("a", lambda s, n: self.vector(bool(s) and n % 2), 8, "incomplete"),
            ("a", lambda s, _: Run("ok", {}), 8, "incomplete"),
            ("a", lambda s, _: Run("collection_error"), 8, "incomplete"),
        ):
            with self.subTest(keys=keys, reason=reason):
                result, _ = self.matrix(observation, keys, limit)
                self.assertEqual(result["selection"]["result"]["reason"], reason)
                self.assertIsNone(result["selected_patch"])

    def test_conflicts_and_tampering_never_run(self):
        four = patch_from(self.repo, self.base, {k + ".py": "v = 1\n" for k in "abcd"})
        tests = patch_from(self.repo, self.base, {"tests/test_a.py": "def test_a(): pass\n"})
        for kwargs, reason in (({"patch": four}, "group_limit"), ({"patch": tests}, "test_edit"),
                               ({"patch": "invalid\n"}, "patch_does_not_apply"),
                               ({"extra": {"image_digest": "wrong"}}, "checkpoint_mismatch"),
                               ({"suite": {**self.suite, "files": {"probes/new.py": ""}}}, "unverified_suite")):
            result, calls = self.matrix(lambda *_: self.fail("must not execute"), **kwargs)
            self.assertEqual((result["detail"], calls), (reason, []))
