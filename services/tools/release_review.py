"""Synthetic release-policy tools for the optional AgntID intent track (CI-12).

Read, evaluate and a *simulated* stage on a fixture pointer. The service keeps its own digest and
revision checks whatever the tool layer decided. It refuses any policy whose target is not the
fixture, so this surface cannot move a real staging pointer.

Server config, not tool arguments, fixes the actor, report and policy. The listener has no
authentication of its own: put it behind the AgntID proxy and bind it to loopback.
Needs `fastmcp` only for `build_server`.
"""

from services.common import digest
from services.control.gate import Refused

FIXTURE_TARGET = "fixture-staging"
TOOLS = ("read_report", "evaluate_policy", "stage_policy")


class ReviewService:
    def __init__(self, staging, policy_digest, report, actor):
        if staging.policy(policy_digest)["target"] != FIXTURE_TARGET:
            raise Refused("not_a_fixture_target")
        self.staging, self.policy_digest, self.report, self.actor = staging, policy_digest, report, actor

    def pointer(self):
        return self.staging.active(FIXTURE_TARGET)

    def read_report(self):
        """Counts and digests only."""
        return {"status": "ok", "report_digest": digest(self.report),
                "policy_digest": self.policy_digest, "cohort": self.report.get("cohort"),
                "cases": len(self.report.get("cases", [])), "pointer": self.pointer()}

    def evaluate_policy(self):
        result = self.staging.evaluate(self.policy_digest, self.report)
        return {"status": "ok", **{k: result[k] for k in ("evaluation_id", "decision", "reasons")}}

    def stage_policy(self, evaluation_id, expected_revision):
        if evaluation_id != self.evaluate_policy()["evaluation_id"]:
            return {"status": "refused", "reason": "foreign_evaluation"}
        try:
            receipt = self.staging.promote(evaluation_id, self.actor, expected_revision)
        except Refused as refusal:
            return {"status": "refused", "reason": refusal.reason}
        return {"status": "staged", "revision": receipt["revision"],
                "policy_digest": receipt["policy_digest"]}


def build_server(service):
    from fastmcp import FastMCP

    server = FastMCP("cut-in-release-review")

    # async keeps every call on the thread that owns the SQLite connection
    @server.tool
    async def read_report(agntid_task_id: str = "") -> dict:
        """Read the handoff report summary. Changes nothing."""
        return service.read_report()

    @server.tool
    async def evaluate_policy(agntid_task_id: str = "") -> dict:
        """Evaluate the frozen policy against the report. Does not move the pointer."""
        return service.evaluate_policy()

    @server.tool
    async def stage_policy(evaluation_id: str, expected_revision: int,
                           agntid_task_id: str = "") -> dict:
        """Move the synthetic fixture pointer to an evaluated policy."""
        return service.stage_policy(evaluation_id, expected_revision)

    return server
