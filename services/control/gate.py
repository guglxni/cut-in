"""Judge an exact handoff policy and move the staging pointer (CI-15).

CI-14 has not published a report schema, so this is the shape the gate reads:

  report = {policy_digest, corpus_digest, cohort: "heldout"|"development"|"demo",
            budget, models: {candidate, reference},           # requested = policy's
            cases: [{case_id, cluster_id, applicable,
                     candidate: {grade, critical, ledger: [{id, usd, status, model}]},
                     reference: {...}}]}

`candidate` is the whole handoff policy on a case, fallback included, so its ledger holds the
cheap draft and the continuation. `grade` is resolved|unresolved|invalid|unavailable. `usd` is a
decimal string. A ledger id may appear once per policy arm.

CI-03 owns lineage persistence; the small pointer store here should be folded into it.
"""

import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction

from services.common import digest

POLICY_KEYS = ("target", "selector", "applicability", "fallback", "reference", "candidate_models",
               "reference_models", "budget", "corpus_digest", "case_ids", "currency",
               "min_clusters", "min_valid_coverage", "max_quality_loss", "min_savings")
MEASURED = {"resolved": 1, "unresolved": 0}
NATIVE_SWITCH_INTERVAL_METHOD = "paired_chernoff_bonferroni_v1"


class Refused(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def require_current_switch_interval(decision):
    if decision.get("interval_method") != NATIVE_SWITCH_INTERVAL_METHOD:
        raise Refused("recompute_gate_decision")


def corpus_digest(case_ids):
    return digest(sorted(case_ids))


def names(value):
    return (isinstance(value, list) and bool(value)
            and all(isinstance(item, str) and item.strip() for item in value)
            and len(set(value)) == len(value))


def validate_policy(policy):
    if not isinstance(policy, dict):
        return ["malformed_policy"]
    problems = [f"missing_{key}" for key in POLICY_KEYS if key not in policy]
    if problems:
        return problems
    if not names(policy["case_ids"]):
        problems.append("invalid_case_ids")
    elif policy["corpus_digest"] != corpus_digest(policy["case_ids"]):
        problems.append("corpus_digest_mismatch")
    for key in ("candidate_models", "reference_models"):
        if not names(policy[key]):
            problems.append(f"invalid_{key}")
    for key in ("target", "selector", "applicability", "fallback", "reference"):
        if not isinstance(policy[key], str) or not policy[key].strip():
            problems.append(f"invalid_{key}")
    if not isinstance(policy["budget"], dict) or not policy["budget"]:
        problems.append("invalid_budget")
    if policy["currency"] != "USD":
        problems.append("unsupported_currency")
    for key in ("min_valid_coverage", "max_quality_loss", "min_savings"):
        value = policy[key]
        if isinstance(value, bool) or not isinstance(value, (float, int)) or not 0 <= value <= 1:
            problems.append(f"invalid_{key}")
    if type(policy["min_clusters"]) is not int:
        problems.append("invalid_min_clusters")
    elif policy["min_clusters"] < 2:
        problems.append("single_case_policy")  # one case can demonstrate a hold, never a rollout
    return problems


def arm_cost(entries, policy_models, seen, currency):
    """Exact total of one arm's ledger, or a typed reason."""
    if not isinstance(entries, list) or not entries:
        return None, "missing_price"
    total = Decimal(0)
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str) or not entry["id"].strip():
            return None, "missing_ledger_id"
        if entry["id"] in seen:
            return None, "duplicate_cost_row"
        seen.add(entry["id"])
        if entry.get("status") != "settled" or not isinstance(entry.get("usd"), str):
            return None, "unsettled_price"
        if entry.get("currency", currency) != currency:
            return None, "currency_mismatch"
        if entry.get("model") not in policy_models:
            return None, "wrong_model"
        value = entry["usd"]
        if len(value) > 80 or not re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9]+)?", value):
            return None, "unreadable_price"
        total += Decimal(value)
    return total, None


def judge(policy, report):
    """Return {decision: pass|block|insufficient_evidence, reasons, measures}."""
    with localcontext() as context:
        # Ledger rows have at most 80 digits. Additions, ratios and threshold products
        # also need room for mixed scales and the number of rows in memory.
        context.prec = 220
        return _judge(policy, report)


