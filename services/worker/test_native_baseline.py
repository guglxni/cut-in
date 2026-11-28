"""The CLI is faked: this covers evidence capture, not a Nasiko run."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from services.worker.native_baseline import capture, parse_args, steps


class NativeBaselineTest(unittest.TestCase):
    def out(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name) / "o"

    def test_replay_needs_two_distinct_models(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parse_args(["--out", "o", "--dataset", "d", "--reference", "a", "--candidate", "a"])
        args = parse_args(["--out", "o", "--dataset", "d", "--reference", "a", "--candidate", "b"])
        self.assertEqual(steps(args)[-1][1].count("--model"), 2)

    def test_stops_at_failure_and_records_missing_cli(self):
        seen = []

        def failing(command, **kwargs):
            seen.append(command)
            return SimpleNamespace(returncode=int(len(seen) > 1), stdout="x", stderr="")

        manifest = capture([("a", ["a"]), ("b", ["b"])], self.out(), failing)
        self.assertEqual((manifest["complete"], len(seen)), (False, 2))

        def missing(command, **kwargs):
            raise FileNotFoundError

        out = self.out()
        self.assertIsNone(capture([], out, missing)["steps"][0]["exit_code"])
        with self.assertRaises(FileExistsError):
            capture([], out, missing)


if __name__ == "__main__":
    unittest.main()
