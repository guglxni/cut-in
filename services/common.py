"""Helpers shared by the control and worker sides.

Record shapes here are provisional until CI-02 publishes the shared contracts.
"""

import hashlib
import json
import os
import subprocess


def digest(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def git(repo, *args, stdin=None, check=True, index=None):
    """Run git on possibly untrusted content: no user or system config, so no filters or hooks."""
    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.devnull, "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
           "GIT_AUTHOR_NAME": "cut-in", "GIT_AUTHOR_EMAIL": "cut-in@invalid",
           "GIT_COMMITTER_NAME": "cut-in", "GIT_COMMITTER_EMAIL": "cut-in@invalid"}
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    done = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-C", str(repo), *args],
                          input=stdin, capture_output=True, env=env, check=check)
    return done.stdout
