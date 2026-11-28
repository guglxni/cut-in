"""Seed or reconcile the Cut In backlog while preserving owners and issue status."""

import argparse
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO = "guglxni/cut-in"
VERSION = "2026-03-10"
MILESTONES = {
    "M1": "M1 Foundation and source admission",
    "M2": "M2 Python and priced native replay",
    "M3": "M3 Decision report and submission",
    "M4": "M4 Reach extensions",
    "M5": "M5 Experiments and operations",
}
PREVIOUS_MILESTONES = {
    "M1": "M1 Foundation and authentic case",
    "M2": "M2 Voice, checkpoints and priced replay",
    "M3": "M3 Policy, release gate and demo",
    "M4": "M4 Native coding and additional sources",
    "M5": "M5 Research and operations",
}
TITLE_ID = re.compile(r"^\[(CI-\d+)\]")
PAGES = "?per_page=100&state=all"


def api(path, *, method=None, data=None, paginate=False):
    command = ["gh", "api", "-H", f"X-GitHub-Api-Version: {VERSION}", f"repos/{REPO}/{path}"]
    if method:
        command += ["--method", method]
    if paginate:
        command += ["--paginate", "--slurp"]
    if data is not None:
        command += ["--input", "-"]
    result = subprocess.run(
        command,
        input=json.dumps(data) if data is not None else None,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"{' '.join(command)}\n{result.stderr.strip()}")
    value = json.loads(result.stdout) if result.stdout.strip() else None
    if paginate:
        return [item for page in value for item in page]
    return value


def load_units():
    units = json.loads((ROOT / "planning/units.json").read_text())
    requirements = set(re.findall(r"\| (R-\d+) \|", (ROOT / "REQUIREMENTS.md").read_text()))
    seen = set()
    for unit in units:
        if unit["id"] in seen or set(unit["blocked_by"]) - seen:
            raise ValueError(f"Invalid topological order at {unit['id']}")
        if unit["milestone"] not in MILESTONES:
            raise ValueError(f"Invalid milestone at {unit['id']}")
        if not unit["requirements"] or set(unit["requirements"]) - requirements:
            raise ValueError(f"Invalid requirement at {unit['id']}")
        if not isinstance(unit["acceptance"], list) or not all(unit["acceptance"]):
            raise ValueError(f"Missing acceptance criteria at {unit['id']}")
        seen.add(unit["id"])
    return units


def ensure_labels(units):
    colors = {
        "aidlc:unit": ("7057ff", "AI-DLC implementation Unit"),
        "priority:p0": ("b60205", "Vertical-slice priority"),
        "priority:p1": ("d4c5f9", "Full-product follow-up"),
        "priority:p2": ("c5def5", "Upstream and publication"),
    }
    for lane in sorted({unit["lane"] for unit in units}):
        colors[f"lane:{lane}"] = ("1d76db", f"Cut In {lane} work")
    existing = {item["name"] for item in api("labels?per_page=100", paginate=True)}
    for name, (color, description) in colors.items():
        if name not in existing:
            api("labels", method="POST", data={"name": name, "color": color, "description": description})


def ensure_milestones(*, reconcile):
    existing = {item["title"]: item["number"] for item in api("milestones" + PAGES, paginate=True)}
    for milestone, title in MILESTONES.items():
        previous = PREVIOUS_MILESTONES[milestone]
        if previous in existing:
            if title in existing or not reconcile:
                raise RuntimeError(f"Review and reconcile existing milestone: {previous}")
            number = existing.pop(previous)
            api(f"milestones/{number}", method="PATCH", data={"title": title})
            existing[title] = number
        if title not in existing:
            existing[title] = api("milestones", method="POST", data={"title": title})["number"]
    return {key: existing[title] for key, title in MILESTONES.items()}


def issue_body(unit, issues, *, docs_ref):
    requirements = ", ".join(unit["requirements"])
    dependencies = ", ".join(f"#{issues[key]['number']} ({key})" for key in unit["blocked_by"])
    criteria = "\n".join(f"- [ ] {criterion}" for criterion in unit["acceptance"])
    docs = f"https://github.com/{REPO}/blob/{docs_ref}"
    design = f"\n- **Design:** [Implementation specification]({docs}/{unit['design']})" if "design" in unit else ""
    return f"""## Intent

{unit['intent']}

- **Milestone:** {MILESTONES[unit['milestone']]}
- **Traceability:** {requirements} in [REQUIREMENTS.md]({docs}/REQUIREMENTS.md)
- **Blocked by:** {dependencies or "None"}{design}

## Acceptance criteria

{criteria}
- [ ] The PR maps the change to the requirements above and reports verification, limitations and evidence that can be safely shared.

## Verification

{unit['verification']}

## AI-DLC execution

1. Initialization and inception: check blockers and repo context, write the bounded objective, scope, non-goals and acceptance evidence.
2. Construction: record the functional design and relevant nonfunctional constraints, then implement the smallest scoped change. Run the offline tests and the named integration checks.
3. Operation: attach redacted evidence, update docs or rollback notes affected by the change, and open a draft PR with `Closes #<this issue>`. Send for review when checks pass. Maintainers make merge and promotion decisions.

See [AI-DLC workflow]({docs}/docs/AIDLC.md) and [system architecture]({docs}/architecture.md).
"""


