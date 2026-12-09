"""E612 control (offline, informational): E611 per-leg re-lay on legs that hold NO via. One leg at a time: strip it from
the stored v74 board, re-lay with the same maze (via_cost 1e6, width rounded up, hole clearance), DRC-gate, restore.
Usage: uv run python scripts/e612_legs.py [board-substring] -> runs/e612/<board>.json"""
from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e611_legs as E  # noqa: E402
from e611_legs import A, MF, last_pass, mst, strip_keys  # noqa: E402

OUT = E.ROOT / "runs/e612"
OUT.mkdir(exist_ok=True)
NMAX = 40
if "fine" in sys.argv[1:]:
    MF.FINE = True   # grid pitch = a quarter of (width + clearance)
SHRINK = float(next((a.split(":")[1] for a in sys.argv[1:] if a.startswith("shrink:")), os.environ.get("E612_SHRINK", "0")))


def run(name, routed, inp):
    t0 = time.time()
    rb = A.parse_board(str(routed))
    txt = Path(routed).read_text()
    nid = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
    legs = []
    for ni, n in enumerate(rb["nets"]):
        if not n or A._is_power(n):
            continue
        for lg in E.legs_of(rb, ni):
            if not lg["vias"] and lg["tracks"] and len(lg["pads"]) >= 2:
                legs.append((ni, lg))
    ntot = len(legs)
    step = max(1, ntot // NMAX)
    legs = legs[::step][:NMAX]  # spread over the board
    work = OUT / name
    work.mkdir(exist_ok=True)
    for ext in (".kicad_pro", ".kicad_dru"):
        for src in (routed, inp):
            if Path(src).with_suffix(ext).exists():
                for nm in ("base", "cand"):
                    (work / (nm + ext)).write_bytes(Path(src).with_suffix(ext).read_bytes())
                break
    before, _, bt0 = last_pass._score(routed, inp)
    row = {"board": name, "control_legs_total": ntot, "tried": 0, "found": 0, "drc_pass": 0, "blocked": {},
           "drc_fail": {}, "examples": []}
    for ni, lg in legs:
        n = rb["nets"][ni]
        row["tried"] += 1
        keys = {("t", t[0], t[1], t[2], t[3], rb["layers"][t[5]], nid[n]) for t in lg["tracks"]}
        stripped, rm = strip_keys(txt, keys)
        if not rm:
            row["blocked"]["strip failed"] = row["blocked"].get("strip failed", 0) + 1
            continue
        base = work / "base.kicad_pcb"
        base.write_text(stripped)
        F = MF.Finisher(base, inp)
        F.rules["clearance"] = F.rules["clearance"] - SHRINK   # E612 fix: grid gap = the gap the router lays at, less a cell fraction
        k = F.idx.get(n)
        ws = sorted(t[4] for t in rb["tracks"] if t[6] == ni)
        w = math.ceil(ws[len(ws) // 2] * 1000 - 1e-6) / 1000
        pads = lg["pads"]
        res_all, why = [], None
        for i, j in mst([(p[0], p[1]) for p in pads]):
            o = {"net": n, "a": (pads[i][0], pads[i][1]), "b": (pads[j][0], pads[j][1]), "width": w}
            try:
                r = F.lay(o, None, via_cost=1e6)
            except Exception:  # noqa: BLE001
                r = None
            if not r or r["vias"]:
                why = "no path either layer"
                break
            F.paint(k, r["w"], r["segs"], r["vias"])
            res_all.append(r)
        if why:
            row["blocked"][why] = row["blocked"].get(why, 0) + 1
            if len(row["examples"]) < 3:
                row["examples"].append({"net": n, "pads": [(p[0], p[1]) for p in pads], "tracks": len(lg["tracks"]),
                                        "w": w, "why": why})
            continue
        row["found"] += 1
        new = []
        for r in res_all:
            a, b = MF.lines_for(F, nid, n, r)
            new += a
        cfile = work / "cand.kicad_pcb"
        i = stripped.rstrip().rfind(")")
        cfile.write_text(stripped[:i].rstrip("\n") + "\n" + "".join(new) + ")\n")
        sc, _rep, bt = last_pass._score(cfile, inp)
        worse = [t for t, c in bt.items() if c > bt0.get(t, 0)]
        if sc[0] <= before[0] and sc[1] <= before[1] and sc[2] <= before[2] and not worse:
            row["drc_pass"] += 1
        else:
            for t in worse or ["opens/shorts"]:
                row["drc_fail"][t] = row["drc_fail"].get(t, 0) + 1
            if len(row["examples"]) < 3:
                row["examples"].append({"net": n, "w": w, "drc": worse, "score": list(sc), "before": list(before)})
    row["found_pct"] = round(100 * row["found"] / max(1, row["tried"]), 1)
    row["pass_pct_of_found"] = round(100 * row["drc_pass"] / max(1, row["found"]), 1)
    row["seconds"] = round(time.time() - t0)
    return row


def main():
    sel = [a for a in sys.argv[1:] if not a.startswith("shrink:") and a != "fine"]
    for name, r, i, d in E.boards():
        if not any(s in name for s in ("P8000", "tiny-8088", "srambo")) or (sel and not any(s in name for s in sel)):
            continue
        try:
            row = run(name, r, i)
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            row = {"board": name, "error": repr(e)[:200]}
        (OUT / (name + ("" if not SHRINK else "_shrink%g" % SHRINK) + ".json")).write_text(json.dumps(row, indent=1))
        print(json.dumps({k: row.get(k) for k in ("board", "tried", "found", "drc_pass", "blocked", "drc_fail", "error")}),
              flush=True)


if __name__ == "__main__":
    main()
