"""E579 end-to-end launcher: v74 (control) v v75 (fanout on) on near-clean layouts, serial, one job.
Layouts: record = runs/e595-repair/out/<b>/placed.kicad_pcb (6 boards); designer = data/boards/placement/<b>/reference.kicad_pcb
(USB-C, Flash, LiPo). Pin/budget/rules from the place-v2-rs2 v74 row of the board; v75 arm = same pin, command module v74->v75.
Measurement only. Resumable (done job in rows.jsonl skipped). Default = dry list; --go routes; --table rewrites table.md.
usage: uv run python router/e579_e2e_launch.py [--go] [--only B1,B2] [--runs 3] [--budget-s S] [--out runs/e579e2e] [--table]"""
import argparse
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
REC = ROOT / "runs/e595-repair/out"
DESIGNER = ROOT / "data/boards/placement"
USB, FLASH, LIPO = ("kitspace_USB-C-Screen-Adapter-LDR6023SS", "FlashProgrammer_flash_programmer", "LiPoSensor_lipo_sensor")
LED, AMP, ICE = ("LED_port-status_LED_port-status", "VariableGainAmplifier_AnalogFrontEnd", "iCE40-IO_ICE40-IO_Rev_A")
BOARDS = [USB, FLASH, LIPO, LED, AMP, ICE]
DESIGNER_BOARDS = [USB, FLASH, LIPO]
BAND = {USB: 6, FLASH: 4, LIPO: 4, LED: 10, AMP: 2, ICE: 3}   # v74 record band, +-2 or the job is void
OVERHEAD_S = 60.0


def row10(b):
    return next(r for r in map(json.loads, open(V10 / "rows.jsonl")) if r["board"] == b)


def jobs(only, runs, done):
    js = []
    for k in range(1, runs + 1):
        for b in BOARDS:
            for lay in (["record"] + (["designer"] if b in DESIGNER_BOARDS else [])):
                for arm in ("v74", "v75"):
                    j = f"r{k}/{b}/{lay}/{arm}"
                    if (not only or any(o in b for o in only)) and j not in done:
                        js.append((j, k, b, lay, arm))
    return js


def inputs_ok():
    miss = [str(p) for b in BOARDS for p in (REC / b / "placed.kicad_pcb", V10 / b / "place" / "input.kicad_pcb",
                                             V10 / b / "place" / "fixed.json")
            if not p.is_file()]
    miss += [str(DESIGNER / b / "reference.kicad_pcb") for b in DESIGNER_BOARDS if not (DESIGNER / b / "reference.kicad_pcb").is_file()]
    return miss


