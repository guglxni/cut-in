import importlib.util
from pathlib import Path

import pytest


spec = importlib.util.spec_from_file_location(
    "smoke_azure", Path(__file__).resolve().parents[3] / "scripts/smoke_azure.py"
)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


def test_http_smoke_follows_the_committed_page_asset_and_checks_readiness():
    responses = {
        "/healthz": (b'{"status":"ok"}', "application/json"),
        "/readyz": (b'{"status":"ready"}', "application/json"),
        "/": (b'<div id="root"></div><script type="module" src="/assets/app-123.js"></script>', "text/html"),
        "/assets/app-123.js": (b"const app = {};", "text/javascript"),
    }

    def fetch(path, limit):
        data, mime = responses[path]
        return data[:limit], mime

    smoke.check(fetch)
    responses["/assets/app-123.js"] = (b"an HTML fallback", "text/html")
    with pytest.raises(ValueError, match="JavaScript"):
        smoke.check(fetch)
    responses["/readyz"] = (b'{"status":"starting"}', "application/json")
    with pytest.raises(ValueError, match="readyz"):
        smoke.check(fetch)
