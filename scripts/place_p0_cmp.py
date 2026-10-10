"""pcb-bqd (4): compare place_p0 board-frame (p0.board_frame.jsonl) and own-frame (p0.jsonl, ADR-0007) results."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
PL = R / "runs/builder/pl"


def load(n):
    return dict((r["board"], r["pass"]) for r in map(json.loads, open(PL / n)))


o, n = load("p0.board_frame.jsonl"), load("p0.jsonl")
ids = json.load(open(R / "data/manifests/place-v1.json"))["ids"]
print("changed", [(b, o.get(b), n[b]) for b in n if o.get(b) != n[b]])
print("pass old/new", sum(o.values()), sum(n.values()))
print("place-v1 ids failing new", [b for b in ids if not n.get(b)])
