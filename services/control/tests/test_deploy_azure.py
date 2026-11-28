"""Exercise the Azure CLI command contract without provisioning cloud resources."""

import json
import os
from pathlib import Path
import subprocess

import pytest


REPO = Path(__file__).resolve().parents[3]
DIGEST = "sha256:" + "a" * 64
IMAGE = "cutintest.azurecr.io/cut-in@" + DIGEST

FAKE_AZURE_CLI = """#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys

args = sys.argv[1:]
command = tuple(args[:2])
assert args[args.index("--subscription") + 1] == os.environ["AZURE_SUBSCRIPTION"]
with open(os.environ["AZURE_TEST_LOG"], "a") as log:
    log.write(json.dumps(args) + "\\n")

digest = "sha256:" + "a" * 64
if command == ("acr", "show"):
    print("cutintest.azurecr.io")
elif command == ("containerapp", "env"):
    print("/test/environment")
elif command == ("identity", "show"):
    print("/test/identity")
elif command == ("containerapp", "list"):
    print(os.environ["AZURE_CONTAINER_APP_NAME"] if os.environ["EXISTING_APP"] == "1" else "")
elif command == ("acr", "build"):
    context = Path(args[args.index("--file") + 2])
    assert (context / "Dockerfile").is_file()
    assert not (context / ".git").exists()
    assert not (context / ".env").exists()
    assert not (context / "services/control/tests").exists()
    assert (context / "apps/web/src/main.tsx").read_text() == "committed"
elif command == ("acr", "manifest"):
    print("unusable" if os.environ["BAD_DIGEST"] == "1" else digest)
elif command in {("containerapp", "create"), ("containerapp", "update")}:
    print("cut-in-test--0000001")
elif command == ("containerapp", "show"):
    query = args[args.index("--query") + 1]
    if query.startswith("properties.configuration.registries"):
        print("/test/identity")
    else:
        print({
            "properties.environmentId || properties.managedEnvironmentId": "/test/environment",
            "properties.configuration.activeRevisionsMode": "Single",
            "properties.configuration.ingress.targetPort": "8080",
            "properties.template.containers[0].image": (
                "cutintest.azurecr.io/other:previous" if os.environ["BAD_TARGET"] == "1"
                else "cutintest.azurecr.io/cut-in:previous"
            ),
            "properties.latestReadyRevisionName": "cut-in-test--0000001",
        }[query])
elif command == ("containerapp", "revision"):
    print("cutintest.azurecr.io/cut-in@" + digest)
else:
    raise AssertionError(args)
"""


@pytest.mark.parametrize(
    ("existing_app", "bad_digest", "bad_target", "operation"),
    [
        (False, False, False, "create"),
        (True, False, False, "update"),
        (False, True, False, None),
        (True, False, True, None),
    ],
)
def test_cloud_build_deploys_committed_context_by_digest(
    tmp_path: Path, existing_app: bool, bad_digest: bool, bad_target: bool, operation: str | None
) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    for name in (
        ".dockerignore",
        "Dockerfile",
        "package.json",
        "package-lock.json",
        "apps/web/package.json",
        "apps/web/tsconfig.json",
        "apps/web/index.html",
        "apps/web/src/main.tsx",
        "services/control/pyproject.toml",
        "services/control/uv.lock",
        "services/control/cut_in_control/main.py",
        "services/control/tests/sentinel.py",
    ):
        path = checkout / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=checkout, check=True)
    subprocess.run(["git", "add", "."], cwd=checkout, check=True)
    subprocess.run(
        ["git", "-c", "user.name=CI", "-c", "user.email=ci@example.test",
         "-c", "core.hooksPath=/dev/null", "commit", "--no-gpg-sign", "-qm", "test context"],
        cwd=checkout,
        check=True,
    )
    (checkout / ".env").write_text("local", encoding="utf-8")
    (checkout / "apps/web/src/main.tsx").write_text("uncommitted", encoding="utf-8")

    fake_az = tmp_path / "az"
    fake_az.write_text(FAKE_AZURE_CLI, encoding="utf-8")
    fake_az.chmod(0o755)
    log = tmp_path / "commands.jsonl"
    env = os.environ | {
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "AZURE_SUBSCRIPTION": "00000000-0000-0000-0000-000000000000",
        "AZURE_RESOURCE_GROUP": "cut-in-test",
        "AZURE_ACR_NAME": "cutintest",
        "AZURE_CONTAINER_APPS_ENV": "cut-in-test",
        "AZURE_CONTAINER_APP_NAME": "cut-in-test",
        "AZURE_REGISTRY_IDENTITY": "/test/identity",
        "AZURE_CONTAINER_APP_INGRESS": "internal",
        "AZURE_TEST_LOG": str(log),
        "EXISTING_APP": str(int(existing_app)),
        "BAD_DIGEST": str(int(bad_digest)),
        "BAD_TARGET": str(int(bad_target)),
    }
    run = subprocess.run(
        ["bash", str(REPO / "scripts/deploy_azure.sh")],
        cwd=checkout,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    calls = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    writes = [
        call for call in calls if call[0] == "containerapp" and call[1] in {"create", "update"}
    ]
    if bad_target:
        assert run.returncode != 0
        assert "Existing app is not running an image from the Cut In repository" in run.stderr
        assert ("acr", "build") not in [tuple(call[:2]) for call in calls]
        assert not writes
        return
    if bad_digest:
        assert run.returncode != 0
        assert "no usable image digest" in run.stderr
        assert not writes
        return

    assert run.returncode == 0, run.stderr
    assert len(writes) == 1
    assert writes[0][1] == operation
    assert writes[0][writes[0].index("--image") + 1] == IMAGE
    if operation == "create":
        assert writes[0][writes[0].index("--registry-identity") + 1] == "/test/identity"
        assert writes[0][writes[0].index("--ingress") + 1] == "internal"
    assert "Ready revision cut-in-test--0000001" in run.stdout
