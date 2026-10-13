"""pcb-e4if: does a 540 s route of the returned board raise T2 on the 6 time-bound place-v2 boards? Informational.
usage: pv2_split_600.py check            item 0 (a) and item 1, no routing -> runs/builder/pv2-split-600/{check.json,item1.tsv}
       pv2_split_600.py route <budget_s> <tag> <board> [<board>]   routes the boards at the same time (seed 0, no flag)
       pv2_split_600.py table            item 2 table, P540 and the word -> table.tsv, word.json
T2 function: eval.metrics.tiers(placed, routed)["T2_legal_completion"] (the one js_pv2_run.py and pv2_budget_time.py use).
Word rule is in the bead (TIME-ROOM / TIME-SMALL / NO-TIME-ROOM / NOT MEASURED), fixed before the data."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
OUT = Path("runs/builder/pv2-split-600")
RUN1 = Path("runs/eval/joint-search-v2-place-v2-e7-r1/place-v2")
V4 = [Path(f"runs/eval/placement-v4-place-v2-e7-r{n}/place-v2") for n in (1, 2, 3)]
SIX = ["FlashProgrammer_flash_programmer", "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
       "TMC261-stepstick_TMC261-stepstick-v1.1", "bobc_matrix_clock", "kitspace_120-channel-test-board",
       "newer-motor-controllers_stm32f407riser"]


def rows(d):
    return {r["board"]: r for r in (json.loads(x) for x in (d / "rows.jsonl").read_text().splitlines() if x.strip())}


def record(b):
    last = [x for x in (RUN1 / b / "place" / "placer.log").read_text().splitlines() if x.startswith("{")][-1]
    return json.loads(last)


def t2_of(placed, routed):
    from eval import metrics
    t = metrics.tiers(str(placed), str(routed))
    return t["T2_legal_completion"], t["detail"].get("unconnected_legal"), t["T3_drc_errors"], t


def check():
    OUT.mkdir(parents=True, exist_ok=True)
    r1 = rows(RUN1)
    res = {}
    for b in SIX:
        t2, op, drc, _ = t2_of(RUN1 / b / "placed.kicad_pcb", RUN1 / b / "routed.kicad_pcb")
        row = r1[b]["tiers"]
        res[b] = {"mine": round(t2, 5), "row": round(row["T2_legal_completion"], 5),
                  "equal4": round(t2, 4) == round(row["T2_legal_completion"], 4), "open": op, "drc": drc}
    json.dump(res, open(OUT / "check.json", "w"), indent=1)
    lines = ["board\treturned\tsearch_open\tsearch_route_s\tscorer_open\tcmp"]
    cnt = {"more": 0, "equal": 0, "fewer": 0}
    for b, r in sorted(r1.items()):
        rec = record(b)
        tr = [t for t in rec["trials"] if t.get("setting") == rec["returned"] and "value" in t]
        so = tr[0]["value"][1] if tr else None
        sc = r["tiers"]["detail"]["unconnected_legal"]
        if so is None:
            c = "n/a"
        else:
            c = "more" if sc > so else "fewer" if sc < so else "equal"
            cnt[c] += 1
        lines.append(f"{b}\t{rec['returned']}\t{so}\t{tr[0]['route_s'] if tr else None}\t{sc}\t{c}")
    (OUT / "item1.tsv").write_text("\n".join(lines) + "\n")
    print(json.dumps({"item0a": {b: v["equal4"] for b, v in res.items()}, "item1": cnt}))


def route(budget, tag, boards):
    procs = []
    for b in boards:
        d = OUT / "routes" / tag / b
        d.mkdir(parents=True, exist_ok=True)
        src = RUN1 / b / "placed.kicad_pcb"
        shutil.copy(src, d / "placed.kicad_pcb")
        if src.with_suffix(".kicad_pro").exists():
            shutil.copy(src.with_suffix(".kicad_pro"), d / "placed.kicad_pro")
        log = open(d / "router.log", "w")
        t0 = time.monotonic()
        p = subprocess.Popen(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "placed.kicad_pcb"),
                              str(d / "routed.kicad_pcb"), str(budget), "0"], stdout=log, stderr=subprocess.STDOUT)
        procs.append((b, d, p, t0))
    out = {}
    for b, d, p, t0 in procs:
        try:
            p.wait(timeout=max(1, budget + 40 - (time.monotonic() - t0)))
        except subprocess.TimeoutExpired:
            p.kill()
        w = round(time.monotonic() - t0, 1)
        ok = (d / "routed.kicad_pcb").exists() and p.returncode == 0
        rec = {"board": b, "wall_s": w, "rc": p.returncode, "ok": ok}
        if ok:
            t2, op, drc, t = t2_of(d / "placed.kicad_pcb", d / "routed.kicad_pcb")
            rec.update(T2=round(t2, 5), open=op, drc=drc, T0=t["T0_integrity_ok"], T1=t["T1_shorts"])
        (d / "row.json").write_text(json.dumps(rec) + "\n")
        out[b] = rec
    print(json.dumps(out))


def table():
    r1 = rows(RUN1)
    v4 = [rows(d) for d in V4]
    lines = ["board\treturned\tn300\tR300\trange300\tT2_540\topen300\tdrc300\topen540\tdrc540\tD\tpipeline_s\tlast_fall"]
    ds, valued, above, per = 0.0, 0, 0, {}
    for b in SIX:
        rec = record(b)
        t = [r1[b]["tiers"]["T2_legal_completion"]]
        if rec["returned"] == "v4-spread2":
            t += [x[b]["tiers"]["T2_legal_completion"] for x in v4 if x[b]["sha256"]["placed"] == r1[b]["sha256"]["placed"]]
        r300, rng = sum(t) / len(t), max(t) - min(t)
        row = None
        for f in (OUT / "routes").glob(f"*/{b}/row.json"):
            if f.parent.parent.name == "control":
                continue
            row = json.loads(f.read_text())
        log = ""
        for f in (OUT / "routes").glob(f"*/{b}/router.log"):
            if f.parent.parent.name != "control":
                log = f.read_text()
        falls = re.findall(r"^\s*\[?\s*(\d+(?:\.\d+)?)\s*s\]?.*unrouted", log, re.M)
        if row and row.get("T2") is not None:
            d = row["T2"] - r300
            ds += d
            valued += 1
            if d > max(rng, .02):
                above += 1
            per[b] = d
            lines.append(f"{b}\t{rec['returned']}\t{len(t)}\t{r300:.5f}\t{rng:.5f}\t{row['T2']:.5f}\t"
                         f"{r1[b]['tiers']['detail']['unconnected_legal']}\t{r1[b]['tiers']['T3_drc_errors']}\t"
                         f"{row['open']}\t{row['drc']}\t{d:+.5f}\t{row['wall_s']}\t{falls[-1] if falls else 'not in the log'}")
        else:
            lines.append(f"{b}\t{rec['returned']}\t{len(t)}\t{r300:.5f}\t{rng:.5f}\tNOT VALUED\t\t\t\t\t\t\t")
    (OUT / "table.tsv").write_text("\n".join(lines) + "\n")
    ctrl = None
    cf = OUT / "routes" / "control" / "newer-motor-controllers_stm32f407riser" / "row.json"
    if cf.exists():
        c = json.loads(cf.read_text())
        ctrl = "OK" if c.get("T2") is not None and abs(c["T2"] - .6449) <= .02 else "OFF"
    chk = json.loads((OUT / "check.json").read_text())
    a_ok = all(v["equal4"] for v in chk.values())
    p540 = ds / 35
    if valued < 5 or not a_ok or ctrl != "OK":
        word = "NOT MEASURED"
    elif p540 >= .010 and above >= 2:
        word = "TIME-ROOM"
    elif p540 >= .005:
        word = "TIME-SMALL"
    else:
        word = "NO-TIME-ROOM" if p540 < .005 else "TIME-SMALL"
    w = {"word": word, "P540": round(p540, 6), "boards_valued": valued, "boards_above_threshold": above,
         "control": ctrl, "item0a_equal": a_ok}
    (OUT / "word.json").write_text(json.dumps(w) + "\n")
    print(json.dumps(w))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "check":
        check()
    elif c == "route":
        route(float(sys.argv[2]), sys.argv[3], sys.argv[4:])
    else:
        table()