def run_job(j, k, b, lay, arm, out, budget_s=None):
    from eval import e2e
    r = row10(b)
    S = V10 / b / "place"
    work = out / j
    pin = {kk: r["inner_router"][kk] for kk in e2e.PIN_KEYS}
    pin["budget_s"] = budget_s or r["budget_s"]["route_s"]
    pin["seed"] = 0
    if arm == "v75":
        pin["name"] = "fr-keepout v75"
        pin["command"] = [c.replace("router.fr_keepout.v74", "router.fr_keepout.v75") for c in pin["command"]]
    src = REC / b / "placed.kicad_pcb" if lay == "record" else DESIGNER / b / "reference.kicad_pcb"
    placed = e2e.copy_board(src, work / "in" / "placed.kicad_pcb")
    e2e.input_rules(S / "input.kicad_pcb", placed)
    seen = {}
    real = e2e.placement.check

    def check(*args, **kw):   # designer layouts may fail P0: measure routing anyway
        p0 = real(*args, **kw)
        seen["P0_real"] = bool(p0["P0_ok"])
        p0["P0_ok"] = True
        return p0
    e2e.placement.check = check
    t0 = time.time()
    try:
        row = e2e.score(S / "input.kicad_pcb", S / "fixed.json", placed, work, pin)
    finally:
        e2e.placement.check = real
    t = row.get("tiers") or {}
    d = t.get("detail") or {}
    out_row = {"job": j, "run": k, "board": b, "layout": lay, "arm": arm, "opens": d.get("unconnected_legal"),
               "required": d.get("required"), "shorts": t.get("T1_shorts"), "drc": t.get("T3_drc_errors"),
               "vias": t.get("T5_vias"), "P0_real": seen.get("P0_real"), "route_s": round(time.time() - t0),
               "budget_s": pin["budget_s"], "done": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if k == 1:   # causes + the open connections of run 1
        try:
            sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
            m = importlib.util.module_from_spec(sp)
            sys.modules["autopsy"] = m
            sp.loader.exec_module(m)
            a = m.autopsy(str(work / "routed.kicad_pcb"), str(S / "input.kicad_pcb"))
            out_row["causes"] = a.get("classes")
            out_row["open_list"] = [str(x)[:140] for x in (a.get("open") or a.get("connections") or [])[:12]]
        except Exception as ex:   # informational
            out_row["causes_err"] = str(ex)[:120]
    return out_row


def read_rows(out):
    f = out / "rows.jsonl"
    return [json.loads(x) for x in open(f)] if f.is_file() else []


def table(out):
    rows = read_rows(out)
    L = ["| board | layout | arm | opens r1/r2/r3 | shorts | drc | vias | causes r1 (via/wires/free) |", "|---|---|---|---|---|---|---|---|"]
    med, clean3, void = {}, {}, []
    for b in BOARDS:
        for lay in ["record"] + (["designer"] if b in DESIGNER_BOARDS else []):
            for arm in ("v74", "v75"):
                rs = sorted((x for x in rows if x["board"] == b and x["layout"] == lay and x["arm"] == arm), key=lambda x: x["run"])
                if not rs:
                    continue
                o = [x["opens"] for x in rs]
                c = (rs[0].get("causes") or {})
                L.append(f"| {b} | {lay} | {arm} | {'/'.join(map(str, o))} | {'/'.join(str(x['shorts']) for x in rs)} | "
                         f"{'/'.join(str(x['drc']) for x in rs)} | {'/'.join(str(x['vias']) for x in rs)} | {c} |")
                med[(b, lay, arm)] = sorted(x for x in o if x is not None)[len(o) // 2] if o and None not in o else None
                clean3[(b, lay, arm)] = len(rs) >= 3 and all(x["opens"] == 0 and not x["shorts"] and not x["drc"] for x in rs)
                if lay == "record" and arm == "v74" and med[(b, lay, arm)] is not None and abs(med[(b, lay, arm)] - BAND[b]) > 2:
                    void.append(b)
    L += ["", "v74 record control outside the band (+-2): " + (",".join(void) or "none") + (" -> JOB VOID" if void else "")]
    gain = [k for k in clean3 if k[2] == "v75" and clean3[k] and not clean3.get((k[0], k[1], "v74"))]
    cut = [k for k in med if k[2] == "v75" and med[k] is not None and med.get((k[0], k[1], "v74")) and med[k] <= med[(k[0], k[1], "v74")] / 2]
    word = "GAIN" if gain else "CUT" if cut else "FLAT"
    L += [f"WORD: {word}  gain={['/'.join(k[:2]) for k in gain]} cut={['/'.join(k[:2]) for k in cut]}"]
    # designer-layout v74 opens per run: which connection stays open (E600 NOISE-1 check)
    L += ["", "designer-layout v74 open connections, run 1 (net + end parts):"]
    for b in DESIGNER_BOARDS:
        for x in rows:
            if x["board"] == b and x["layout"] == "designer" and x["arm"] == "v74":
                L.append(f"- {b} r{x['run']}: opens {x['opens']} {x.get('open_list')}")
    fl = [x for x in rows if x["board"] == FLASH and x["layout"] == "designer" and x["arm"] == "v74"]
    L.append("NOISE-1 (Flash U601 in the open in >=2 of 3 runs): see list above; run 1 only holds the list, runs 2-3 hold counts"
             if len(fl) else "NOISE-1: no Flash designer rows")
    ice = [x for x in rows if x["board"] == ICE and x.get("causes")]
    L += ["", "iCE40 'free' opens per run-1 row: " + "; ".join(f"{x['layout']}/{x['arm']}: {(x['causes'] or {}).get('free')}" for x in ice)]
    (out / "table.md").write_text("\n".join(L) + "\n")
    return L[-3:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--budget-s", type=float, default=0, help="override the row budget (dry run: 20)")
    ap.add_argument("--out", default="runs/e579e2e")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--shard", default="0/1", help="i/n: this process takes every n-th job (run n processes in parallel, then --table)")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    if a.table:
        print(json.dumps(table(out)))
        return
    miss = inputs_ok()
    only = set(filter(None, a.only.split(",")))
    done = {x["job"] for x in read_rows(out)}
    si, sn = map(int, a.shard.split("/"))
    js = jobs(only, a.runs, done)[si::sn]
    eta = sum((a.budget_s or row10(j[2])["budget_s"]["route_s"]) * 1.1 + OVERHEAD_S for j in js) / 3600
    print(json.dumps({"jobs": len(js), "eta_h": round(eta, 2), "missing_inputs": miss}))
    if not a.go or miss:
        return
    os.environ["PCB_STAGES"] = "0"
    for j, k, b, lay, arm in js:
        row = run_job(j, k, b, lay, arm, out, a.budget_s or None)
        with open(out / "rows.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
    if sn == 1:
        print(json.dumps(table(out)))


if __name__ == "__main__":
    main()
