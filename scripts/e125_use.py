"""E125 step 3 (use test): E123's via-spot misses on the HELD-OUT (val) authors' boards only, run with different via-spot choosers.

Miss = a connection the finisher's candidate search leaves without a path (E122 window setup, first 14 per board), whose
designer path replays legal ('pass' / 'grid snap') and whose first dropped check in e123_walk is 'via site not offered'.
Arms (same local candidate search as e123_plain.cand, only the via-spot chooser differs):
  plain    top 40 by the pad-line rule (G.candidates; the finisher's default)
  every    every free spot + box x2 (e123_plain 'both')
  learned  top 40 (two-via plans: top 8 per pad) from the trained ranker; runs only with --learned and when
           runs/builder/e125/viaspot.pt and train.json exist
Per arm and miss: found, search pops, seconds, and the window's partial score after committing its best candidate
(Episode.score -> tools/autopsy.py live score) against the score without it ('none').
usage: uv run python scripts/e125_use.py run [workers=24] [cap_s=420] [--learned]   |   agg  (runs/builder/e125/use_plain.json, use_learned.json)
"""
import json
import os
import re
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
import e123_miss as M  # noqa: E402  (patches G.heapq with a pop counter)
import e123_walk as W  # noqa: E402
import e123_plain as P  # noqa: E402
import e122_gate as X  # noqa: E402
from router.learn.restore import env as E  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

OUT = Path("runs/builder/e125")
SPL = json.load(open("runs/builder/e076/splits.json"))
LEARNED = "--learned" in sys.argv
_NET = {}


# ------------------------------------------------------------------ choosers: (F, k, p, q, band, limit, near) -> [(score, x, y)]
def plain_chooser(F, k, p, q, band, limit, near=None):
    return _ORIG(F, k, p, q, band, limit, near=near)


_ORIG = G.candidates


def learned_chooser(ep, c):
    """Return a chooser scoring the box's free cells with the trained net (cached per connection)."""
    import torch
    from router.learn.viaspot import data as D, train as T
    if "net" not in _NET:
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        net = T.Net().to(dev)
        net.load_state_dict(torch.load(OUT / "viaspot.pt", map_location=dev))
        net.eval()
        _NET.update(net=net, dev=dev)
    net, dev = _NET["net"], _NET["dev"]
    F, g = ep.F, ep.F.g

    def chooser(F_, k, p, q, band, limit, near=None):
        win, gy, gx, X_, Y_, _ = D.box_cells(F_, k, p, q, band)
        if near is not None:
            s = np.hypot(X_ - near[0][0], Y_ - near[0][1]) <= near[1]
            gy, gx, X_, Y_ = gy[s], gx[s], X_[s], Y_[s]
        if len(X_) == 0:
            return []
        arr, oy, ox = D.crop(F_, k, win)
        m = {"pitch": g.g, "gx0": float(g.x0), "gy0": float(g.y0), "origin": [oy, ox], "a": list(c.a), "b": list(c.b),
             "la": D.bits(c.la), "lb": D.bits(c.lb), "nl": F_.nl}
        cells = np.stack([gy - oy, gx - ox], 1).astype(np.int16)
        f = T.feats(m, cells)
        padt = T.prep(arr, dev)
        sc = []
        with torch.no_grad():
            for s in range(0, len(cells), 4096):
                cc = torch.from_numpy(cells[s:s + 4096].astype(np.int64)).to(dev)
                sc.append(net(T.patches(padt, cc), torch.from_numpy(f[s:s + 4096]).to(dev)).cpu().numpy())
        sc = -np.concatenate(sc)
        o = np.argsort(sc)
        out, seen = [], set()
        for i in o:
            key = (int(X_[i] / 0.25), int(Y_[i] / 0.25))
            if key in seen:
                continue
            seen.add(key)
            out.append((float(sc[i]), float(X_[i]), float(Y_[i])))
            if len(out) >= limit:
                break
        return out
    return chooser


def run_arm(ep, c, arm):
    M._HQ.n = 0
    t = time.time()
    if arm == "plain":
        cs = P.cand(ep, c, False, 1.0)
    elif arm == "every":
        cs = P.cand(ep, c, True, 2.0)
    else:
        G.candidates = learned_chooser(ep, c)
        try:
            cs = P.cand(ep, c, False, 1.0)
        finally:
            G.candidates = _ORIG
    r = {"found": bool(cs), "pops": M._HQ.n, "s": round(time.time() - t, 3)}
    if cs:
        snap = ep.snapshot()
        ep.commit(c, cs[0])
        r["score"], op = ep.score("arm")
        r["opens"] = op if isinstance(op, int) else len(op)
        ep.restore(snap)
    return r


