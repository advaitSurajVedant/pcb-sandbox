"""pcb-xm8p: owner and stage of every open connection of v25's r1 routes on the 10 mid boards (no routing; grid A*).
usage: python3 scripts/owner_mid.py [board-substring ...] -> runs/builder/fr-keepout-mid/owner.tsv + summary.json"""
import collections
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

SRC = ROOT / "runs/eval/fr-keepout@v25-e9-r1/dev-v2-rs"
OUT = ROOT / "runs/builder/fr-keepout-mid"
MID = ["4_digit_hex_display", "Horticulture_Light_EQ", "NRC2016_usb_sio", "OpenHardwareExG", "P8000_WDC", "BalthazarKeyboard",
       "dropbot-front-panel", "mearm-base", "pwm-2420-lus", "srambo_1"]
EXT = (".kicad_pro", ".kicad_dru")
PY = "/usr/bin/python3"


def grid(src, dst, net, ua, ub, cap=40):
    p = subprocess.run([PY, str(fallback.GRIDROUTE), str(src), str(dst), net, ua, ub, "0.15", "0.15", "0.3", str(cap),
                        "grid-net-width"], capture_output=True, text=True, timeout=cap + 60)
    try:
        return json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
    except Exception:
        return {"ok": False}


def probe(board, pairs):
    p = subprocess.run([PY, str(ROOT / "scripts/stage_probe.py"), str(board), json.dumps(pairs)], capture_output=True, text=True)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return [{"conn": None, "stubA": None, "stubB": None}] * len(pairs)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sel = sys.argv[1:] or MID
    rows = []
    for d in sorted(SRC.iterdir()):
        if not any(m in d.name for m in sel):
            continue
        s0 = d / "s0"
        w = OUT / "work" / d.name
        w.mkdir(parents=True, exist_ok=True)
        routed = s0 / "routed.kicad_pcb"
        rep = drc.run(routed, severity_overrides=metrics.POLICY, return_report=True)["report"]
        conns = fallback.connections(rep)
        kept = w / "kept.kicad_pcb"
        shutil.copyfile(routed, kept)
        for e in EXT:
            if routed.with_suffix(e).exists():
                shutil.copyfile(routed.with_suffix(e), kept.with_suffix(e))
        stripped = w / "stripped.kicad_pcb"
        subprocess.run([PY, str(ROOT / "scripts/place_v11_prep.py"), str(kept), str(stripped), json.dumps(conns)],
                       capture_output=True, text=True)
        info = json.loads(Path(str(stripped) + ".json").read_text())
        for e in EXT:
            if kept.with_suffix(e).exists():
                shutil.copyfile(kept.with_suffix(e), stripped.with_suffix(e))
        outs = sorted((s0 / "fr-work").glob("p2-out-*.kicad_pcb"), key=lambda p: int(p.stem.split("-")[-1]))
        pairs = [[c[0], i.get("a_refs") or [], i.get("b_refs") or []] for c, i in zip(conns, info)]
        fr = probe(outs[-1], pairs) if outs else [{}] * len(pairs)
        cur_all = probe(routed, pairs)
        try:
            lg = json.loads((s0 / "candidate.log").read_text())
        except Exception:
            lg = {}
        fbnets = {n for bt in (lg.get("fallback") or {}).get("batches", []) for n in bt.get("nets", [])}
        for (net, ua, ub), inf, f, cur in zip(conns, info, fr, cur_all):
            pa, pb = (inf.get("a_pads") or [None])[0], (inf.get("b_pads") or [None])[0]
            if not (pa and pb):
                owner = "NOPAD"
            elif not grid(stripped, w / "o1.kicad_pcb", net, pa, pb).get("ok"):
                owner = "PINS"
            elif grid(kept, w / "o2.kicad_pcb", net, ua, ub).get("ok"):
                owner = "FREE"
            else:
                owner = "WIRES"
            if f.get("conn"):
                stage = "CLEANUP_DELETED"
            elif net in fbnets:
                stage = "FALLBACK_FAILED"
            else:
                stage = "FR_NEVER_ROUTED"
            rows.append({"board": d.name[9:32], "net": net, "a": ",".join((inf.get("a_refs") or [])[:2]),
                         "b": ",".join((inf.get("b_refs") or [])[:2]), "owner": owner, "stage": stage,
                         "stub_mm": max(cur.get("stubA") or 0, cur.get("stubB") or 0)})
            print(json.dumps(rows[-1]), flush=True)
    keys = ["board", "net", "a", "b", "owner", "stage", "stub_mm"]
    part = bool(sys.argv[1:])
    with open(OUT / ("owner_part.tsv" if part else "owner.tsv"), "w") as fh:
        for r in rows:
            fh.write("\t".join(str(r[k]) for k in keys) + "\n")
    cell = collections.Counter((r["owner"], r["stage"]) for r in rows)
    boards = sorted({r["board"] for r in rows})
    (OUT / ("summary_part.json" if part else "summary.json")).write_text(json.dumps(
        {"total": len(rows), "cells": {o + "/" + s: n for (o, s), n in cell.most_common()},
         "by_board": {b: dict(collections.Counter(r["owner"] + "/" + r["stage"] for r in rows if r["board"] == b))
                      for b in boards}}, indent=1))
    print(dict(cell))


main()
