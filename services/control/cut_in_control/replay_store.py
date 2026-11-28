"""Project-scoped, append-only v1 replay lineage. Callers select an authorized project database."""

import json
import sqlite3
import uuid
from contextlib import contextmanager

from pydantic import TypeAdapter

from .canonical import canonical_digest, canonical_json
from .event_refs import EventRef, check_page
from .replay_contracts import Attempt, ClosedRecord, Digest, DraftCheckpoint, PatchVariant, Ref, Report


class Conflict(ValueError):
    """A request would change an immutable identity or reference incompatible evidence."""


RECORD_IDS = {Attempt: "attempt_id", DraftCheckpoint: "checkpoint_id",
              PatchVariant: "variant_digest", Report: "report_digest"}
REF = TypeAdapter(Ref, config=ClosedRecord.model_config)
DIGEST = TypeAdapter(Digest, config=ClosedRecord.model_config)


class ReplayStore:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=15)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS replay_run (
                run_id TEXT PRIMARY KEY, actor TEXT NOT NULL, request_key TEXT NOT NULL,
                input_digest TEXT NOT NULL, UNIQUE(actor, request_key));
            CREATE TABLE IF NOT EXISTS replay_event (
                cursor INTEGER PRIMARY KEY, run_id TEXT NOT NULL REFERENCES replay_run,
                kind TEXT NOT NULL, ref TEXT NOT NULL, digest TEXT NOT NULL, body BLOB NOT NULL,
                UNIQUE(run_id, kind, ref, digest));
            CREATE INDEX IF NOT EXISTS replay_cursor ON replay_event(run_id, cursor);
            CREATE INDEX IF NOT EXISTS replay_identity ON replay_event(run_id, kind, ref, cursor);
        """)

    def close(self):
        self.db.close()

    @contextmanager
    def _write(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def submit(self, actor, request_key, input_digest):
        """Retrying the same authenticated request returns the original run ID."""
        REF.validate_python(actor)
        REF.validate_python(request_key)
        DIGEST.validate_python(input_digest)
        with self._write():
            row = self.db.execute("SELECT run_id, input_digest FROM replay_run WHERE actor=? AND request_key=?",
                                  (actor, request_key)).fetchone()
            if row is not None:
                if row["input_digest"] != input_digest:
                    raise Conflict("request_key_reused")
                return row["run_id"]
            run_id = f"run_{uuid.uuid4().hex}"
            self.db.execute("INSERT INTO replay_run VALUES (?, ?, ?, ?)", (run_id, actor, request_key, input_digest))
            return run_id

    def _latest(self, run_id, kind, ref):
        return self.db.execute(
            "SELECT cursor, body FROM replay_event WHERE run_id=? AND kind=? AND ref=? ORDER BY cursor DESC LIMIT 1",
            (run_id, kind.__name__, ref)).fetchone()

    def read(self, run_id, kind, ref):
        if kind not in RECORD_IDS:
            raise ValueError("unsupported_record")
        row = self._latest(run_id, kind, ref)
        if row is None:
            raise KeyError((kind.__name__, ref))
        return kind.model_validate_json(row["body"])

    def _validate_links(self, run_id, record):
        if isinstance(record, Attempt):
            if record.run_id != run_id:
                raise Conflict("wrong_run")
            if record.arm != "baseline":
                checkpoint = self.read(run_id, DraftCheckpoint, record.checkpoint_id)
                variant = self.read(run_id, PatchVariant, record.starting_variant_digest)
                if checkpoint.task_digest != record.task_digest or variant.identity.checkpoint_id != checkpoint.checkpoint_id:
                    raise Conflict("wrong_start")
        elif isinstance(record, DraftCheckpoint):
            draft = self.read(run_id, Attempt, record.cheap_attempt_id)
            if draft.task_digest != record.task_digest or draft.arm != "baseline":
                raise Conflict("wrong_draft")
        elif isinstance(record, PatchVariant):
            checkpoint = self.read(run_id, DraftCheckpoint, record.identity.checkpoint_id)
            if record.identity.base_digest != checkpoint.base_digest:
                raise Conflict("wrong_base")
        elif isinstance(record, Report):
            for attempt_id in record.attempt_refs:
                self.read(run_id, Attempt, attempt_id)

    def append(self, run_id, record):
        """Append a validated snapshot and return its immutable event cursor."""
        kind = type(record)
        if kind not in RECORD_IDS:
            raise ValueError("unsupported_record")
        # Revalidate caller-owned objects, including nested lists that may have changed.
        record = kind.model_validate(record.model_dump(mode="json"))
        body = record.model_dump(mode="json")
        ref = getattr(record, RECORD_IDS[kind])
        digest = canonical_digest(body)
        with self._write():
            prior = self.db.execute("SELECT cursor FROM replay_event WHERE run_id=? AND kind=? AND ref=? AND digest=?",
                                    (run_id, kind.__name__, ref, digest)).fetchone()
            if prior is not None:
                return prior["cursor"]
            self._validate_links(run_id, record)
            previous = self._latest(run_id, kind, ref)
            if previous:
                if kind is not Attempt:
                    raise Conflict("immutable_record")
                old = json.loads(previous["body"])
                dynamic = {"result", "observed_model", "trace_refs"}
                if any(old[k] != body[k] for k in old.keys() - dynamic):
                    raise Conflict("attempt_inputs_changed")
                transitions = {"queued": {"running", "terminal"}, "running": {"terminal"}, "terminal": set()}
                if body["result"]["status"] not in transitions[old["result"]["status"]]:
                    raise Conflict("invalid_attempt_transition")
                if (old["observed_model"] is not None and old["observed_model"] != body["observed_model"]
                        or not set(old["trace_refs"]) <= set(body["trace_refs"])):
                    raise Conflict("attempt_evidence_changed")
            return self.db.execute("INSERT INTO replay_event(run_id,kind,ref,digest,body) VALUES (?,?,?,?,?)",
                                   (run_id, kind.__name__, ref, digest, canonical_json(body))).lastrowid

    def events(self, run_id, after=0, limit=100) -> list[EventRef]:
        """Exclusive stable cursor. Only identity, type and digest cross this boundary."""
        check_page(after, limit)
        return [EventRef(cursor=row["cursor"], kind=row["kind"], ref=row["ref"], digest=row["digest"])
                for row in self.db.execute(
            "SELECT cursor,kind,ref,digest FROM replay_event WHERE run_id=? AND cursor>? ORDER BY cursor LIMIT ?",
            (run_id, after, limit))]

    def read_at(self, run_id, cursor):
        row = self.db.execute("SELECT kind,body FROM replay_event WHERE run_id=? AND cursor=?",
                              (run_id, cursor)).fetchone()
        if row is None:
            raise KeyError(cursor)
        kind = next(kind for kind in RECORD_IDS if kind.__name__ == row["kind"])
        return kind.model_validate_json(row["body"])

