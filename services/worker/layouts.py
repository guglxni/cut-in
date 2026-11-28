"""What one supported repository shape means: which paths are tests, which a patch may never
touch, how to run them and how to read the results."""

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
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
    if not Path(path).is_file():
        return results, collection_errors
    try:
        cases = list(ET.parse(path).iter("testcase"))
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

LAYOUTS = {PYTEST.name: PYTEST}
