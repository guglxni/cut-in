"""Reconstruct fresh checkouts from the canonical base and validate untrusted patches."""

import shutil
import tempfile
from pathlib import Path

from services.common import git

MAX_PATCH_BYTES = 200_000


class InvalidPatch(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def checkout(repo, revision, tree):
    """Every tracked file of `revision`. Unlike `git archive`, ignores export-ignore/-subst."""
    with tempfile.TemporaryDirectory() as scratch:
        index = Path(scratch) / "index"
        git(repo, "read-tree", revision, index=index)
        git(repo, "--work-tree", str(tree), "checkout-index", "-a", "-f", f"--prefix={tree}/",
            index=index)


def _stage(tree):
    git(tree, "init", "-q")
    git(tree, "add", "-A", "-f")
    git(tree, "commit", "-qm", "base", "--allow-empty")


def _apply(tree, patch):
    if len(patch.encode()) > MAX_PATCH_BYTES:
        raise InvalidPatch("patch_too_large")
    if not patch.strip():
        return
    try:
        git(tree, "apply", "--index", "--whitespace=nowarn", "-", stdin=patch.encode())
    except Exception:
        raise InvalidPatch("patch_does_not_apply") from None


def _changes(tree):
    """[(path, new mode)] staged relative to the base."""
    fields = git(tree, "diff", "--cached", "--raw", "--no-renames", "-z", "HEAD").decode().split("\0")
    return [(path, meta.split()[1]) for meta, path in zip(fields[::2], fields[1::2])]


def stage_candidate(tree, patch, layout):
    """Validate and stage the candidate against a fresh checkout for grading or grouping."""
    _stage(tree)
    _apply(tree, patch)
    changes = _changes(tree)
    if any(line.startswith("-\t-\t") for line in
           git(tree, "diff", "--cached", "--numstat", "HEAD").decode().splitlines()):
        raise InvalidPatch("binary_change")
    stripped = []
    for path, mode in changes:
        if mode in ("120000", "160000"):
            raise InvalidPatch("unsupported_file_mode")
        if layout.protected.search(path):
            raise InvalidPatch("prohibited_harness_edit")
        if layout.is_test(path):
            stripped.append(path)
    return [path for path, _ in changes], stripped


def apply_candidate(tree, patch, layout):
    """Strip candidate test edits and remove Git metadata before execution."""
    _, stripped = stage_candidate(tree, patch, layout)
    for path in stripped:
        if git(tree, "ls-tree", "--name-only", "HEAD", "--", path):
            git(tree, "checkout", "-q", "HEAD", "--", path)
        else:
            (Path(tree) / path).unlink(missing_ok=True)
    shutil.rmtree(Path(tree) / ".git")
    return stripped


def net_patch(repo, base, patches):
    """The single diff from the untouched base after applying `patches` in order."""
    with tempfile.TemporaryDirectory() as tree:
        checkout(repo, base, tree)
        _stage(tree)
        for patch in patches:
            _apply(tree, patch)
        git(tree, "add", "-A", "-f")
        return git(tree, "diff", "--cached", "--no-renames", "HEAD").decode()


def overlay_between(repo, base, fix, layout):
    """The private overlay: {test path: new text, or None if the fix deletes it}."""
    changed = git(repo, "diff", "--name-only", "--no-renames", "-z", base, fix).decode().split("\0")
    overlay = {}
    for path in filter(lambda p: p and layout.is_test(p), changed):
        if git(repo, "ls-tree", "--name-only", fix, "--", path):
            try:
                overlay[path] = git(repo, "show", f"{fix}:{path}").decode()
            except UnicodeDecodeError:
                raise InvalidPatch("binary_overlay") from None
        else:
            overlay[path] = None
    return overlay


def write_files(tree, files):
    root = Path(tree).resolve()
    for name, content in files.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            raise InvalidPatch("path_escape")
        if content is None:
            path.unlink(missing_ok=True)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
