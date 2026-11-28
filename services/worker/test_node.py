"""Synthetic npm repositories. Real `node --test` runs only code these tests write."""

import shutil
import unittest

from services.testing import make_repo
from services.worker.grading import grade
from services.worker.layouts import NODE
from services.worker.qualify import node_layout_reasons, qualify
from services.worker.runners import LocalRunner
from services.worker.test_grading import patch_from

PROJECT = {
    "package.json": '{"type":"module","scripts":{"test":"node --test"}}\n',
    "package-lock.json": "{}\n",
    "src/m.js": "export const add = (a, b) => a - b;\n",
    "tests/old.test.js": "import test, {describe} from 'node:test';\n"
                         "describe('g', () => { test('same name', () => {}); });\n"
                         "test('same name', () => {});\n",
}
FIX = {
    "src/m.js": "export const add = (a, b) => a + b;\n",
    "tests/add.test.ts": "import test from 'node:test';\nimport assert from 'node:assert';\n"
                         "import {add} from '../src/m.js';\n"
                         "test('adds', () => { const n: number = add(2, 3); assert.equal(n, 5); });\n",
}


@unittest.skipUnless(shutil.which("node"), "node not installed")
class NodeTest(unittest.TestCase):
    def setUp(self):
        self.repo, (self.base, self.fix) = make_repo(self, PROJECT, FIX)
        self.runner = LocalRunner(shutil.which("node"), NODE, trusted_fixture=True)

    def test_real_qualify_grade_and_probe(self):
        probe = {"id": "p1", "kind": "reproduction", "source": "issue",
                 "node_id": "probes/issue.test.js::issue",
                 "files": {"probes/issue.test.js": "import test from 'node:test';\n"
                           "import assert from 'node:assert';\nimport {add} from '../src/m.js';\n"
                           "test('issue', () => assert.equal(add(4, 4), 8));\n"}}
        keep = {"id": "p2", "kind": "preservation", "source": "preexisting_test",
                "node_id": "tests/old.test.js::g::same name"}
        result = qualify(self.repo, self.base, self.fix, self.runner, [probe, keep], 2, NODE)
        self.assertTrue(result["qualified"], result["reasons"])
        self.assertEqual(result["private"]["FAIL_TO_PASS"], ["tests/add.test.ts::adds"])
        self.assertEqual(result["private"]["PASS_TO_PASS"],
                         ["tests/old.test.js::g::same name", "tests/old.test.js::same name"])
        self.assertTrue(result["probe_suite"]["eligible"], result["probe_suite"]["reasons"])
        manifest = result["private"]["manifest"]
        good = patch_from(self.repo, self.base, {"src/m.js": FIX["src/m.js"]})
        self.assertEqual(grade(self.repo, manifest, good, self.runner)["verdict"], "resolved")
        self.assertEqual(grade(self.repo, manifest, "", self.runner)["verdict"], "unresolved")
        broken = patch_from(self.repo, self.base, {"src/m.js": "export const = ;\n"})
        self.assertEqual(grade(self.repo, manifest, broken, self.runner)["reason"], "collection_error")
        edits = patch_from(self.repo, self.base, {"package.json": "{}\n"})
        self.assertEqual(grade(self.repo, manifest, edits, self.runner)["reason"],
                         "prohibited_harness_edit")


class NodeLayoutTest(unittest.TestCase):
    def test_unsupported_shapes_are_typed(self):
        repo, (sha,) = make_repo(self, {"package.json": '{"scripts":{"test":"jest"},"workspaces":[]}\n',
                                        "tests/a.test.js": "\n"})
        self.assertEqual(node_layout_reasons(repo, sha),
                         ["unlocked_dependencies", "unsupported_test_runner"])


if __name__ == "__main__":
    unittest.main()
