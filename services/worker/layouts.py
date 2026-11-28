"""What one supported repository shape means: which paths are tests, which a patch may never
touch, how to run them and how to read the results."""

import re
from urllib.parse import quote
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from services.common import read_output
from typing import Callable


@dataclass(frozen=True)
class Layout:
    name: str
    is_test: Callable[[str], bool]
    protected: re.Pattern          # build, dependency and runner files a candidate may not change
    command: Callable              # (report_path, test_paths) -> argv after the interpreter
    interpreter: str
    parse: Callable                # report_path -> (results, collection_errors)
    default_paths: tuple = ("tests",)


def parse_junit(path):
    """Return ({`classname::name[param]`: passed|failed|skipped}, collection error count)."""
    results, collection_errors = {}, 0
    data = read_output(path, 8 * 1024 * 1024)
    if data is None:
        return results, collection_errors
    try:
        cases = list(ET.fromstring(data).iter("testcase"))
    except ET.ParseError:
        return results, 1
    for case in cases:
        tags = {child.tag for child in case}
        if not case.get("classname") and "error" in tags:
            collection_errors += 1
            continue
        status = "failed" if tags & {"failure", "error"} else "skipped" if "skipped" in tags else "passed"
        name = f"{case.get('classname')}::{case.get('name')}"
        if results.get(name) != "failed":
            results[name] = status
    return results, collection_errors


PYTEST = Layout(
    name="pytest",
    is_test=lambda path: path.startswith("tests/"),
    # root-level names that would shadow the test runner on PYTHONPATH are protected too
    protected=re.compile(
        r"(^|/)(conftest\.py|pytest\.ini|tox\.ini|setup\.py|setup\.cfg|pyproject\.toml|uv\.lock|"
        r"poetry\.lock|requirements[^/]*\.(txt|in))$|\.pth$|"
        r"^(src/)?(pytest|_pytest|pluggy|sitecustomize|usercustomize)(\.py$|/)|^probes/"),
    command=lambda report, paths: ["-m", "pytest", "-q", "-p", "no:cacheprovider",
                                   "--continue-on-collection-errors", f"--junitxml={report}", *paths],
    interpreter="python",
    parse=parse_junit,
)

def parse_node_junit(path):
    """Node's reporter: nested <testsuite> names, an absolute `file` per case, and a file that
    fails to load reported as a test case named after the file."""
    results, collection_errors = {}, 0
    data = read_output(path, 8 * 1024 * 1024)
    if data is None:
        return results, collection_errors
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return results, 1

    def walk(node, suites):
        nonlocal collection_errors
        for child in node:
            if child.tag == "testsuite":
                walk(child, [*suites, child.get("name", "")])
            elif child.tag == "testcase":
                file = child.get("file") or child.get("classname", "")
                name = child.get("name", "")
                for top in ("/tests/", "/probes/"):
                    if top in file:
                        file = top[1:] + file.rpartition(top)[2]
                tags = {item.tag for item in child}
                if "failure" in tags and name.endswith(file) and not suites:
                    collection_errors += 1
                    continue
                status = ("failed" if tags & {"failure", "error"}
                          else "skipped" if "skipped" in tags else "passed")
                key = "::".join([file, *suites, name])
                if results.get(key) != "failed":
                    results[key] = status

    walk(root, [])
    return results, collection_errors


# One shape only: npm project with a lock file, tests named *.test.* under `tests/`, run by the
# built-in `node --test` (TypeScript only as far as Node strips types). Dependencies are baked into
# the image at /node_modules.
# The pinned Node 22 JUnit writer omits the file attribute. Pass the event's
# source file through its classname field before the built-in XML serialization.
NODE_REPORTER = "data:text/javascript," + quote("""
import { junit } from 'node:test/reporters';
async function* withFile(events) {
  for await (const event of events) {
    if (event.data.file) event.data.classname = event.data.file;
    yield event;
  }
}
export default async function* report(events) { yield* junit(withFile(events)); }
""", safe="")

NODE = Layout(
    name="npm-node-test",
    is_test=lambda path: path.startswith("tests/"),
    protected=re.compile(
        r"(^|/)(package\.json|package-lock\.json|npm-shrinkwrap\.json|\.npmrc|\.nvmrc|"
        r"tsconfig[^/]*\.json)$|(^|/)node_modules/|^probes/"),
    command=lambda report, paths: [
        "--test", f"--test-reporter={NODE_REPORTER}", f"--test-reporter-destination={report}",
        *[f"{p}/**/*.test.{{js,mjs,cjs,ts,mts}}" for p in paths]],
    interpreter="node",
    parse=parse_node_junit,
)

LAYOUTS = {PYTEST.name: PYTEST, NODE.name: NODE}
