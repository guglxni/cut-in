from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import pytest

from cut_in_control.replay_contracts import Attempt, DraftCheckpoint, PatchVariant, Report
from cut_in_control.replay_store import Conflict, ReplayStore


RECORDS = json.loads((Path(__file__).resolve().parents[3] / "contracts/examples/replay-v1.json").read_text())["records"]
INPUT = RECORDS["Attempt"]["task_digest"]


def baseline(run):
    return Attempt.model_validate({**RECORDS["Attempt"], "run_id": run, "attempt_id": "attempt-cheap",
                                  "arm": "baseline", "checkpoint_id": None, "starting_variant_digest": None,
                                  "result": {"status": "queued"}})


def test_lineage_is_scoped_and_events_are_redacted(tmp_path):
    with closing(ReplayStore(tmp_path / "project.db")) as store:
        run = store.submit("alice", "request", INPUT)
        other = store.submit("bob", "request", INPUT)
        draft = baseline(run)
        c1 = store.append(run, draft)
        checkpoint = DraftCheckpoint.model_validate(RECORDS["DraftCheckpoint"])
        with pytest.raises(KeyError):
            store.append(other, checkpoint)
        c2 = store.append(run, checkpoint)
        variant = PatchVariant.model_validate(RECORDS["PatchVariant"])
        store.append(run, variant)
        continuation = Attempt.model_validate({**RECORDS["Attempt"], "run_id": run,
            "arm": "selected", "checkpoint_id": checkpoint.checkpoint_id, "starting_variant_digest": variant.variant_digest})
        store.append(run, continuation)
        report = Report.model_validate({**RECORDS["Report"], "attempt_refs": [continuation.attempt_id]})
        store.append(run, report)
        assert store.read(run, Report, report.report_digest) == report
        assert [e["cursor"] for e in store.events(run, after=c1, limit=1)] == [c2]
        assert len(store.events(run)) == 5
        assert set(store.events(run)[0]) == {"cursor", "ref", "kind", "digest"}
        assert store.events(other) == []
        with pytest.raises(Conflict, match="immutable_record"):
            store.append(run, report.model_copy(update={"runner_version": "different"}))


def test_retries_reopen_and_competition(tmp_path):
    path = tmp_path / "project.db"
    with closing(ReplayStore(path)) as store:
        run = store.submit("alice", "req", INPUT)
    def retry(_):
        with closing(ReplayStore(path)) as store:
            assert store.submit("alice", "req", INPUT) == run
            return store.append(run, baseline(run))
    with ThreadPoolExecutor(max_workers=6) as pool:
        assert len(set(pool.map(retry, range(16)))) == 1
    with closing(ReplayStore(path)) as store:
        with pytest.raises(Conflict, match="request_key_reused"):
            store.submit("alice", "req", "sha256:" + "0"*64)
        draft = baseline(run)
        before = store.events(run)
        store.db.execute("CREATE TRIGGER interrupt BEFORE INSERT ON replay_event BEGIN SELECT RAISE(ABORT,'interrupted'); END")
        running = Attempt.model_validate({**draft.model_dump(), "result": {"status": "running"}})
        with pytest.raises(sqlite3.IntegrityError, match="interrupted"):
            store.append(run, running)
        assert store.events(run) == before
        store.db.execute("DROP TRIGGER interrupt")
        cursor = store.append(run, running)
        assert cursor > before[0]["cursor"]
        assert store.append(run, draft) == before[0]["cursor"]
        assert store.read(run, Attempt, draft.attempt_id).result.status == "running"
        assert store.read_at(run, before[0]["cursor"]) == draft
        with pytest.raises(Conflict, match="attempt_inputs_changed"):
            store.append(run, running.model_copy(update={"model_config_id": "other"}))

