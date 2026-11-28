"""Check the deployed HTTP contract from a runner with ingress access."""

import json
import re
import sys
from html.parser import HTMLParser
from urllib.request import HTTPRedirectHandler, build_opener


class EntryPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.module = None
        self.has_root = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and attrs.get("id") == "root":
            self.has_root = True
        if tag == "script" and attrs.get("type") == "module":
            src = attrs.get("src") or ""
            if re.fullmatch(r"/assets/[A-Za-z0-9_.-]+\.js", src):
                self.module = src


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def check(fetch):
    for path, expected in (("/healthz", "ok"), ("/readyz", "ready")):
        content, mime = fetch(path, 4096)
        if mime != "application/json" or json.loads(content) != {"status": expected}:
            raise ValueError(f"Unexpected response from {path}")

    html, mime = fetch("/", 65536)
    page = EntryPage()
    page.feed(html.decode("utf-8"))
    if mime != "text/html" or not page.has_root or not page.module:
        raise ValueError("Deployment did not serve the built Cut In browser entry")
    prefix, mime = fetch(page.module, 512)
    if mime not in {"text/javascript", "application/javascript"} or not prefix.strip():
        raise ValueError("The referenced JavaScript asset is unavailable")


def main(fqdn):
    if not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", fqdn):
        raise ValueError("Invalid Container Apps ingress hostname")
    opener = build_opener(NoRedirect())

    def fetch(path, limit):
        with opener.open(f"https://{fqdn}{path}", timeout=10) as response:
            if response.status != 200:
                raise ValueError(f"Unexpected HTTP {response.status} for {path}")
            return response.read(limit), response.headers.get_content_type()

    check(fetch)
    print("HTTP 200 and expected content for health, readiness, browser entry and JavaScript asset.")


if __name__ == "__main__":
    main(sys.argv[1])
