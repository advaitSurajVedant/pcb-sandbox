"""E599 launcher: whole pipeline (record's placer setting + --copper-contact repair), v74 router pin, e14 evaluator,
re-place loop (big parts moved) on unclean boards. Measurement only; resumable.
  place : place all 35 boards (best_variant of runs/e597loop/record_v_launcher.json + --copper-contact), offline.
          -> runs/e599/layout_diff.json, route_plan.json (no routes).
  run   : routes per route_plan.json (changed layouts x3, 3 unchanged record-clean controls x3, NAV/cb2 repaired-arm
          extra arms), then the loop on unclean boards with a big part (not usb/fp: E597). rows -> runs/e599/rows.jsonl.
usage: uv run python router/e599_pipeline_launch.py place|run [--boards a,b] [--budget-s S] [--out runs/e599]"""
import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L  # noqa: E402
from router import e597_loop_launch as E  # noqa: E402

L.SETTINGS["spread3"] = ["--channel", "1", "--spread", "3"] + L.CC
RECV = ROOT / "runs/e597loop/record_v_launcher.json"
REC = ROOT / "runs/e595-repair/out"
SKIP_LOOP = {"kitspace_USB-C-Screen-Adapter-LDR6023SS", "FlashProgrammer_flash_programmer"}
SPECIAL = {"clock_cb2", "NavigationThing_NavigationThing"}
AVR = L.BOARDS["avr"]
MAX_SPOTS = 10
CONF = 3


def sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:12]


def record_layout(board):
    return (L.V10 / board / "place" / "placed.kicad_pcb") if board in SPECIAL else REC / board / "placed.kicad_pcb"


def moved(a, b):
    pa, pb = L.poses(Path(a).read_text()), L.poses(Path(b).read_text())
    return sorted(r for r in pa if r in pb and (abs(pa[r][0] - pb[r][0]) > .01 or abs(pa[r][1] - pb[r][1]) > .01
                                                or abs((pa[r][2] - pb[r][2] + 180) % 360 - 180) > .5))


def contacts(d):
    import e594_preroute as P
    c = P.count(P.drc(d / "placed.kicad_pcb", d))
    return {k: c[k] for k in ("shorts", "clearance", "zero_gap")}


def do_place(out, only):
    rv = json.load(open(RECV))
    rec = json.load(open(out / "record.json"))
    rv = [r for r in rv if not only or r["board"] in only]

    def one(r):
        b = r["board"]
        info = L.build_layout(b, "BV", r["best_variant"], {})
        d = ROOT / info["dir"]
        row = {"board": b, "setting": r["best_variant"], "n_big": r["n_big"], "p0": info.get("p0"),
               "record_clean3": rec[b]["clean3"], "dir": info["dir"]}
        if info.get("p0"):
            rl = record_layout(b)
            row["sha"] = sha(d / "placed.kicad_pcb")
            row["record_sha"] = sha(rl)
            row["same_as_record"] = row["sha"] == row["record_sha"]
            row["moved"] = len(moved(d / "placed.kicad_pcb", rl))
            row["contacts"] = contacts(d)
            if b in SPECIAL:
                rp = REC / b / "REPAIRED-rep1" / "placed.kicad_pcb"
                row["e595_repaired_sha"] = sha(rp)
                row["same_as_e595_repaired"] = row["sha"] == row["e595_repaired_sha"]
        else:
            row["p0_reasons"] = info.get("p0_reasons")
        return row

    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(one, rv))
    f = out / "layout_diff.json"
    old = {r["board"]: r for r in (json.load(open(f)) if f.is_file() else [])}
    old.update({r["board"]: r for r in rows})
    rows = [old[x["board"]] for x in json.load(open(RECV)) if x["board"] in old]
    f.write_text(json.dumps(rows, indent=1))
    changed = [r["board"] for r in rows if r["p0"] and not r["same_as_record"]]
    nop0 = [r["board"] for r in rows if not r["p0"]]
    ctrl = [r["board"] for r in rows if r["p0"] and r["same_as_record"] and r["record_clean3"]][:3]
    extra = [r["board"] for r in rows if r["board"] in SPECIAL and r.get("same_as_e595_repaired") is False]
    plan = {"route_changed_x3": changed, "controls_x3": ctrl, "extra_repaired_arm_x3": extra, "p0_fail": nop0,
            "loop_boards_skip": sorted(SKIP_LOOP)}
    (out / "route_plan.json").write_text(json.dumps(plan, indent=1))
    for r in rows:
        if r["board"] in SPECIAL:
            print(r["board"], "sha", r.get("sha"), "E595 repaired", r.get("e595_repaired_sha"), r.get("same_as_e595_repaired"))
    print(json.dumps({"boards": len(rows), "changed": len(changed), "controls": ctrl, "p0_fail": nop0,
                      "contacts_nonzero": [r["board"] for r in rows if r.get("contacts") and any(r["contacts"].values())]}))


def clean(r):
    return r["opens"] == 0 and not r["shorts"] and not r["drc"]


