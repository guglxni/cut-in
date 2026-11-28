"""Mirror native Cut In issue statuses to its linked private Project board."""

import argparse
import json
import subprocess
import time

from seed_github import PAGES, REPO, TITLE_ID, api


OWNER = "guglxni"
PROJECT_NUMBER = 3


def gh_json(arguments, *, data=None):
    result = subprocess.run(
        ["gh", *arguments],
        input=json.dumps(data) if data is not None else None,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)


def gql(query):
    result = gh_json(["api", "graphql", "--input", "-"], data={"query": query})
    if result.get("errors"):
        raise RuntimeError(json.dumps(result["errors"]))
    return result["data"]


def batches(values, size=15):
    for start in range(0, len(values), size):
        yield values[start:start + size]


def sync():
    owner = ["--owner", OWNER, "--format", "json"]
    number = str(PROJECT_NUMBER)
    project = gh_json(["project", "view", number, *owner])
    if project["public"] or project["title"] != "Cut In":
        raise RuntimeError("Expected the private Cut In project")
    fields = gh_json(["project", "field-list", number, *owner])
    status = next(field for field in fields["fields"] if field["name"] == "Status")
    options = {option["name"]: option["id"] for option in status["options"]}
    issues = {
        item["number"]: item
        for item in api("issues" + PAGES, paginate=True)
        if "pull_request" not in item and TITLE_ID.match(item["title"])
    }

    def board_items():
        result = gh_json(["project", "item-list", number, *owner, "--limit", "200"])
        return {
            item["content"]["number"]: item
            for item in result["items"]
            if item.get("content", {}).get("repository") == REPO
            and item["content"].get("type") == "Issue"
        }

    items = board_items()
    missing = [issue for key, issue in issues.items() if key not in items]
    for chunk in batches(missing):
        body = " ".join(
            f"i{issue['number']}: addProjectV2ItemById(input: "
            f"{{projectId: {json.dumps(project['id'])}, contentId: {json.dumps(issue['node_id'])}}}) "
            "{ item { id } }"
            for issue in chunk
        )
        gql(f"mutation {{ {body} }}")

    for _ in range(5):
        items = board_items()
        if issues.keys() <= items.keys():
            break
        time.sleep(1)
    changed = []
    for key, issue in issues.items():
        native_status = issue.get("status")
        if isinstance(native_status, dict):
            native_status = native_status.get("name")
        if native_status not in options:
            raise RuntimeError(f"Issue #{key} has an unavailable native status: {native_status!r}")
        if key not in items:
            raise RuntimeError(f"Issue #{key} is missing from the linked board")
        if items[key].get("status") != native_status:
            changed.append((key, items[key]["id"], options[native_status]))
    for chunk in batches(changed):
        body = " ".join(
            f"i{key}: updateProjectV2ItemFieldValue(input: "
            f"{{projectId: {json.dumps(project['id'])}, itemId: {json.dumps(item_id)}, "
            f"fieldId: {json.dumps(status['id'])}, value: {{singleSelectOptionId: {json.dumps(option)}}}}}) "
            "{ projectV2Item { id } }"
            for key, item_id, option in chunk
        )
        gql(f"mutation {{ {body} }}")
    print(f"{len(issues)} issues, {len(missing)} new board cards, {len(changed)} changed statuses")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="update the private board")
    if not parser.parse_args().apply:
        parser.error("pass --apply to add and synchronize issue cards")
    sync()
