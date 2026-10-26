"""Aggregate runs/builder/e120/boards/*.json -> prints one JSON summary (details in env.json)."""
import json
from pathlib import Path

OUT = Path("runs/builder/e120")
rows = [json.load(open(p)) for p in sorted((OUT / "boards").glob("*.json"))]
ok = [r for r in rows if r.get("picks") is not None]
dec = [(r["board"], d) for r in ok for d in r["decisions"]]
hr = [x for x in dec if max(c["score"] for c in x[1]["cands"]) > x[1]["cands"][0]["score"] + 1e-9]
hr2 = [x for x in dec if max((round(c["score"], 6), -c["opens"]) for c in x[1]["cands"])
       != (round(x[1]["cands"][0]["score"], 6), -x[1]["cands"][0]["opens"])]
picks = sum(r["picks"] for r in ok)
multi = sum(r["multi"] for r in ok)
authors = {r["author"] for r in ok}
env = {
    "boards_run": len(rows), "boards_used": len(ok), "authors": len(authors),
    "removed_nets": sum(r["removed_nets"] for r in ok), "removed_conns": sum(r["removed_conns"] for r in ok),
    "board_connections": sum(r["total"] for r in ok),
    "picks": picks, "picks_with_choice": multi, "sampled_decisions": len(dec),
    "headroom_score_n": len(hr), "headroom_score_or_opens_n": len(hr2),
    "headroom_share_of_sampled": round(len(hr2) / max(1, len(dec)), 3),
    "headroom_share_of_all_picks": round(len(hr2) / max(1, picks), 3),
    "headroom_share_score_only_of_sampled": round(len(hr) / max(1, len(dec)), 3),
    "per_board": [{"board": r["board"], "author": r["author"], "removed_conns": r["removed_conns"], "total": r["total"],
                   "score_before": r["before"].get("score"), "opens_before": r["before"].get("connections", 0) - r["before"].get("done", 0),
                   "score_after": r["final_score"], "opens_after": r["final_opens"], "decisions": r["decisions_n"],
                   "headroom": r["headroom_open_n"]} for r in ok],
}
old = json.load(open(OUT / "env.json")) if (OUT / "env.json").exists() else {}
old.update(env)
json.dump(old, open(OUT / "env.json", "w"), indent=1)
print(json.dumps({k: v for k, v in env.items() if k != "per_board"}))