def spots_for(board, out, rows_by):
    """list of (arm, layout_dir) gated spots, id ascending, at most MAX_SPOTS."""
    import e594_preroute as P
    from router.place import bigfirst_any as G, pcb_ops
    bv = ROOT / "runs/e599/arms" / board
    base = bv / ("BV-" + rows_by["setting"])
    if board == AVR:   # E594/E596 arms: record layout == launcher layout (E598), reuse
        plan = json.load(open(ROOT / "runs/e596/plan.json"))["layouts"]
        sp = [x for x in plan if x["arm"].startswith("C") and x["setting"] == "state0" and x.get("route")]
        sp.sort(key=lambda x: x["arm"])
        free = ROOT / "runs/e596/arms" / AVR / "FREE-state0" / "placed.kicad_pcb"
        gate = free.is_file() and sha(free) == sha(base / "placed.kicad_pcb")
        return gate, [(x["arm"], ROOT / x["dir"]) for x in sp[:MAX_SPOTS]]
    S = L.V10 / board / "place"
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    ch = G.chain(d)
    pl = L.poses((base / "placed.kicad_pcb").read_text())
    cs = G.candidates_any(d, {r: pl[r][:3] for r in ch["big"] if r in pl})
    L.OUT = out
    un = L.build_layout(board, "UNPIN", rows_by["setting"], {})
    gate = bool(un.get("p0")) and sha(ROOT / un["dir"] / "placed.kicad_pcb") == sha(base / "placed.kicad_pcb")
    if not gate:
        return gate, []
    res = []
    with ThreadPoolExecutor(5) as ex:
        ids = list(range(len(cs)))
        infos = list(ex.map(lambda i: L.build_layout(board, "C%03d" % i, rows_by["setting"],
                                                      {r: tuple(v) for r, v in cs[i]["poses"].items()}), ids[:40]))
    for i, x in zip(ids, infos):
        if len(res) >= MAX_SPOTS:
            break
        if not (x.get("p0") and x.get("pin_exact", True)):
            continue
        dd = ROOT / x["dir"]
        c = P.count(P.drc(dd / "placed.kicad_pcb", dd))
        if c["shorts"] == 0 and c["clearance"] == 0 and c["zero_gap"] == 0:
            res.append(("C%03d" % i, dd))
    return gate, res


def do_run(out, a):
    os.environ["PCB_STAGES"] = "1"
    L.OUT = out
    plan = json.load(open(out / "route_plan.json"))
    ld = {r["board"]: r for r in json.load(open(out / "layout_diff.json"))}
    rows_f = out / "rows.jsonl"
    rows = [json.loads(l) for l in open(rows_f)] if rows_f.is_file() else []
    done = {(r["board"], r["arm"], r["run"]) for r in rows}
    only = set(filter(None, a.boards.split(",")))

    def go(board, arm, run, ldir, phase):
        k = (board, arm, run)
        if k in done:
            return next(r for r in rows if (r["board"], r["arm"], r["run"]) == k)
        r = E.route(board, arm, run, ldir, phase, out, a.budget_s)
        with open(rows_f, "a") as f:
            f.write(json.dumps(r) + "\n")
        rows.append(r)
        done.add(k)
        print(json.dumps({x: r[x] for x in ("board", "arm", "run", "phase", "opens", "shorts", "drc", "route_s")}), flush=True)
        return r

    order = [(b, "route") for b in plan["controls_x3"]] + [(b, "route") for b in plan["route_changed_x3"]] + [(AVR, "loop")]
    for b, kind in order:
        if only and b not in only:
            continue
        bd = ROOT / ld[b]["dir"]
        if kind == "loop":   # unchanged layout, record rows 5/5/4 opens stand: straight to the spots
            rr = [{"opens": 1, "shorts": 0, "drc": 0}]
        else:
            rr = None
        ph = "control" if b in plan["controls_x3"] else "bv"
        if rr is None:
            rr = [go(b, "BV", i, bd, ph) for i in range(3)]
        if b in plan["extra_repaired_arm_x3"]:
            rp = REC / b / "REPAIRED-rep1"
            [go(b, "E595REP", i, rp, "e595rep") for i in range(3)]
        if b in plan["controls_x3"] or all(clean(r) for r in rr):
            continue
        if ld[b]["n_big"] == 0 or b in SKIP_LOOP:
            continue
        gate, spots = spots_for(b, out, ld[b])
        (out / ("spots_%s.json" % b)).write_text(json.dumps({"gate": gate, "spots": [s[0] for s in spots]}))
        if not gate:
            print("GATE FAIL (unpinned sha != layout)", b, flush=True)
            continue
        sel = {s: go(b, s, 0, d, "sel") for s, d in spots}
        picked = [(s, d) for s, d in spots if clean(sel[s])][:CONF]
        for s, d in picked:
            for i in range(1, 4):
                go(b, s, i, d, "conf")
    print(json.dumps({"rows": len(rows)}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["place", "run"])
    ap.add_argument("--boards", default="")
    ap.add_argument("--budget-s", type=int, default=0, help="dry run: override route budget")
    ap.add_argument("--out", default="runs/e599")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    L.OUT = out
    if a.mode == "place":
        do_place(out, set(filter(None, a.boards.split(","))))
    else:
        do_run(out, a)


if __name__ == "__main__":
    main()
