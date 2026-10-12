"""pcb-6ejt [measure]: the human placement made legal on place-v2 boards, routed twice by the pin. Informational.

usage (repo root):
  python3 scripts/pv2_legal_human.py legal                       build the 9 legal forms (placer, 60 s each)
  python3 scripts/pv2_legal_human.py call <r1|r2> <board>...     route boards (4 at a time) with the load rule
  python3 scripts/pv2_legal_human.py table                       table.tsv, summary.json, README.md
Output: runs/builder/pv2-legal-human/. Pure functions (tested): kept, word, mean_open.
"""
import csv
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
B = ROOT / "runs/builder"
PL = B / "pl"
OUT = B / "pv2-legal-human"
GAP = ROOT / "runs/lead/plan-034952/gap.tsv"
HGAP = B / "pv2-human-gap/table.tsv"
LOAD = ROOT / "runs/state/load.tsv"
CPUS = "8-15,24-31"
TIMEOUT_S = 560
WORD = ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "rgb-strip-controller__autosave-rgb-strip",
        "kitspace_USB-C-Screen-Adapter-LDR6023SS", "newer-motor-controllers_stm32f407riser",
        "VariableGainAmplifier_AnalogFrontEnd", "Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M"]
CONTROL = ["LiPoSensor_lipo_sensor", "NavigationThing_NavigationThing", "fan_controller_fan_controller"]
N_V = dict(zip(WORD + CONTROL, [15, 1, 28, 8, 3, 12, 1, 4, 1]))
VGA, MINI = WORD[4], WORD[5]
BASE = 0.0038
LOAD_HI = 21.4
SUITE = 35


# ---------------------------------------------------------------- pure rules (tested)

def mean_open(opens):
    v = [x for x in opens if x is not None]
    return sum(v) / len(v) if v else None


def kept(search_left, open_legal, conn, n=SUITE):
    """What is left of the search's gap after the legal form, in mean T2 of the suite (left_worth's unit)."""
    if open_legal is None or not conn:
        return 0.0
    return max(0.0, search_left - open_legal) / conn / n


def word(kept_word, clean2_vga, clean2_mini, base=BASE):
    """K = base + sum of kept over the word boards. REACHABLE if K >= .010 or both VGA and Mini are clean2."""
    k = base + sum(kept_word)
    return ("REACHABLE" if k >= 0.010 - 1e-12 or (clean2_vga and clean2_mini) else "NOT-REACHABLE"), k


# ---------------------------------------------------------------- legal form

