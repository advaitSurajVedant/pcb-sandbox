"""E060: fixed split by board (written to split.json once) and counts.

usage: python3 -m router.learn.difficulty.stats
Held-out = boards whose sha1(name) % 4 == 0. Prints board and connection counts and the share that stays open.
"""
import hashlib
import json
from pathlib import Path

D = Path(__file__).resolve().parent


def load():
    return [json.loads(p.read_text()) for p in sorted((D / "tables").glob("*.json"))]


def opens_of(ts):
    return {t["board"]: sum(r["champ_open"] > 0 for r in t["rows"]) for t in ts}


def split_of(names, opens=None):
    sp = D / "split.json"
    if sp.exists():
        return json.loads(sp.read_text())
    # stratified by open count: boards sorted by (open connections in the champion's runs, hash), every 4th held out
    opens = opens or {}
    order = sorted(names, key=lambda n: (opens.get(n, 0), hashlib.sha1(n.encode()).hexdigest()))
    s = {"held_out": sorted(order[1::4])}
    s["train"] = [n for n in names if n not in s["held_out"]]
    sp.write_text(json.dumps(s, indent=1))
    return s


def main():
    ts = load()
    s = split_of([t["board"] for t in ts], opens_of(ts))
    out = {}
    for part in ("train", "held_out"):
        rows = [r for t in ts if t["board"] in s[part] for r in t["rows"]]
        n = len(rows)
        out[part] = {"boards": len(s[part]), "conns": n,
                     "open_in_champ": round(sum(r["champ_open"] > 0 for r in rows) / max(n, 1), 4),
                     "open_share_versions": round(sum(r["ver_open"] for r in rows) / max(sum(r["ver_n"] for r in rows), 1), 4)}
    print(json.dumps(out))


if __name__ == "__main__":
    main()
