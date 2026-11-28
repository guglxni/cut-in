"""Reproduce the Rich segment repair with Python 3.12 and its locked pytest dependencies."""

import argparse
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from importlib.metadata import version
from pathlib import Path

BASE = "4101991898ee7a09fe1706daca24af5e1e054862"
FIX = "d5dcc74d0255d3dbcbb9f0bba208bdde2e40ec54"
MODULE = "tests/test_segment.py"
PACKAGES = {"pytest", "iniconfig", "packaging", "pluggy", "pygments", "markdown-it-py", "mdurl"}
STATUSES = ("PASSED ", "FAILED ", "SKIPPED ", "ERROR ", "XFAIL ", "XPASS ")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def observe(repo, output, name):
    commit = FIX if name.startswith("after") else BASE
    with tempfile.TemporaryDirectory() as temp:
        tree = Path(temp)
        with tarfile.open(fileobj=io.BytesIO(git(repo, "archive", commit))) as archive:
            archive.extractall(tree, filter="data")
        if name.startswith("before"):
            (tree / MODULE).write_bytes(git(repo, "show", f"{FIX}:{MODULE}"))
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
               "COLUMNS": "80", "PY_COLORS": "0"}
        for key in ("PYTHONPATH", "PYTEST_ADDOPTS"):
            env.pop(key, None)

        def pytest(*args):
            return subprocess.run([sys.executable, "-m", "pytest", *args, MODULE],
                                  cwd=tree, env=env, capture_output=True, text=True)

        collect = pytest("--collect-only", "-q", "-p", "no:cacheprovider")
        run = pytest("-rA", "--tb=no", "-p", "no:cacheprovider", "--continue-on-collection-errors")
        if collect.returncode or run.returncode not in (0, 1):
            raise RuntimeError(f"{name} could not run the suite: collection {collect.returncode}, test {run.returncode}")
        rows = [row for row in run.stdout.splitlines() if row.startswith(STATUSES)]
        if not rows or any(f" {MODULE}::" not in row for row in rows):
            raise RuntimeError(f"{name} has unexpected summary rows")
        header = f"# collection_exit={collect.returncode} pytest_exit={run.returncode}"
        (output / f"{name}.txt").write_text("\n".join([header, *rows]) + "\n")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repo", type=Path, help="public Rich Git checkout containing the two commits")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("wheels", help="print the hash-locked pip requirements")
    commands.add_parser("capture").add_argument("output", type=Path)
    args = cli.parse_args()
    repo = args.repo.resolve()
    parent = git(repo, "rev-parse", FIX + "^1").decode().strip()
    if parent != BASE:
        raise RuntimeError("different first-parent history")
    lock = tomllib.loads(git(repo, "show", f"{BASE}:poetry.lock").decode())
    packages = [p for p in lock["package"] if p["name"] in PACKAGES]
    if {p["name"] for p in packages} != PACKAGES:
        raise RuntimeError("incomplete lock")
    for p in packages:
        if args.command == "wheels":
            hashes = [f"--hash={f['hash']}" for f in p["files"] if f["file"].endswith(".whl")]
            if not hashes:
                raise RuntimeError(f"missing wheel in lock: {p['name']}")
            print(f"{p['name']}=={p['version']}", *hashes)
        elif version(p["name"]) != p["version"]:
            raise RuntimeError(f"install {p['name']}=={p['version']} from the lock")
    if args.command == "capture":
        if sys.version_info[:2] != (3, 12):
            raise RuntimeError("use Python 3.12")
        args.output.mkdir(parents=True, exist_ok=True)
        for name in ("pristine", "before-1", "before-2", "after-1", "after-2"):
            observe(repo, args.output, name)


if __name__ == "__main__":
    main()
