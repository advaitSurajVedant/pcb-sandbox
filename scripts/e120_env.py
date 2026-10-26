"""E120 step 1: remove-and-restore headroom on training-author designer boards.

usage: uv run python scripts/e120_env.py [boards=20] [decisions=6] [cap_s=900] [workers=16]
Writes runs/builder/e120/boards/<bid>.json per board and runs/builder/e120/env.json (the aggregate).
"""
import json
import os
import random
import re
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from router.learn.restore import env as E  # noqa: E402

OUT = Path("runs/builder/e120")
SPL = json.load(open("runs/builder/e076/splits.json"))


def pick_boards():
    seen, out = set(), []
    tr = list(SPL["train"])
    random.Random(7).shuffle(tr)
    for bid in tr:
        au = SPL["author_of"].get(bid)
        if au in seen or au in ("pslab", "p8000", "karabas-nano"):
            continue
        raw, unr = E.paths(bid)
        if not raw.exists() or not unr.exists():
            continue
        try:
            sz = raw.stat().st_size
        except OSError:
            continue
        if not (60_000 < sz < 900_000):
            continue
        seen.add(au)
        out.append(bid)
    return out


def work(args):
    bid, D, cap = args
    t0 = time.time()
    res = {"board": bid, "author": SPL["author_of"].get(bid)}
    try:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            ep = E.Episode(bid, td, ratio=0.10, seed=1)
            res.update(removed_nets=len(ep.removed), removed_conns=len(ep.conns), total=ep.total,
                       layers=ep.nl, width=ep.w, before=ep.before)
            if len(ep.conns) < 3:
                res["skip"] = "few conns"
                res["seconds"] = round(time.time() - t0, 1)
                return res
            deadline = t0 + cap
            decisions, picks, multi = [], 0, 0
            for i, c in enumerate(ep.conns):
                cs = ep.candidates(c)
                if not cs:
                    res.setdefault("unrestorable", []).append(i)
                    continue
                picks += 1
                if len(cs) >= 2:
                    multi += 1
                    if len(decisions) < D and time.time() < deadline:
                        snap = ep.snapshot()
                        scs = []
                        for j, cand in enumerate(cs):
                            ep.commit(c, cand)
                            n = ep.plain_rest(i + 1, deadline)
                            s, opens = ep.score("r")
                            scs.append({"score": s, "opens": opens, "cost": round(cand["cost"], 2), "how": cand["how"],
                                        "put_back": 1 + n + sum(1 for _ in range(0))})
                            ep.restore(snap)
                        decisions.append({"i": i, "conn_len": c.len, "n": len(cs), "cands": scs})
                ep.commit(c, cs[0])
            s, opens = ep.score("f")
            res.update(picks=picks, multi=multi, final_score=s, final_opens=opens, decisions=decisions,
                       restored=len(ep.tracks) > 0 and picks)
            hr = [d for d in decisions if max(x["score"] for x in d["cands"]) > d["cands"][0]["score"] + 1e-9]
            hr2 = [d for d in decisions if max((round(x["score"], 6), -x["opens"]) for x in d["cands"])
                   != (round(d["cands"][0]["score"], 6), -d["cands"][0]["opens"])]
            res["decisions_n"], res["headroom_n"], res["headroom_open_n"] = len(decisions), len(hr), len(hr2)
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:300]
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / "boards").mkdir(parents=True, exist_ok=True)
    (OUT / "boards" / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    D = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    cap = float(sys.argv[3]) if len(sys.argv) > 3 else 900.0
    wk = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    cand = pick_boards()[: n * 8]
    good = []
    with Pool(wk) as pool:
        for r in pool.imap_unordered(work, [(b, D, cap) for b in cand]):
            if r.get("decisions_n"):
                good.append(r)
            print(r["board"], r.get("removed_conns"), r.get("decisions_n"), r.get("headroom_n"), r.get("error") or r.get("skip") or "",
                  r.get("seconds"), flush=True)
            if len(good) >= n:
                pool.terminate()
                break
    json.dump(good, open(OUT / "env_raw.json", "w"), default=str)


if __name__ == "__main__":
    main()