def _judge(policy, report):
    def out(decision, reasons, **measures):
        return {"decision": decision, "reasons": sorted(set(reasons)), "measures": measures}

    mismatched = validate_policy(policy)
    if mismatched:
        return out("insufficient_evidence", mismatched)
    if not isinstance(report, dict):
        return out("insufficient_evidence", ["malformed_report"])
    if report.get("policy_digest") != digest(policy):
        mismatched.append("stale_or_foreign_policy")
    if report.get("corpus_digest") != policy["corpus_digest"]:
        mismatched.append("corpus_mismatch")
    if report.get("budget") != policy["budget"]:
        mismatched.append("budget_mismatch")
    if report.get("models") != {"candidate": policy["candidate_models"],
                                "reference": policy["reference_models"]}:
        mismatched.append("model_config_mismatch")
    if mismatched:
        return out("insufficient_evidence", mismatched)

    cases = report.get("cases")
    if not isinstance(cases, list) or any(
        not isinstance(case, dict)
        or any(not isinstance(case.get(key), str) or not case[key].strip()
               for key in ("cluster_id", "case_id"))
        or type(case.get("applicable")) is not bool
        or any(not isinstance(case.get(arm), dict) or type(case[arm].get("critical")) is not bool
               or case[arm].get("grade") not in ("resolved", "unresolved", "invalid", "unavailable")
               for arm in ("candidate", "reference"))
        for case in cases
    ):
        return out("insufficient_evidence", ["malformed_report"])
    # A verified critical failure blocks even if the rest of the evidence is incomplete.
    if any(case["candidate"].get("critical") for case in cases):
        return out("block", ["critical_regression"])

    reasons = []
    if report.get("cohort") != "heldout":
        reasons.append("not_heldout")
    ids = [case["case_id"] for case in cases]
    if sorted(ids) != sorted(policy["case_ids"]):
        reasons.append("cohort_incomplete_or_altered")

    seen = {"candidate": set(), "reference": set()}
    models = {"candidate": policy["candidate_models"], "reference": policy["reference_models"]}
    pairs, totals, invalid = [], {"candidate": Decimal(0), "reference": Decimal(0)}, 0
    for case in cases:
        # Inapplicable cases stay in the comparison: the policy's fallback ran and was paid for.
        for arm in ("candidate", "reference"):
            cost, problem = arm_cost(case[arm].get("ledger"), models[arm], seen[arm],
                                     policy["currency"])
            if problem:
                reasons.append(problem)
            else:
                totals[arm] += cost
        grades = case["candidate"].get("grade"), case["reference"].get("grade")
        if all(g in MEASURED for g in grades):
            pairs.append((case["cluster_id"], MEASURED[grades[0]], MEASURED[grades[1]]))
        else:
            invalid += 1

    clusters = {}
    for cluster, candidate, reference in pairs:
        clusters.setdefault(cluster, []).append(candidate - reference)
    coverage = Fraction(len(pairs), len(policy["case_ids"]))
    if coverage < Fraction(str(policy["min_valid_coverage"])):
        reasons.append("insufficient_valid_coverage")
    if len(clusters) < policy["min_clusters"]:
        reasons.append("insufficient_clusters")

    measures = {
        "scheduled": len(policy["case_ids"]), "valid_pairs": len(pairs), "invalid": invalid,
        "clusters": len(clusters),
        "applicable": sum(bool(case.get("applicable")) for case in cases),
        "n11": sum(c and r for _, c, r in pairs),
        "n10_reference_only": sum(r and not c for _, c, r in pairs),
        "n01_candidate_only": sum(c and not r for _, c, r in pairs),
        "n00": sum(not c and not r for _, c, r in pairs),
    }
    if reasons:
        return out("insufficient_evidence", reasons, **measures)
    if totals["reference"] <= 0:
        return out("insufficient_evidence", ["zero_reference_cost"], **measures)

    # each source cluster counts once, however many near-duplicates or repeats it holds
    difference = sum(Fraction(sum(v), len(v)) for v in clusters.values()) / len(clusters)
    savings = 1 - totals["candidate"] / totals["reference"]
    measures.update(paired_difference=float(difference), savings=str(savings.quantize(Decimal("0.0001"))),
                    candidate_usd=str(totals["candidate"]), reference_usd=str(totals["reference"]))
    if -difference > Fraction(str(policy["max_quality_loss"])):
        reasons.append("quality_loss")
    if totals["candidate"] > totals["reference"] * (1 - Decimal(str(policy["min_savings"]))):
        reasons.append("savings_below_minimum")
    return out("block" if reasons else "pass", reasons, **measures)


