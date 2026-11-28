"""Compare two intake methods on one frozen source pool (CI-20).

A method result is {source_id: {linked, screened, qualified, probe_eligible, ambiguous}} (booleans)
produced twice from the same pool. Every newly gained stage needs an independent audit before it
counts as an improvement. Hidden outcomes may not be inputs.
"""

import argparse
import json

from services.common import digest, git
from services.control.admission import classify

STAGES = ("linked", "screened", "qualified", "probe_eligible")
ALLOWED = {*STAGES, "ambiguous", "reasons"}


class Refused(Exception):
    pass


def method(name, pool, run):
    """`run(source_id)` is called twice per source; disagreement is recorded, not averaged."""
    pool = tuple(pool)
    if len(set(pool)) != len(pool):
        raise Refused("duplicate_pool_source")
    results, unstable = {}, []
    for source in pool:
        first, second = run(source), run(source)
        for row in (first, second):
            if not isinstance(row, dict) or set(row) - ALLOWED:
                raise Refused("unexpected_inputs")
            if any(type(row[key]) is not bool for key in row.keys() & (ALLOWED - {"reasons"})):
                raise Refused("invalid_stage_measurement")
        if first != second:
            unstable.append(source)
            first = {"ambiguous": True, "reasons": ["unstable"]}
        results[source] = first
    return {"name": name, "pool_digest": digest(sorted(pool)), "results": results,
            "unstable": unstable}


def funnel(result):
    rows = result["results"].values()
    return {"scanned": len(rows), **{s: sum(bool(r.get(s)) for r in rows) for s in STAGES},
            "ambiguous": sum(bool(r.get("ambiguous")) for r in rows)}


def compare(baseline, adjusted, audits=(), authors=()):
    """`audits`: {source_id, stage, auditor, verdict: valid|false_positive, rights_checked,
    hidden_overlap_checked}. `authors` made the change and cannot audit it."""
    if baseline["pool_digest"] != adjusted["pool_digest"]:
        raise Refused("different_pools")
    by_key = {}
    for audit in audits:
        if (not authors or not audit.get("auditor") or audit["auditor"] in authors
                or audit.get("rights_checked") is not True or audit.get("hidden_overlap_checked") is not True
                or audit.get("verdict") not in ("valid", "false_positive")):
            continue
        by_key.setdefault((audit["source_id"], audit["stage"]), set()).add(audit["verdict"])
    stages = {}
    for stage in STAGES:
        before = {s for s, r in baseline["results"].items() if r.get(stage)}
        after = {s for s, r in adjusted["results"].items() if r.get(stage)}
        gained, lost = sorted(after - before), sorted(before - after)
        reviews = [by_key.get((source, stage), set()) for source in gained]
        verdicts = [next(iter(review)) for review in reviews if len(review) == 1]
        valid = verdicts.count("valid")
        stages[stage] = {
            "before": len(before), "after": len(after), "gained": gained, "lost": lost,
            "conflicting_audits": sum(len(review) > 1 for review in reviews),
            "audited": len(verdicts), "audited_valid": valid,
            "false_positives": verdicts.count("false_positive"),
            "precision_of_gains": valid / len(verdicts) if verdicts else None,
            "improvement_established": bool(gained) and not lost and valid == len(gained),
        }
    return {"pool_digest": baseline["pool_digest"], "methods": [baseline["name"], adjusted["name"]],
            "baseline": funnel(baseline), "adjusted": funnel(adjusted), "stages": stages,
            "unstable": sorted(set(baseline["unstable"]) | set(adjusted["unstable"]))}


def merged_pr_experiment(repo, revision, limit):
    """Change under test: screen a merged pull request as its first-parent diff, where the
    baseline rejects every merge commit. Same mainline pool for both."""
    pool = git(repo, "rev-list", "--first-parent", f"--max-count={limit}", revision).decode().split()
    candidates = {sha: classify(repo, sha) for sha in pool}
    merges = {sha for sha in pool
              if len(git(repo, "rev-list", "--parents", "-n", "1", sha).split()) > 2}

    def adjusted(sha):
        return {"linked": True, "screened": not candidates[sha]["reasons"]}

    def baseline(sha):
        return {"linked": True, "screened": not candidates[sha]["reasons"] and sha not in merges}

    return compare(method("reject-merges", pool, baseline),
                   method("first-parent-diff", pool, adjusted))


def main(argv=None):
    parser = argparse.ArgumentParser(description=merged_pr_experiment.__doc__)
    parser.add_argument("repo")
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--limit", type=int, default=300)
    args = parser.parse_args(argv)
    print(json.dumps(merged_pr_experiment(args.repo, args.revision, args.limit), indent=2))


if __name__ == "__main__":
    main()