def existing_issues():
    issues = {}
    for issue in api("issues" + PAGES, paginate=True):
        unit_id = TITLE_ID.match(issue["title"])
        if "pull_request" in issue or unit_id is None:
            continue
        key = unit_id.group(1)
        if key in issues:
            raise RuntimeError(f"Duplicate issue for {key}; resolve it before seeding")
        issues[key] = issue
    return issues


def sync_dependencies(units, issues, *, reconcile):
    planned = []
    removed = 0
    added = 0
    for unit in units:
        number = issues[unit["id"]]["number"]
        endpoint = f"issues/{number}/dependencies/blocked_by"
        current = {item["id"] for item in api(f"{endpoint}?per_page=100", paginate=True)}
        expected = {issues[key]["id"] for key in unit["blocked_by"]}
        if reconcile:
            for stale in sorted(current - expected):
                api(f"{endpoint}/{stale}", method="DELETE")
                removed += 1
        planned.extend((endpoint, blocker) for blocker in sorted(expected - current))
    for endpoint, blocker in planned:
        api(endpoint, method="POST", data={"issue_id": blocker})
        added += 1
    return added, removed


def seed(units, *, reconcile, docs_ref):
    api("planning-statuses")
    issues = existing_issues()
    if reconcile and any(issues.get(unit["id"], {}).get("state") != "open" for unit in units):
        raise RuntimeError("Reconciliation requires every planned Unit to be an existing open issue")
    milestones = ensure_milestones(reconcile=reconcile)
    ensure_labels(units)
    changed = 0
    for unit in units:
        key = unit["id"]
        title = f"[{key}] {unit['title']}"
        labels = ["aidlc:unit", f"lane:{unit['lane']}", f"priority:{unit['priority'].lower()}"]
        milestone = milestones[unit["milestone"]]
        if key not in issues:
            issues[key] = api(
                "issues",
                method="POST",
                data={
                    "title": title,
                    "body": issue_body(unit, issues, docs_ref=docs_ref),
                    "labels": labels,
                    "milestone": milestone,
                    "status": "Backlog" if unit["blocked_by"] else "Todo",
                },
            )
        elif reconcile:
            issue = issues[key]
            existing_labels = [label["name"] for label in issue["labels"]]
            custom_labels = [
                name for name in existing_labels
                if name != "aidlc:unit" and not name.startswith(("lane:", "priority:"))
            ]
            values = {
                "title": title,
                "body": issue_body(unit, issues, docs_ref=docs_ref),
                "labels": sorted(set(labels + custom_labels)),
                "milestone": milestone,
            }
            previous = {
                "title": issue["title"],
                "body": issue["body"],
                "labels": sorted(existing_labels),
                "milestone": (issue["milestone"] or {}).get("number"),
            }
            patch = {field: value for field, value in values.items() if value != previous[field]}
            if patch:
                issues[key] = api(f"issues/{issue['number']}", method="PATCH", data=patch)
                changed += 1
        print(f"{key} {issues[key]['html_url']}", flush=True)

    added, removed = sync_dependencies(units, issues, reconcile=reconcile)

    index = [
        "# GitHub Unit index",
        "",
        "[Live issues](https://github.com/guglxni/cut-in/issues) · [Delivery plan](../PLAN.md) · [AI-DLC](../docs/AIDLC.md)",
        "",
        "Issue numbers and owners are stable across the Nasiko replay pivot. Fetch native status and blockers before starting work. P0 denotes the submission path. P1 and P2 extend reach and robustness.",
        "",
        "| Unit | Milestone | Priority | Issue | Blocked by |",
        "| --- | --- | --- | --- | --- |",
    ]
    for unit in sorted(units, key=lambda item: item["id"]):
        issue = issues[unit["id"]]
        title = unit["title"]
        dependencies = ", ".join(
            f"[{key}]({issues[key]['html_url']})" for key in unit["blocked_by"]
        ) or "–"
        index.append(
            f"| {unit['id']} | {unit['milestone']} | {unit['priority']} | "
            f"[#{issue['number']} {title}]({issue['html_url']}) | {dependencies} |"
        )
    (ROOT / "planning/README.md").write_text("\n".join(index) + "\n")
    print(f"{len(units)} Units, {changed} updated issues, {added} new edges, {removed} stale edges removed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write to the Cut In GitHub repository")
    parser.add_argument("--reconcile", action="store_true", help="update existing bodies, labels, milestones and native dependencies")
    parser.add_argument("--docs-ref", default="main", help="published ref for requirement and workflow links")
    args = parser.parse_args()
    units = load_units()
    if args.reconcile and not args.apply:
        parser.error("--reconcile requires --apply")
    if args.apply:
        seed(units, reconcile=args.reconcile, docs_ref=args.docs_ref)
    else:
        for unit in units:
            print(unit["id"], unit["milestone"], unit["title"])


if __name__ == "__main__":
    main()
