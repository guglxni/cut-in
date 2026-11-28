"""Evidence backup, restore checks and report-host smoke checks (CI-27)."""

import hashlib
import os
import shutil
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from urllib.request import urlopen


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def backup(source, destination):
    """Consistent copy of a live SQLite store. Never overwrites."""
    destination = Path(destination)
    with tempfile.TemporaryDirectory(dir=destination.parent) as scratch:
        snapshot = Path(scratch).resolve() / "snapshot.db"
        source_uri = Path(source).resolve().as_uri() + "?mode=ro"
        if not Path(source).is_file():
            raise FileNotFoundError(source)
        snapshot.touch(mode=0o600)
        with closing(sqlite3.connect(source_uri, uri=True)) as live, closing(sqlite3.connect(snapshot)) as copy:
            live.backup(copy)
        return publish(snapshot, destination)


def publish(snapshot, destination):
    uri = snapshot.as_uri() + "?immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("integrity_check_failed")
    checksum = file_digest(snapshot)
    os.link(snapshot, destination)
    return {"path": str(destination), "sha256": checksum}


def restore(snapshot, destination, expected_sha256):
    """Check and publish the same private snapshot. Existing destinations are exclusive."""
    destination = Path(destination)
    with tempfile.TemporaryDirectory(dir=destination.parent) as scratch:
        staged = Path(scratch).resolve() / "restore.db"
        staged.touch(mode=0o600)
        shutil.copyfile(snapshot, staged)
        if file_digest(staged) != expected_sha256:
            raise ValueError("snapshot_digest_mismatch")
        return publish(staged, destination)


def unreachable(manifest, root):
    """{relative path: sha256} entries that are missing or changed under `root`."""
    root = Path(root)
    return sorted(name for name, expected in manifest.items()
                  if not (root / name).is_file() or file_digest(root / name) != expected)


def smoke(base_url, fetch=None):
    """The three checks in docs/AZURE_DEPLOYMENT.md. Returns failed check names."""
    def get(path):
        with urlopen(base_url.rstrip("/") + path, timeout=10) as response:
            return response.read().decode()

    fetch = fetch or get
    failed = []
    for name, path, wanted in (("liveness", "/healthz", '"status":"ok"'),
                               ("readiness", "/readyz", '"status":"ready"'),
                               ("web", "/", "<title>Cut In</title>")):
        try:
            body = fetch(path)
        except Exception:
            failed.append(name)
            continue
        if wanted not in body.replace(": ", ":"):
            failed.append(name)
    return failed
