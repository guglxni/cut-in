"""Evidence backup, restore checks and report-host smoke checks (CI-27)."""

import hashlib
import sqlite3
from pathlib import Path
from urllib.request import urlopen


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def backup(source, destination):
    """Consistent copy of a live SQLite store. Never overwrites."""
    if not Path(source).is_file():
        raise FileNotFoundError(source)
    destination = Path(destination)
    destination.touch(mode=0o600, exist_ok=False)
    with sqlite3.connect(source) as live, sqlite3.connect(destination) as copy:
        live.backup(copy)
    copy.close()
    live.close()
    return {"path": str(destination), "sha256": file_digest(destination)}


def restore(snapshot, destination, expected_sha256):
    """Restore into a new path after checking the digest and the database itself."""
    if file_digest(snapshot) != expected_sha256:
        raise ValueError("snapshot_digest_mismatch")
    result = backup(snapshot, destination)
    connection = sqlite3.connect(destination)
    try:
        if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("integrity_check_failed")
    finally:
        connection.close()
    return result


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
