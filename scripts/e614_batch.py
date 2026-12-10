"""E614 step 1 control batch: serial, one Freerouting at a time. Rows go to runs/e614/rows_<short>.jsonl (resumable).
uv run python scripts/e614_batch.py            (all 3 boards)   |   ... table   (writes step1.md/json)"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.argv += ["--keeppins", "--classban"]   # relay_net reads these flags from argv
import e614_relay as R  # noqa: E402

E, A = R.E, R.E.A
OUT = R.OUT
CAP = 20
import time  # noqa: E402
T_END = time.time() + 540   # foreground call limit: rerun to continue (rows are resumable)
JOB = 30
SHORT = {"P8000": "P8000_WDC", "srambo": "srambo_1", "tiny-8088": "tiny-8088"}


def bin_of(l):
    return "<10" if l < 10 else "10-30" if l < 30 else "30-60" if l < 60 else ">60"


def pick(name, routed):
    rb = A.parse_board(str(routed))
    cause = next(OUT.parent.glob(f"e612/cause_{name[:6]}*.json"), None)
    failed = {}
    if cause:
        for x in json.load(open(cause)):
            if not x.get("found"):
                failed[x["net"]] = max(failed.get(x["net"], 0), x["len"])
    stats = {}
    for ni, n in enumerate(rb["nets"]):
        if not n or A._is_power(n):
            continue
        pads = [p for p in rb["pads"] if p[7] == ni]
        vias = [v for v in rb["vias"] if v[4] == ni]
        ln = sum(math.dist((t[0], t[1]), (t[2], t[3])) for t in rb["tracks"] if t[6] == ni)
        legs = [lg for lg in E.legs_of(rb, ni) if lg["tracks"] and len(lg["pads"]) >= 2]
        stats[n] = {"vias": len(vias), "pads": len(pads), "len": round(ln, 1), "legs": len(legs)}
    f_nets = [n for n in failed if n in stats and stats[n]["vias"] == 0]
    excl = [n for n in failed if n not in f_nets]
    fill = sorted((n for n, s in stats.items() if s["vias"] == 0 and s["pads"] >= 2 and s["legs"] >= 1 and n not in failed),
                  key=lambda n: -stats[n]["len"])
    fill = fill[:max(0, CAP - len(f_nets))]
    return f_nets, fill, excl, failed, stats


def run_board(short):
    for name, r, i, d in E.boards():
        if short not in name:
            continue
        f_nets, fill, excl, failed, stats = pick(name, r)
        rows_p = OUT / f"rows_{short}.jsonl"
        done = {json.loads(l)["net"] for l in rows_p.open()} if rows_p.exists() else set()
        base_cache = None
        for row_kind, nets in (("failed41", f_nets), ("control", fill)):
            for n in nets:
                if n in done or time.time() > T_END:
                    continue
                w = OUT / "work" / (short + "_" + "".join(c if c.isalnum() else "_" for c in n))
                res = R.relay_net(r, i, n, w, JOB, base_cache)
                res.pop("rule_line", None)
                if base_cache is None:
                    pass
                res.update(kind=row_kind, stats=stats[n], failed_len=failed.get(n))
                with rows_p.open("a") as f:
                    f.write(json.dumps(res) + "\n")
        (OUT / f"sel_{short}.json").write_text(json.dumps({"failed_nets": f_nets, "excluded_with_vias": excl, "fill": fill}))


def table():
    L, js = [], {}
    for short in SHORT:
        p = OUT / f"rows_{short}.jsonl"
        if not p.exists():
            continue
        rows = [json.loads(l) for l in p.open()]
        js[short] = rows
    out = []
    ok = True
    for short, rows in js.items():
        def agg(rs):
            n = len(rs)
            fo = [r for r in rs if r.get("found")]
            nv = [r for r in fo if r["vias"]]
            dp = [r for r in fo if r.get("drc_pass") and not r["vias"]]
            return n, len(fo), len(dp), len(nv), sum(r["stats"]["legs"] for r in rs), sum(r["stats"]["legs"] for r in fo)
        n, fo, dp, nv, lt, lf = agg(rows)
        fr = [r for r in rows if r["kind"] == "failed41"]
        a = agg(fr) if fr else (0, 0, 0, 0, 0, 0)
        out.append((short, n, fo, dp, nv, lt, lf, a))
        if not (n and fo / n >= .8 and (fo and dp / fo >= .8)):
            ok = False
    return out, ok, js


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "table":
        print(table()[0])
    else:
        for s in SHORT:
            run_board(s)
