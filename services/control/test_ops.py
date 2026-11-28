"""Local files and synthetic policies. No Azure call is made."""

import os
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

from services.control.gate import Refused, Staging
from services.control.ops import backup, file_digest, restore, smoke, unreachable
from services.control.test_gate import POLICY, report

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/rollback_image.sh"
DIGEST = "reg.azurecr.io/cut-in@sha256:" + "a" * 64


class OpsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def store(self, name="s.db"):
        store = Staging(self.dir / name, ["maintainer"])
        self.addCleanup(store.close)
        return store

    def promote(self, store, selector, revision):
        policy = {**POLICY, "selector": selector}
        digest = store.freeze(policy)
        result = store.evaluate(digest, report(policy))
        store.promote(result["evaluation_id"], "maintainer", revision)
        return digest

    def test_policy_rollback_appends_and_keeps_lineage(self):
        store = self.store()
        first, second = self.promote(store, "v1", 0), self.promote(store, "v2", 1)
        for actor, revision, expected, reason in (("stranger", 1, 2, "unauthorized"),
                                                  ("maintainer", 1, 1, "unknown_revision"),
                                                  ("maintainer", 9, 2, "unknown_revision"),
                                                  ("maintainer", 1, 3, "revision_conflict")):
            with self.assertRaises(Refused) as caught:
                store.rollback("staging", revision, actor, expected)
            self.assertEqual(caught.exception.reason, reason)
        self.assertEqual(store.active("staging")["policy_digest"], second)
        store.rollback("staging", 1, "maintainer", 2)
        history = store.history("staging")
        self.assertEqual([h["policy_digest"] for h in history], [first, second, first])
        self.assertEqual(history[-1]["kind"], "rollback")
        store.rollback("staging", 0, "maintainer", 3)
        self.assertEqual(store.active("staging")["policy_digest"], "reference")

    def test_backup_restore_and_tamper_detection(self):
        store = self.store()
        self.promote(store, "v1", 0)
        snapshot = backup(self.dir / "s.db", self.dir / "snap.db")
        self.promote(store, "v2", 1)
        restore(snapshot["path"], self.dir / "restored.db", snapshot["sha256"])
        self.assertEqual(self.store("restored.db").active("staging")["revision"], 1)
        with self.assertRaises(FileExistsError):
            restore(snapshot["path"], self.dir / "s.db", snapshot["sha256"])
        with self.assertRaises(ValueError):
            restore(snapshot["path"], self.dir / "other.db", "0" * 64)
        manifest = {"snap.db": file_digest(snapshot["path"]), "gone.json": "0" * 64}
        self.assertEqual(unreachable(manifest, self.dir), ["gone.json"])

    def test_invalid_backup_and_restore_leave_destination_available_for_retry(self):
        invalid = self.dir / "invalid"
        invalid.write_bytes(b"not a sqlite database")
        target = self.dir / "destination"
        with self.assertRaises(sqlite3.DatabaseError):
            backup(invalid, target)
        with self.assertRaises(sqlite3.DatabaseError):
            restore(invalid, target, file_digest(invalid))
        self.assertFalse(target.exists())
        store = self.store()
        self.promote(store, "v1", 0)
        backup(self.dir / "s.db", target)
        self.assertTrue(target.is_file())

    def test_smoke_names_failures(self):
        pages = {"/healthz": '{"status": "ok"}', "/readyz": '{"status":"starting"}'}
        self.assertEqual(smoke("http://x", pages.__getitem__), ["readiness", "web"])

    def test_image_rollback_is_a_dry_run_by_default(self):
        env = {"PATH": os.environ["PATH"], "AZURE_SUBSCRIPTION": "s", "AZURE_RESOURCE_GROUP": "g",
               "AZURE_CONTAINER_APP_NAME": "a"}

        def run(*args, env=env):
            return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=env)

        done = run(DIGEST)
        self.assertEqual(done.returncode, 0)
        self.assertIn("dry run", done.stdout)
        self.assertEqual(run("reg.azurecr.io/cut-in:latest").returncode, 2)
        self.assertEqual(run(DIGEST, "--yes").returncode, 2)
        self.assertNotEqual(run(DIGEST, env={"PATH": env["PATH"]}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
