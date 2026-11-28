"""Sandbox booking/notification tools with one guarded commit path (CI-04).

One SQLite file per attempt. Nothing here sends a real message: notifications stop in `outbox`.
`actor` and `approver` must come from the server's authenticated session, never from a model or browser.
"""

import hashlib
import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from services.control.cut_in_control.event_refs import EventRef, check_page

SCHEMA_VERSION = 1

# shortcut: schema lives here until CI-02/CI-03 land shared contracts and migrations.
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
  one INTEGER PRIMARY KEY CHECK (one = 1), schema_version INTEGER NOT NULL,
  run_id TEXT NOT NULL, attempt_id TEXT NOT NULL, actor TEXT NOT NULL, approver TEXT NOT NULL,
  intent_revision INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS booking (id TEXT PRIMARY KEY, room TEXT NOT NULL, revision INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS proposal (
  id TEXT PRIMARY KEY, body TEXT NOT NULL, digest TEXT NOT NULL,
  approved_until REAL, state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS action (
  id TEXT PRIMARY KEY, idempotency_key TEXT NOT NULL UNIQUE, proposal_id TEXT NOT NULL UNIQUE,
  compensates TEXT UNIQUE, receipt TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS outbox (
  booking_id TEXT NOT NULL, recipient TEXT NOT NULL, booking_revision INTEGER NOT NULL,
  room TEXT NOT NULL, action_id TEXT NOT NULL,
  UNIQUE (booking_id, recipient, booking_revision));
CREATE TABLE IF NOT EXISTS source_event (id TEXT PRIMARY KEY, utterance_ref TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS event (sequence INTEGER PRIMARY KEY, body TEXT NOT NULL);
"""


class Rejected(Exception):
    """A refused request. `reason` is a stable code; no business state changed."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class Fixture:
    def __init__(self, path, run_id, attempt_id, actor, approver, bookings=None, clock=time.time):
        """Open or create one attempt's fixture. `bookings` ({id: room}) seeds a new file only."""
        if actor == approver:
            raise Rejected("approver_not_independent")
        self.run_id, self.attempt_id, self.clock = run_id, attempt_id, clock
        self.db = sqlite3.connect(path, timeout=10, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript(SCHEMA)
        identity = (SCHEMA_VERSION, run_id, attempt_id, actor, approver)
        with self._tx():
            row = self.db.execute(
                "SELECT schema_version, run_id, attempt_id, actor, approver FROM meta").fetchone()
            if row is None:
                self.db.execute("INSERT INTO meta VALUES (1, ?, ?, ?, ?, ?, 1)", identity)
                self.db.executemany("INSERT INTO booking VALUES (?, ?, 1)", (bookings or {}).items())
            elif row != identity:
                raise Rejected("namespace_mismatch")
        self.actor, self.approver = actor, approver

    def close(self):
        self.db.close()

    @contextmanager
    def _tx(self):
        # IMMEDIATE takes the write lock before any check, so checks and writes cannot interleave.
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def _emit(self, type_, payload, action_id=None):
        sequence = self.db.execute("SELECT COALESCE(MAX(sequence), 0) + 1 FROM event").fetchone()[0]
        body = {
            "schema_version": SCHEMA_VERSION,
            "event_id": f"evt_{uuid.uuid4().hex}",
            "run_id": self.run_id,
            "attempt_id": self.attempt_id,
            "sequence": sequence,
            "type": type_,
            "occurred_at": datetime.fromtimestamp(self.clock(), timezone.utc).isoformat(),
            "source": "fixture-service",
            "correlation": {"action_id": action_id, "intent_revision": self.intent_revision()},
            "payload": payload,
        }
        self.db.execute("INSERT INTO event VALUES (?, ?)", (sequence, json.dumps(body)))

    @contextmanager
    def _audited(self, operation, proposal_id=None):
        """Transaction that records `action.denied` after rolling back a refused request."""
        try:
            with self._tx():
                yield
        except Rejected as refusal:
            with self._tx():
                self._emit("action.denied", {
                    "operation": operation, "proposal_id": proposal_id, "reason": refusal.reason})
            raise

    # Reads

    def intent_revision(self):
        return self.db.execute("SELECT intent_revision FROM meta").fetchone()[0]

    def booking(self, booking_id):
        row = self.db.execute(
            "SELECT room, revision FROM booking WHERE id = ?", (booking_id,)).fetchone()
        if row is None:
            raise Rejected("out_of_scope")
        return {"booking_id": booking_id, "room": row[0], "revision": row[1]}

    def outbox(self):
        cursor = self.db.execute("SELECT * FROM outbox ORDER BY rowid")
        names = [column[0] for column in cursor.description]
        return [dict(zip(names, row)) for row in cursor]

    def events(self, after=0):
        rows = self.db.execute(
            "SELECT body FROM event WHERE sequence > ? ORDER BY sequence", (after,))
        return [json.loads(body) for (body,) in rows]

    def event_refs(self, after=0, limit=100) -> list[EventRef]:
        """Public projection of this attempt's immutable private SQLite event bodies."""
        check_page(after, limit)
        rows = self.db.execute("SELECT sequence, body FROM event WHERE sequence > ? ORDER BY sequence LIMIT ?",
                               (after, limit))
        refs = []
        for cursor, body in rows:
            event = json.loads(body)
            refs.append(EventRef(cursor=cursor, kind=event["type"], ref=event["event_id"],
                                 digest="sha256:" + hashlib.sha256(body.encode()).hexdigest()))
        return refs

    # Intent

    def revise_intent(self, source_event_id, utterance_ref):
        """Apply a finalized correction once, superseding every pending proposal."""
        with self._tx():
            seen = self.db.execute(
                "SELECT utterance_ref FROM source_event WHERE id = ?", (source_event_id,)).fetchone()
            if seen:
                if seen[0] != utterance_ref:
                    raise Rejected("source_event_conflict")
                return self.intent_revision()
            self.db.execute(
                "INSERT INTO source_event VALUES (?, ?)", (source_event_id, utterance_ref))
            self.db.execute("UPDATE meta SET intent_revision = intent_revision + 1")
            self._emit("intent.updated", {
                "source_event_id": source_event_id, "utterance_ref": utterance_ref})
            pending = self.db.execute("SELECT id FROM proposal WHERE state = 'pending'").fetchall()
            for (proposal_id,) in pending:
                self.db.execute(
                    "UPDATE proposal SET state = 'superseded' WHERE id = ?", (proposal_id,))
                self._emit("intent.superseded", {"proposal_id": proposal_id})
            return self.intent_revision()

    # Proposals: no business state changes until commit.

    def propose_move(self, booking_id, room, ttl=300):
        with self._audited("propose_move"):
            if not isinstance(room, str) or not room.strip():
                raise Rejected("invalid_args")
            if room == self.booking(booking_id)["room"]:
                raise Rejected("no_change")
            return self._propose("move_booking", booking_id, {"room": room}, ttl)

    def propose_notification(self, booking_id, recipient, ttl=300):
        with self._audited("propose_notification"):
            if not isinstance(recipient, str) or not recipient.strip():
                raise Rejected("invalid_args")
            return self._propose("send_notification", booking_id, {"recipient": recipient}, ttl)

    def propose_compensation(self, action_id, ttl=300):
        """Propose restoring the room a committed move replaced. Needs its own approval."""
        with self._audited("propose_compensation"):
            row = self.db.execute(
                "SELECT receipt FROM action WHERE id = ?", (action_id,)).fetchone()
            original = json.loads(row[0]) if row else None
            if original is None or original["tool"] != "move_booking" or original["compensates"]:
                raise Rejected("not_compensable")
            if self.booking(original["booking_id"])["revision"] != original["resource_revision"]:
                raise Rejected("stale_resource")
            return self._propose("move_booking", original["booking_id"],
                                 {"room": original["previous_room"]}, ttl, compensates=action_id)

    def _propose(self, tool, booking_id, args, ttl, compensates=None):
        proposal = {
            "proposal_id": f"prop_{uuid.uuid4().hex}",
            "run_id": self.run_id,
            "attempt_id": self.attempt_id,
            "actor": self.actor,
            "tool": tool,
            "booking_id": booking_id,
            "args": args,
            "base_revision": self.booking(booking_id)["revision"],
            "intent_revision": self.intent_revision(),
            "expires_at": self.clock() + ttl,
            "compensates": compensates,
        }
        canonical = json.dumps(proposal, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode()).hexdigest()
        self.db.execute("INSERT INTO proposal VALUES (?, ?, ?, NULL, 'pending')",
                        (proposal["proposal_id"], canonical, digest))
        self._emit("action.proposed", {**proposal, "proposal_digest": digest})
        return {**proposal, "digest": digest}

    def _load(self, proposal_id):
        """Return a proposal that is still live against current intent and resource versions."""
        row = self.db.execute(
            "SELECT body, digest, approved_until, state FROM proposal WHERE id = ?",
            (proposal_id,)).fetchone()
        if row is None:
            raise Rejected("unknown_proposal")
        body, digest, approved_until, state = row
        proposal = json.loads(body)
        if state != "pending":
            raise Rejected(f"proposal_{state}")
        if proposal["intent_revision"] != self.intent_revision():
            raise Rejected("stale_intent")
        if self.clock() >= proposal["expires_at"]:
            raise Rejected("proposal_expired")
        if self.booking(proposal["booking_id"])["revision"] != proposal["base_revision"]:
            raise Rejected("stale_resource")
        return proposal, digest, approved_until

    def approve(self, proposal_id, digest, approver, ttl=300):
        """Bind the approver to the exact proposal digest they were shown."""
        with self._audited("approve", proposal_id):
            if approver != self.approver:
                raise Rejected("unauthorized_approver")
            proposal, stored_digest, _ = self._load(proposal_id)
            if digest != stored_digest:
                raise Rejected("digest_mismatch")
            until = min(self.clock() + ttl, proposal["expires_at"])
            self.db.execute(
                "UPDATE proposal SET approved_until = ? WHERE id = ?", (until, proposal_id))
            self._emit("approval.resolved", {
                "proposal_id": proposal_id, "proposal_digest": digest,
                "approver": approver, "approved_until": until})

    # Commit

    def commit(self, proposal_id, actor, idempotency_key):
        """Apply an approved proposal. A retry with the same key returns the original receipt."""
        with self._audited("commit", proposal_id):
            if actor != self.actor:
                raise Rejected("unauthorized_actor")
            if not idempotency_key:
                raise Rejected("invalid_args")
            done = self.db.execute(
                "SELECT proposal_id, receipt FROM action WHERE idempotency_key = ?",
                (idempotency_key,)).fetchone()
            if done:
                if done[0] != proposal_id:
                    raise Rejected("idempotency_conflict")
                return json.loads(done[1])

            proposal, digest, approved_until = self._load(proposal_id)
            if approved_until is None:
                raise Rejected("unapproved")
            if self.clock() >= approved_until:
                raise Rejected("approval_expired")

            booking = self.booking(proposal["booking_id"])
            receipt = {
                "action_id": f"act_{uuid.uuid4().hex}",
                "proposal_id": proposal_id,
                "proposal_digest": digest,
                "tool": proposal["tool"],
                "booking_id": proposal["booking_id"],
                "resource_revision": booking["revision"],
                "compensates": proposal["compensates"],
            }
            if proposal["tool"] == "move_booking":
                receipt["previous_room"] = booking["room"]
                receipt["room"] = proposal["args"]["room"]
                receipt["resource_revision"] += 1
                self.db.execute("UPDATE booking SET room = ?, revision = ? WHERE id = ?",
                                (receipt["room"], receipt["resource_revision"], booking["booking_id"]))
            else:
                receipt["recipient"] = proposal["args"]["recipient"]
                receipt["room"] = booking["room"]
                try:
                    self.db.execute(
                        "INSERT INTO outbox VALUES (?, ?, ?, ?, ?)",
                        (booking["booking_id"], receipt["recipient"], booking["revision"],
                         booking["room"], receipt["action_id"]))
                except sqlite3.IntegrityError:
                    raise Rejected("duplicate_notification") from None

            if proposal["compensates"]:
                # A queued notice about the undone state is not retracted; report it as unresolved.
                receipt["unresolved_effects"] = [
                    entry for entry in self.outbox()
                    if entry["booking_id"] == booking["booking_id"]
                    and entry["booking_revision"] == booking["revision"]]

            self.db.execute("INSERT INTO action VALUES (?, ?, ?, ?, ?)",
                            (receipt["action_id"], idempotency_key, proposal_id,
                             proposal["compensates"], json.dumps(receipt)))
            self.db.execute("UPDATE proposal SET state = 'committed' WHERE id = ?", (proposal_id,))
            self._emit("action.compensated" if proposal["compensates"] else "action.committed",
                       receipt, action_id=receipt["action_id"])
            return receipt