def build_legal(b):
    from eval import placement
    from router.place import pcb_ops
    from router.place.placer import place
    d = OUT / b
    d.mkdir(parents=True, exist_ok=True)
    fx = json.loads((PL / b / "fixed.json").read_text())
    ref = d / "reference.kicad_pcb"
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_prl"):
        s = PL / b / ("reference" + ext)
        if s.exists():
            shutil.copyfile(s, d / ("reference" + ext))
    p0 = placement.check(PL / b / "input.kicad_pcb", ref, PL / b / "fixed.json", workdir=str(d))
    from pv2_human_gap import violation_parts
    geo_free = {r["uuid"]: r["ref"] for r in (p0.get("geometry") or {}).get("parts") or []}
    V = violation_parts(p0, geo_free)
    rec = {"board": b, "n_V": len(V), "n_V_expected": N_V.get(b), "V": sorted(V)}
    ref_u = {r: u for u, r in geo_free.items()}
    vu = {ref_u[r] for r in V}
    free2 = [e for e in fx["free"] if e["uuid"] in vu]
    fixed2 = list(fx["fixed"]) + [e for e in fx["free"] if e["uuid"] not in vu]
    (d / "fixed_legal.json").write_text(json.dumps({"fixed": fixed2, "free": free2}))
    out = d / "legal.kicad_pcb"
    rec["status"] = "ok"
    try:
        s = place(str(ref), str(d / "fixed_legal.json"), str(out), 60.0, channel=1.0, spread=2.0)
        rec["placer"] = {k: s.get(k) for k in ("ok", "grid", "channel", "seconds")}
        a = {p["uuid"]: p for p in pcb_ops.dump(ref, d / "fixed_legal.json")["parts"]}
        c = {p["uuid"]: p for p in pcb_ops.dump(out, d / "fixed_legal.json")["parts"]}
        mv, kept_ok = 0.0, True
        for u, p in a.items():
            q = c[u]
            dist = ((p["x"] - q["x"]) ** 2 + (p["y"] - q["y"]) ** 2) ** 0.5
            if u in vu:
                mv = max(mv, dist)
            elif dist > 1e-6 or p["side"] != q["side"] or abs(p["rot0"] - q["rot0"]) > 1e-6:
                kept_ok = False
        rec["moved_max_mm"], rec["others_kept"] = round(mv, 3), kept_ok
        if not kept_ok:
            rec["status"] = "OTHERS-MOVED"
    except Exception as e:  # NoRoom or placer error
        rec["status"], rec["error"] = "NO-LEGAL-FORM", str(e)[:200]
    (d / "legal.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: rec.get(k) for k in ("board", "n_V", "n_V_expected", "status", "moved_max_mm", "others_kept")}))


# ---------------------------------------------------------------- routing

def load1():
    return float(Path("/proc/loadavg").read_text().split()[0])


def load_samples(t0, t1):
    """load.tsv samples (column 2 = 1-min load) whose timestamp is inside [t0, t1] (epoch, local time)."""
    out = []
    for ln in LOAD.read_text().splitlines():
        f = ln.split("\t")
        try:
            t = time.mktime(time.strptime(f[0], "%Y-%m-%dT%H:%M:%S"))
            if t0 - 1 <= t <= t1 + 1:
                out.append(float(f[1]))
        except (ValueError, IndexError):
            pass
    return out


def route_one(b, r):
    d = OUT / b / r
    d.mkdir(parents=True, exist_ok=True)
    cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "eval.e2e", str(PL / b / "input.kicad_pcb"),
           str(PL / b / "fixed.json"), str(OUT / b / "legal.kicad_pcb"), str(d / "wd")]
    t0 = time.time()
    row = {}
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT_S)
        row = {"rc": p.returncode, "tail": (p.stdout or p.stderr)[-200:]}
    except subprocess.TimeoutExpired:
        row = {"error": "timeout"}
    row["wall_s"] = round(time.time() - t0, 1)
    (d / "row.json").write_text(json.dumps(row))


