"""Summarize anonymized slide votes without substituting means for missing scores."""
import argparse
from decimal import Decimal
from pathlib import Path
import json
import re


def _read(path):
    def distinct(pairs):
        obj = {}
        for k, value in pairs:
            if k in obj:
                raise ValueError(f"Repeated field: {k}")
            obj[k] = value
        return obj
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=distinct)


def _score(n):
    if isinstance(n, bool) or not isinstance(n, (float, int)) or not 0 <= n <= 10:
        raise ValueError("Require finite numeric scores in [0,10]")
    return Decimal(str(n))


def summarize(cases, votes, target, dimensions):
    """cases maps case IDs to blind_read_probe mapping lists. votes maps reviewer IDs to ballots."""
    if not cases or not votes or not dimensions or len(set(dimensions)) != len(dimensions):
        raise ValueError("Require cases, voters and unique dimensions")
    goal = _score(target)
    if any(set(v) != set(cases) for v in votes.values()):
        raise ValueError("Every voter must cover exactly the requested cases")
    output = {}
    for key, roster in cases.items():
        labels = {e["label"]: e["candidate_id"] for e in roster}
        if (len(roster) < 2 or len(labels) != len(roster) or len(set(labels.values())) != len(roster)
            or any(not isinstance(x, str) or not x.strip() for x in [*labels, *labels.values()])):
            raise ValueError(f"{key}: require two or more distinct labels and candidate IDs")
        hashes = [e["sha256"] for e in roster]
        if len(set(hashes)) != len(hashes) or any(not re.fullmatch("[a-f0-9]{64}", h) for h in hashes):
            raise ValueError(f"{key}: invalid or repeated render hashes")
        rows = [v[key] for v in votes.values()]
        if any(set(row["items"]) != set(labels) or row["pick"] not in labels for row in rows):
            raise ValueError(f"{key}: invalid pick or missing candidate")
        stats = {}
        count = len(rows)
        for e in roster:
            k = e["label"]
            raw = [row["items"][k] for row in rows]
            if any(len(item["scores"]) != len(dimensions) for item in raw):
                raise ValueError(f"{key}/{k}: wrong score count")
            totals = [sum(_score(item["scores"][j]) for item in raw) for j in range(len(dimensions))]
            art = sum(_score(item["art"]) for item in raw)
            misses = [name for name, total in zip(dimensions, totals) if total < count * goal]
            stats[k] = dict(candidate=e["candidate_id"], sha256=e["sha256"],
                art=float(art/count), scores=[float(x/count) for x in totals],
                mean=float(sum(totals)/(count*len(totals))), votes=sum(row["pick"] == k for row in rows),
                missed=misses, art_pass=art >= count * goal, passed=not misses and art >= count * goal)
        top = max(c["votes"] for c in stats.values())
        output[key] = dict(items=stats, most_picked=[k for k,c in stats.items() if c["votes"]==top])
    return dict(dimensions=dimensions, target=target, reviewers=len(votes), cases=output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("protocol", help="JSON with dimensions, target and cases")
    p.add_argument("ballots", nargs="+", help="One JSON file per independent reviewer")
    a = p.parse_args()
    reviewers = {Path(f).stem:_read(f) for f in a.ballots}
    if len(reviewers) != len(a.ballots) or len({Path(f).resolve() for f in a.ballots})!=len(a.ballots):
        p.error("Use a distinct file and name per reviewer")
    print(json.dumps(summarize(votes=reviewers, **_read(a.protocol)), ensure_ascii=False, indent=2))