class Staging:
    """`promoters` and `actor` come from server configuration and the authenticated session.
    Every evaluation, refusal and promotion is appended; nothing is updated in place."""

    def __init__(self, path, promoters, clock=lambda: datetime.now(timezone.utc).isoformat()):
        self.promoters, self.clock = frozenset(promoters), clock
        self.db = sqlite3.connect(path, timeout=10, isolation_level=None)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS policy (digest TEXT PRIMARY KEY, body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS evaluation (id TEXT PRIMARY KEY, body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS switch_decision (id TEXT PRIMARY KEY, body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS pointer (
              target TEXT NOT NULL, revision INTEGER NOT NULL, policy_digest TEXT NOT NULL,
              evaluation_id TEXT, actor TEXT NOT NULL, kind TEXT NOT NULL, at TEXT NOT NULL,
              PRIMARY KEY (target, revision));
            CREATE TABLE IF NOT EXISTS refusal (
              at TEXT NOT NULL, actor TEXT, evaluation_id TEXT, reason TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS pointer_request (
              actor TEXT NOT NULL, request_id TEXT NOT NULL, inputs TEXT NOT NULL,
              receipt TEXT NOT NULL, PRIMARY KEY(actor, request_id));
        """)

    def close(self):
        self.db.close()

    @contextmanager
    def _tx(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def freeze(self, policy):
        problems = validate_policy(policy)
        if problems:
            raise Refused(problems[0])
        self.db.execute("INSERT OR IGNORE INTO policy VALUES (?, ?)",
                        (digest(policy), json.dumps(policy, sort_keys=True)))
        return digest(policy)

    def policy(self, policy_digest):
        row = self.db.execute("SELECT body FROM policy WHERE digest = ?", (policy_digest,)).fetchone()
        if row is None:
            raise Refused("policy_not_frozen")
        return json.loads(row[0])

    def evaluate(self, policy_digest, report):
        body = {"policy_digest": policy_digest, "report_digest": digest(report),
                **judge(self.policy(policy_digest), report)}
        evaluation_id = "eval_" + digest(body)[:24]
        self.db.execute("INSERT OR IGNORE INTO evaluation VALUES (?, ?)",
                        (evaluation_id, json.dumps(body, sort_keys=True)))
        return {"evaluation_id": evaluation_id, **body}

    def active(self, target):
        row = self.db.execute(
            "SELECT revision, policy_digest FROM pointer WHERE target = ? "
            "ORDER BY revision DESC LIMIT 1", (target,)).fetchone()
        return {"revision": row[0], "policy_digest": row[1]} if row else {
            "revision": 0, "policy_digest": "reference"}

    def _move(self, target, expected_revision, policy_digest, evaluation_id, actor, kind):
        if self.active(target)["revision"] != expected_revision:
            raise Refused("revision_conflict")
        receipt = (target, expected_revision + 1, policy_digest, evaluation_id, actor, kind,
                   self.clock())
        self.db.execute("INSERT INTO pointer VALUES (?, ?, ?, ?, ?, ?, ?)", receipt)
        return dict(zip(("target", "revision", "policy_digest", "evaluation_id", "actor", "kind", "at"),
                        receipt))

    def _audited(self, actor, evaluation_id, move, request_id=None, inputs=None):
        try:
            with self._tx():
                if actor not in self.promoters:
                    raise Refused("unauthorized")
                if request_id is None:
                    return move()
                if not isinstance(request_id, str) or not 1 <= len(request_id) <= 128:
                    raise Refused("invalid_request_id")
                signature = digest(inputs)
                prior = self.db.execute("SELECT inputs,receipt FROM pointer_request WHERE actor=? AND request_id=?",
                                        (actor, request_id)).fetchone()
                if prior:
                    if prior[0] != signature:
                        raise Refused("request_conflict")
                    return json.loads(prior[1])
                receipt = move()
                self.db.execute("INSERT INTO pointer_request VALUES (?,?,?,?)",
                                (actor, request_id, signature, json.dumps(receipt)))
                return receipt
        except Refused as refusal:
            self.db.execute("INSERT INTO refusal VALUES (?, ?, ?, ?)",
                            (self.clock(), actor, evaluation_id, refusal.reason))
            raise

    def promote(self, evaluation_id, actor, expected_revision, *, request_id=None):
        def move():
            row = self.db.execute("SELECT body FROM evaluation WHERE id = ?",
                                  (evaluation_id,)).fetchone()
            if row is None:
                raise Refused("unknown_evaluation")
            body = json.loads(row[0])
            if body["decision"] != "pass":
                raise Refused(body["decision"])
            if self.db.execute("SELECT 1 FROM pointer WHERE evaluation_id = ? AND kind = 'promote'",
                               (evaluation_id,)).fetchone():
                raise Refused("already_promoted")
            target = self.policy(body["policy_digest"])["target"]
            return self._move(target, expected_revision, body["policy_digest"], evaluation_id,
                              actor, "promote")

        return self._audited(actor, evaluation_id, move, request_id, ["promote", evaluation_id, expected_revision])

    def rollback(self, target, to_revision, actor, expected_revision, *, request_id=None):
        """Append a new revision restoring an earlier policy. History is never rewritten."""
        def move():
            if to_revision == 0:
                restored = "reference"
                previous_evaluation = None
            else:
                row = self.db.execute(
                    "SELECT policy_digest,evaluation_id FROM pointer WHERE target = ? AND revision = ?",
                    (target, to_revision)).fetchone()
                if row is None or to_revision >= expected_revision:
                    raise Refused("unknown_revision")
                restored, previous_evaluation = row
                if restored != "reference":
                    self.policy(restored)
            return self._move(target, expected_revision, restored, previous_evaluation if target == "fixture-default-model" else None, actor, "rollback")

        return self._audited(actor, None, move, request_id, ["rollback", target, to_revision, expected_revision])

    def freeze_switch(self, envelope):
        """Ingest the trusted operator's bound native gate result; tool callers cannot submit it."""
        if not isinstance(envelope, dict) or not isinstance(envelope.get("decision"), dict):
            raise Refused("no_gate_decision")
        decision = envelope["decision"]
        required = ("run_id", "candidate", "policy_digest")
        if any(not isinstance(envelope.get(k), str) or not envelope[k].strip() for k in required):
            raise Refused("no_gate_decision")
        if self.policy(envelope["policy_digest"])["target"] != "fixture-staging":
            raise Refused("not_a_fixture_target")
        if decision.get("verdict") not in ("pass", "block", "insufficient_evidence"):
            raise Refused("no_gate_decision")
        require_current_switch_interval(decision)
        if decision["verdict"] == "pass" and (decision.get("reasons") != [] or
                type(decision.get("paired")) is not int or decision["paired"] < 1):
            raise Refused("no_gate_decision")
        body = json.dumps(envelope, sort_keys=True, allow_nan=False)
        key = digest(envelope)
        self.db.execute("INSERT OR IGNORE INTO switch_decision VALUES (?,?)", (key, body))
        return key

    def switch(self, decision_id, policy_digest, run_id, candidate, actor, expected_revision):
        def move():
            row = self.db.execute("SELECT body FROM switch_decision WHERE id=?", (decision_id,)).fetchone()
            if row is None:
                raise Refused("no_gate_decision")
            saved = json.loads(row[0])
            if saved["policy_digest"] != policy_digest:
                raise Refused("foreign_policy")
            if (saved["run_id"], saved["candidate"]) != (run_id, candidate):
                raise Refused("foreign_run")
            require_current_switch_interval(saved["decision"])
            if saved["decision"]["verdict"] != "pass":
                raise Refused(saved["decision"]["verdict"])
            if type(expected_revision) is not int or expected_revision < 0:
                raise Refused("revision_conflict")
            if self.db.execute("SELECT 1 FROM pointer WHERE kind='switch' AND evaluation_id=?", (decision_id,)).fetchone():
                raise Refused("already_promoted")
            return self._move("fixture-default-model", expected_revision, policy_digest, decision_id, actor, "switch")

        return self._audited(actor, decision_id, move)

    def switch_pointer(self):
        row = self.db.execute("SELECT p.revision,p.policy_digest,p.evaluation_id,d.body FROM pointer p "
                              "LEFT JOIN switch_decision d ON p.evaluation_id=d.id "
                              "WHERE p.target='fixture-default-model' ORDER BY p.revision DESC LIMIT 1").fetchone()
        if row is None:
            return {"revision": 0, "policy_digest": "reference", "candidate": None, "decision_id": None}
        return {"revision": row[0], "policy_digest": row[1], "decision_id": row[2],
                "candidate": json.loads(row[3])["candidate"] if row[3] else None}

    def history(self, target):
        return [dict(zip(("revision", "policy_digest", "evaluation_id", "actor", "kind", "at"), row))
                for row in self.db.execute(
                    "SELECT revision, policy_digest, evaluation_id, actor, kind, at FROM pointer "
                    "WHERE target = ? ORDER BY revision", (target,))]

    def refusals(self):
        return [r for (r,) in self.db.execute("SELECT reason FROM refusal ORDER BY rowid")]