def arms():
    return ["plain", "every"] + (["learned"] if LEARNED else [])


def work(args):
    bid, cap = args
    t0 = time.time()
    res = {"board": bid, "author": SPL["author_of"].get(bid), "rows": [], "misses": 0}
    try:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            ep = E.Episode(bid, td, window=20.0)
            if len(ep.conns) < 4:
                res["skip"] = "few conns"
                return res
            n = 0
            for c in ep.conns:
                if time.time() - t0 > cap:
                    res["cut"] = True
                    break
                cs = ep.candidates(c)
                if cs:
                    ep.commit(c, cs[0])
                    continue
                if n >= X.MAXREPLAY:
                    continue
                n += 1
                path = X.designer_path(ep.design_b, c.k, c.a, c.b, None)
                if not path:
                    continue
                w = max([q[4] for q in path if q[0] == "seg"] or [ep.w])
                kind = X.replay(ep, c, path, X.make_grids(ep, w))
                if kind not in ("pass", "grid snap"):
                    continue
                first, _ = W.walk(ep, c, path)
                if first != "via site not offered":
                    continue
                res["misses"] += 1
                seq, vias = M.layer_seq(path)
                row = {"kind": kind, "first": first, "dvias": len(vias), "len": round(c.len, 2)}
                sc0, op0 = ep.score("none")
                row["none"] = {"score": sc0, "opens": op0 if isinstance(op0, int) else len(op0)}
                row["arms"] = {a: run_arm(ep, c, a) for a in arms()}
                res["rows"].append(row)
    except Exception as e:  # noqa: BLE001
        import traceback
        res["error"] = repr(e)[:300] + traceback.format_exc()[-300:]
    res["seconds"] = round(time.time() - t0, 1)
    d = OUT / ("use_learned_boards" if LEARNED else "use_boards")
    d.mkdir(parents=True, exist_ok=True)
    (d / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def val_boards():
    from router.learn.viaspot import data as D
    v = set(SPL["val"])
    return [b for b in D.board_list() if b in v]


def run():
    a = [x for x in sys.argv[2:] if not x.startswith("--")]
    wk = int(a[0]) if a else 24
    cap = float(a[1]) if len(a) > 1 else 420.0
    bs = val_boards()
    print(len(bs), "val boards", flush=True)
    kw = {} if LEARNED else {"maxtasksperchild": 1}
    with Pool(wk, **kw) as pool:
        for r in pool.imap_unordered(work, [(b, cap) for b in bs]):
            print(r["board"][:40], r["misses"], r.get("error", "")[:100], r.get("seconds"), flush=True)


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def agg():
    d = OUT / ("use_learned_boards" if LEARNED else "use_boards")
    rows, boards = [], 0
    for p in sorted(d.glob("*.json")):
        w = json.load(open(p))
        boards += 1
        rows += [dict(r, board=w["board"], author=w["author"]) for r in w.get("rows", [])]
    out = {"val_boards_run": boards, "misses": len(rows), "authors": len({r["author"] for r in rows}),
           "train_boards_in_set": sum(1 for r in rows if r["board"] in set(SPL["train"]))}
    base = [r["none"]["score"] for r in rows]
    out["score_none_mean"] = round(sum(base) / max(1, len(base)), 4)
    for a in rows[0]["arms"] if rows else []:
        f = [r["arms"][a] for r in rows]
        gain = [x["score"] - r["none"]["score"] for x, r in zip(f, rows) if x["found"]]
        out[a] = {"found": sum(1 for x in f if x["found"]), "median_pops": med([x["pops"] for x in f]),
                  "total_pops": sum(x["pops"] for x in f), "median_s": med([x["s"] for x in f]),
                  "mean_score_gain_when_found": round(sum(gain) / max(1, len(gain)), 5)}
        out[a]["opens_closed_total"] = sum(r["none"]["opens"] - x["opens"] for x, r in zip(f, rows) if x["found"])
        out[a]["mean_partial_score"] = round(sum((x["score"] if x["found"] else r["none"]["score"]) for x, r in zip(f, rows)) / max(1, len(rows)), 4)
    if rows and "plain" in rows[0]["arms"]:
        out["pops_ratio_every_vs_plain"] = round(sum(r["arms"]["every"]["pops"] for r in rows) / max(1, sum(r["arms"]["plain"]["pops"] for r in rows)), 2)
    json.dump(out, open(OUT / ("use_learned.json" if LEARNED else "use_plain.json"), "w"), indent=1)
    print(json.dumps(out)[:1800])


if __name__ == "__main__":
    (agg if sys.argv[1:2] == ["agg"] else run)()
