"""Throwaway repositories for tests. Everything built here is synthetic."""

import tempfile
from pathlib import Path

from services.common import git


def make_repo(case, *commits):
    """Each commit is {path: text}; None deletes. Returns (path, [sha, ...])."""
    directory = tempfile.TemporaryDirectory()
    case.addCleanup(directory.cleanup)
    repo = Path(directory.name)
    git(repo, "init", "-q")
    shas = []
    for files in commits:
        write(repo, files)
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "c", "--allow-empty")
        shas.append(git(repo, "rev-parse", "HEAD").decode().strip())
    return repo, shas


def write(root, files):
    for name, content in files.items():
        path = Path(root) / name
        if content is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
