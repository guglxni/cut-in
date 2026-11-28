"""Run one text case against two agent revisions with independent sessions and state (CI-13).

Wire format: Nasiko A2A v1.0 JSON-RPC `SendMessage` (docs/A2A_PROTOCOL.md at f9ad869), tested only
against a local stub. The operator supplies `provision(arm, database_path)`, which points that
revision's tool server at this arm's fixture and returns its A2A URL. This report is its own cohort;
it is never mixed with coding results.
"""

import json
import re
import uuid
from decimal import Decimal, localcontext
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

from services.common import digest
from services.tools.fixture import Fixture
from services.tools.grader import grade


class DirectEndpoint(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def session_from_reply(reply, request_id):
    if not isinstance(reply, dict) or reply.get("jsonrpc") != "2.0" or reply.get("id") != request_id:
        raise ValueError("unmatched_a2a_response")
    if "error" in reply:
        raise RuntimeError("a2a_rpc_error")
    result = reply.get("result")
    if not isinstance(result, dict) or ("task" in result) == ("message" in result):
        raise ValueError("malformed_a2a_result")
    if "task" in result:
        task = result["task"]
        if not isinstance(task, dict) or not isinstance(task.get("status"), dict):
            raise ValueError("malformed_a2a_task")
        ids = [task.get("contextId"), task.get("id"), task["status"].get("state")]
        if not all(isinstance(value, str) and value.strip() for value in ids):
            raise ValueError("incomplete_a2a_task")
        return {"context_id": ids[0], "task_id": ids[1], "state": ids[2]}
    message = result["message"]
    if (not isinstance(message, dict) or message.get("role") != "ROLE_AGENT"
            or not all(isinstance(message.get(k), str) and message[k].strip()
                       for k in ("messageId", "contextId"))
            or not isinstance(message.get("parts"), list) or not message["parts"]):
        raise ValueError("incomplete_a2a_message")
    return {"context_id": message["contextId"], "task_id": message.get("taskId"), "state": "MESSAGE"}


def send_message(url, text, token=None, timeout=120):
    """One new conversation: no contextId or taskId is sent."""
    body = {"jsonrpc": "2.0", "id": uuid.uuid4().hex, "method": "SendMessage", "params": {
        "message": {"messageId": uuid.uuid4().hex, "role": "ROLE_USER", "parts": [{"text": text}]}}}
    headers = {"Content-Type": "application/json", "A2A-Version": "1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, json.dumps(body).encode(), headers)
    with build_opener(DirectEndpoint).open(request, timeout=timeout) as response:
        return session_from_reply(json.load(response), body["id"])


def price(ledger):
    """Exact total of settled rows with unique ids, else None. Never zero by default."""
    if not isinstance(ledger, list) or not all(isinstance(row, dict) for row in ledger):
        return None
    ids = [row.get("id") for row in ledger]
    if (not ledger or not all(isinstance(i, str) and i.strip() for i in ids) or len(set(ids)) != len(ids)
            or any(row.get("status") != "settled" or not isinstance(row.get("usd"), str)
                   for row in ledger)):
        return None
    values = [row["usd"] for row in ledger]
    if any(len(value) > 80 or not re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9]+)?", value) for value in values):
        return None
    with localcontext() as context:
        context.prec = 160 + len(str(len(values)))
        return str(sum(map(Decimal, values)))


def run_arm(arm, case, directory, provision, send=send_message):
    """`arm` = {name, agent_version, model_config}. `case` = {id, input, bookings, expected}."""
    if not arm.get("agent_version") or not arm.get("model_config"):
        raise ValueError("exact agent version and model config are required")
    attempt = f"att_{uuid.uuid4().hex}"
    path = Path(directory) / f"{attempt}.db"
    fixture = Fixture(path, case["id"], attempt, "agent", "reviewer", bookings=case["bookings"])
    record = {**arm, "attempt_id": attempt, "start_state_digest": digest(case["bookings"]),
              "session": None, "status": "completed", "grade": None}
    try:
        try:
            record["session"] = send(provision(arm, path), case["input"])
        except Exception as error:
            record["status"] = f"unavailable: {type(error).__name__}"
            return record
        if record["session"]["state"] not in ("TASK_STATE_COMPLETED", "MESSAGE"):
            record["status"] = f"unavailable: {record['session']['state']}"
            return record
        rooms = {b: fixture.booking(b)["room"] for b in case["bookings"]}
        record["grade"] = grade(case["expected"], fixture.events(), rooms, fixture.outbox())
        return record
    finally:
        try:
            page = fixture.event_refs()
            record["event_refs"] = page
            while len(page) == 100:
                page = fixture.event_refs(after=page[-1]["cursor"])
                record["event_refs"].extend(page)
        finally:
            fixture.close()


def run_pair(case, arms, directory, provision, send=send_message, ledgers=None, origin="synthetic"):
    """`ledgers` maps arm name to Router rows, read after settlement."""
    if len(arms) != 2 or len({arm["name"] for arm in arms}) != 2:
        raise ValueError("a pair has two differently named arms")
    results = [run_arm(arm, case, directory, provision, send) for arm in arms]
    for result in results:
        result["usd"] = price((ledgers or {}).get(result["name"], []))
    sessions = [r["session"]["context_id"] for r in results if r["session"]]
    problems = []
    if any(not session for session in sessions):
        problems.append("missing_session")
    row_ids = [row["id"] for result in results if result["usd"] is not None
               for row in ledgers[result["name"]]]
    if len(set(row_ids)) != len(row_ids):
        problems.append("duplicate_cost_row")
    if len(sessions) != len(set(sessions)):
        problems.append("shared_session")
    if any(r["grade"] is None for r in results):
        problems.append("ungraded_arm")
    if any(r["usd"] is None for r in results):
        problems.append("missing_price")
    return {"cohort": "text_a2a", "origin": origin, "case_id": case["id"],
            "case_digest": digest(case), "arms": results, "comparable": not problems,
            "problems": problems}