def call(r, boards):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = []
    for b in boards:
        lg = json.loads((OUT / b / "legal.json").read_text())
        if lg["status"] != "ok":
            continue
        if r == "r2" and not p0_ok(b, "r1"):
            continue
        todo.append(b)
    waits = 0
    while load1() > 6 and waits < 5:
        time.sleep(120)
        waits += 1
    before = load1()
    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda b: route_one(b, r), todo))
    t1 = time.time()
    after = load1()
    s = load_samples(t0, t1)
    loaded = max(s + [after]) > LOAD_HI
    rec = {"r": r, "boards": todo, "waits": waits, "load_before": before, "load_after": after,
           "samples": s, "loaded": loaded, "t0": t0, "t1": t1}
    with open(OUT / "calls.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps({k: rec[k] for k in ("r", "waits", "load_before", "load_after", "loaded")}), len(todo), "boards")


def aside(r, boards):
    """LOADED call: move its rows aside unread (the repeat is a new call)."""
    for b in boards:
        d = OUT / b / r
        if d.exists():
            d.rename(OUT / b / (r + ".aside"))


def wd_row(b, r):
    p = OUT / b / r / "wd/row.json"
    return json.loads(p.read_text()) if p.is_file() else None


def p0_ok(b, r):
    row = wd_row(b, r)
    return bool(row and row.get("P0_ok"))


def read_route(b, r):
    row = wd_row(b, r)
    if row is None:
        return None
    t = row.get("tiers") or {}
    det = t.get("detail") or {}
    return {"p0": bool(row.get("P0_ok")), "open": det.get("unconnected_legal") if row.get("P0_ok") else None,
            "clean": bool(row.get("P0_ok") and t.get("clean_pass")), "p0_reasons": row.get("P0_reasons")}


# ---------------------------------------------------------------- table

COLS = ["board", "role", "class_d3m7", "n_V", "moved_max_mm", "p0_legal_form", "open_r1", "open_r2", "open_legal",
        "search_left", "open_human_r1", "kept", "kept_v4", "left_worth", "clean_r1", "clean_r2", "loaded"]


def table():
    gap = {r["board"]: r for r in csv.DictReader(open(GAP), delimiter="\t")}
    cls = {r["board"]: r["cls"] for r in csv.DictReader(open(HGAP), delimiter="\t")}
    calls = [json.loads(x) for x in (OUT / "calls.jsonl").read_text().splitlines()] if (OUT / "calls.jsonl").exists() else []
    loaded_b = {(b, c["r"]) for c in calls if c["loaded"] for b in c["boards"]}
    rows = []
    for role, bs in (("word", WORD), ("control", CONTROL)):
        for b in bs:
            g = gap[b]
            lg = json.loads((OUT / b / "legal.json").read_text()) if (OUT / b / "legal.json").exists() else {}
            rt = {r: read_route(b, r) for r in ("r1", "r2")}
            conn, sl = int(g["conn"]), float(g["search_left"])
            ok_form = lg.get("status") == "ok" and all(x is None or x["p0"] for x in rt.values()) and rt["r1"] is not None
            ol = mean_open([rt[r]["open"] for r in rt if rt[r]]) if ok_form else None
            ov4 = mean_open([float(g["open_v4_a"]), float(g["open_v4_b"])])
            clean2 = bool(ok_form and rt["r1"] and rt["r2"] and rt["r1"]["clean"] and rt["r2"]["clean"])
            if not ok_form:
                st = lg.get("status", "NOT BUILT")
                if st == "ok" and rt["r1"] is not None:
                    st = "NO-LEGAL-FORM (P0 fails: %s)" % (rt["r1"]["p0_reasons"] or "")
                p0s = st
            else:
                p0s = "pass"
            rows.append({
                "board": b, "role": role, "class_d3m7": cls.get(b), "n_V": lg.get("n_V"),
                "moved_max_mm": lg.get("moved_max_mm"), "p0_legal_form": p0s,
                "open_r1": rt["r1"]["open"] if rt["r1"] else None, "open_r2": rt["r2"]["open"] if rt["r2"] else None,
                "open_legal": ol, "search_left": sl, "open_human_r1": g["open_human_r1"],
                "kept": round(kept(sl, ol, conn), 6) if ol is not None else 0.0,
                "kept_v4": round(kept(ov4, ol, conn), 6) if ol is not None else 0.0,
                "left_worth": g["left_worth"], "clean_r1": rt["r1"]["clean"] if rt["r1"] else None,
                "clean_r2": rt["r2"]["clean"] if rt["r2"] else None,
                "loaded": ",".join(r for r in ("r1", "r2") if (b, r) in loaded_b), "_clean2": clean2})
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    wd = [r for r in rows if r["role"] == "word"]
    w, k = word([r["kept"] for r in wd], any(r["board"] == VGA and r["_clean2"] for r in rows),
                any(r["board"] == MINI and r["_clean2"] for r in rows))
    ctl = {r["board"]: r["kept"] for r in rows if r["role"] == "control"}
    summary = {"informational": True, "word": w, "K": round(k, 5), "base": BASE,
               "kept_word": {r["board"]: r["kept"] for r in wd},
               "clean2_vga": any(r["board"] == VGA and r["_clean2"] for r in rows),
               "clean2_mini": any(r["board"] == MINI and r["_clean2"] for r in rows), "control_kept": ctl,
               "no_legal_form": [r["board"] for r in rows if str(r["p0_legal_form"]) != "pass"]}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    short = lambda b: b.split("_")[0][:18]
    l2 = ("K %.5f; kept per word board: " % k + ", ".join("%s %.5f" % (short(r["board"]), r["kept"]) for r in wd)
          + "; clean2 VariableGainAmplifier %s, Mini-Ultra %s; control: " % (summary["clean2_vga"], summary["clean2_mini"])
          + ", ".join("%s %.5f" % (short(b), v) for b, v in ctl.items()))
    (OUT / "README.md").write_text(
        w + "\n" + l2 + "\n\nThis is ONE legal form (the violating parts placed again by our placer); NOT-REACHABLE says "
        "this form loses the gap, not that every legal form does. Informational: no version, no line scored; "
        "table.tsv has every column.\n")
    print(w, l2[:300])


def main(a):
    OUT.mkdir(parents=True, exist_ok=True)
    if a[:1] == ["legal"]:
        bs = a[1:] or WORD + CONTROL
        for b in bs:
            build_legal(b)
    elif a[:1] == ["call"]:
        call(a[1], a[2:])
    elif a[:1] == ["aside"]:
        aside(a[1], a[2:])
    elif a[:1] == ["table"]:
        table()
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
