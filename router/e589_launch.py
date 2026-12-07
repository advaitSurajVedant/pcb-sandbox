"""E589 launcher: big parts pinned at ours v at the designer's, our placer fills the rest. Measurement only.
Per board three arms x 3 placer settings:
  FREE     our placer, the board's normal fixed list
  PIN-OURS every big part (> 8 signal pads, nets of 2..40 pads, the placer's --ic-margin definition) added to the fixed
           list at the pose it has in FREE of the same setting
  PIN-DES  the same parts fixed at the designer's pose (position + rotation); ExG U1 at E584's nearest legal pose
Build (default, no routing): runs/e589/arms/<board>/<arm>-<setting>/placed.kicad_pcb, P0 check, runs/e589/dry.json.
--route: routes each layout alone (data/e575_pin_v74.json pinned, route_s of the board's v10 row, seed 0), appends
runs/e589/rows.jsonl (resumable). usage: uv run python router/e589_launch.py [--route] [--boards a,b] [--only ARM-SET,..]"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
OUT = ROOT / "runs/e589"
BOARDS = {"bobc": "bobc_matrix_clock", "exg": "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
          "120ch": "kitspace_120-channel-test-board", "cb2": "clock_cb2", "ice": "iCE40-IO_ICE40-IO_Rev_A",
          "nav": "NavigationThing_NavigationThing", "vga": "VariableGainAmplifier_AnalogFrontEnd",
          "avr": "avr_frs_shield_avr_frs"}   # last five: E593
BASE = ["--channel", "1", "--spread", "2"]
SETTINGS = {"state0": BASE, "spread0": ["--channel", "1", "--spread", "0"], "icm4": BASE + ["--ic-margin", "4"],
            "ch0.7": ["--channel", "0.7", "--spread", "2"], "ch1.5": ["--channel", "1.5", "--spread", "2"]}
CC = ["--copper-contact"]   # E595: the pipeline placer command ends in --copper-contact (placement.json)
SETTINGS = {k: v + CC for k, v in SETTINGS.items()}
SET3 = ["state0", "spread0", "ch0.7"]   # icm4 replaced (PIN-DES icm4 == state0: ic-margin acts on free big parts only)
ARMS = ["FREE", "PIN-OURS", "PIN-DES"]
SIDE = (".kicad_pro", ".kicad_dru", ".designer.json", ".required.json", ".layout.json")
PIN_FILE = ROOT / "data/e575_pin_v74.json"
EXG_NEAR = ROOT / "runs/e584/arms/exg-u1-near/placed.kicad_pcb"   # ExG U1 at E584's nearest legal pose
PLACER_S = 120
NOVOTE = set()   # E593: boards with no vote (0 big parts / 0 differing / PIN-DES fails P0), set after the build


def blocks(text):
    out = []
    for m in re.finditer(r"\n\t\((?:footprint|module) ", text):
        s = m.start() + 2
        d, i = 0, s
        while True:
            c = text[i]
            d += c == "("
            d -= c == ")"
            if d == 0:
                break
            i += 1
        blk = text[s:i + 1]
        r = re.search(r'\(property "Reference" "([^"]*)"', blk) or re.search(r'\(fp_text reference "?([^"\s)]*)', blk)
        out.append((s, i + 1, r.group(1) if r else ""))
    return out


def poses(text):
    """{ref: (x, y, rot, layer)} of every footprint of a board text."""
    res = {}
    for s, e, r in blocks(text):
        blk = text[s:e]
        m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        ly = re.search(r'\(layer "([^"]*)"', blk)
        if m:
            res[r] = (float(m.group(1)), float(m.group(2)), float(m.group(3) or 0) % 360, ly.group(1) if ly else "")
    return res


def f6(v):
    return ("%.6f" % v).rstrip("0").rstrip(".")


def set_pose(text, ref, x, y, rot):
    """text edit: footprint ref to (x, y, rot); child angles (pads, texts) follow the rotation change."""
    for s, e, r in blocks(text):
        if r != ref:
            continue
        blk = text[s:e]
        m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        dang = (rot - float(m.group(3) or 0)) % 360
        new = "\n\t\t(at %s %s %s)" % (f6(x), f6(y), f6(rot % 360))
        tail = blk[m.end():]
        if dang:
            def fix(pm):
                return "(at %s %s %s)" % (pm.group(1), pm.group(2), f6((float(pm.group(3) or 0) + dang) % 360))
            tail = re.sub(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", fix, tail)
        return text[:s] + blk[:m.start()] + new + tail + text[e:]
    raise KeyError(ref)


def big_parts(inp, fixed):
    """refs of free parts with more than 8 signal pads (net of 2..40 pads over the whole board), as the placer counts."""
    from router.place import pcb_ops
    d = pcb_ops.dump(str(inp), str(fixed))
    size = {}
    for p in d["parts"]:
        pads = p["pads"] if not p["free"] else p["var"][0]["pads"]
        for n, _, _ in pads:
            size[n] = size.get(n, 0) + 1
    out = {}
    for p in d["parts"]:
        if not p["free"]:
            continue
        npin = sum(1 for n, _, _ in p["var"][0]["pads"] if 2 <= size[n] <= 40)
        if npin > 8:
            out[p["ref"]] = p["uuid"]
    return out


def copy_side(src_stem, dst_stem):
    for ext in SIDE:
        p = Path(str(src_stem) + ext)
        if p.exists():
            Path(str(dst_stem) + ext).write_bytes(p.read_bytes())


def run_placer(d, inp, fixed, flags, req):
    cmd = [sys.executable, "-m", "router.place.placer", str(inp), str(fixed), str(d / "placed.kicad_pcb"),
           "--budget-s", str(PLACER_S)] + [x.replace("{req}", str(req)) for x in flags]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=400, cwd=str(ROOT))
    (d / "placer.log").write_text((r.stdout or "") + (r.stderr or ""))
    return r.returncode


def build_layout(board, arm, setting, targets, waive=None):
    """targets {ref: (x, y, rot)} pinned (empty for FREE). Returns info dict."""
    S = V10 / board / "place"
    d = OUT / "arms" / board / ("%s-%s" % (arm, setting))
    d.mkdir(parents=True, exist_ok=True)
    text = (S / "input.kicad_pcb").read_text()
    fx = json.load(open(S / "fixed.json"))
    uu = big_parts(S / "input.kicad_pcb", S / "fixed.json")
    for ref, (x, y, rot) in targets.items():
        text = set_pose(text, ref, x, y, rot)
        fx["fixed"].append({"uuid": uu[ref], "ref": ref, "footprint": ref, "reason": "e589 pinned"})
    fx["free"] = [q for q in fx.get("free", []) if q.get("ref") not in targets]
    (d / "input.kicad_pcb").write_text(text)
    json.dump(fx, open(d / "fixed.json", "w"))
    copy_side(S / "input", d / "input")
    rc = run_placer(d, d / "input.kicad_pcb", d / "fixed.json", SETTINGS[setting], S / "input.required.json")
    copy_side(S / "placed", d / "placed")
    info = {"board": board, "arm": arm, "setting": setting, "dir": str(d.relative_to(ROOT)), "placer_rc": rc,
            "pinned": sorted(targets)}
    pl = d / "placed.kicad_pcb"
    if rc == 0 and pl.is_file():
        from eval import placement
        r = placement.check(S / "input.kicad_pcb", pl, S / "fixed.json")
        info["p0"] = bool(r["P0_ok"])
        info["p0_reasons"] = [str(x)[:160] for x in r["reasons"][:4]]
        if waive and not info["p0"]:
            left = [str(x) for x in r["reasons"] if not re.match(waive, str(x))]
            info["waived"] = True
            info["waived_reasons"] = [str(x)[:160] for x in r["reasons"] if re.match(waive, str(x))]
            info["p0_other_reasons"] = [x[:160] for x in left[:4]]
            info["p0_strict"] = False
            info["p0"] = not left   # routable only if the waived rule was the only failure
        got = poses(pl.read_text())
        info["pin_exact"] = all(abs(got[k][0] - v[0]) < 1e-4 and abs(got[k][1] - v[1]) < 1e-4
                                and abs((got[k][2] - v[2] + 180) % 360 - 180) < 1e-4 for k, v in targets.items())
    else:
        info["p0"] = False
        info["p0_reasons"] = ["placer exit %s" % rc]
    return info


def designer_targets(board, refs):
    ref_text = (ROOT / "data/boards/placement" / board / "reference.kicad_pcb").read_text()
    dp = poses(ref_text)
    t = {r: dp[r][:3] for r in refs if r in dp}
    if board.startswith("OpenHardwareExG") and "U1" in t and EXG_NEAR.is_file():
        t["U1"] = poses(EXG_NEAR.read_text())["U1"][:3]
    return t, dp


def build_des(board, setting, dt, nudged):
    """PIN-DES with P0 repair: a pinned part named in a P0 reason moves to the nearest legal pose (0.25 mm steps, <= 3 mm).
    `nudged` {ref: (dx, dy)} is shared across settings; returns info with info["nudges"]."""
    cands = sorted([(a * 0.25, b * 0.25) for a in range(-12, 13) for b in range(-12, 13)],
                   key=lambda t: (t[0] ** 2 + t[1] ** 2, t))
    for _ in range(6):
        t = {r: (v[0] + nudged.get(r, (0, 0))[0], v[1] + nudged.get(r, (0, 0))[1], v[2]) for r, v in dt.items()}
        info = build_layout(board, "PIN-DES", setting, t)
        info["nudges"] = {k: list(v) for k, v in nudged.items()}
        if info["p0"]:
            return info
        bad = {r for r in dt for x in info["p0_reasons"] if re.match(r"^%s " % re.escape(r), x)}
        if not bad:
            return info
        for r in bad:
            cur = nudged.get(r, (0.0, 0.0))
            tried = [c for c in cands if c != (0.0, 0.0)]
            nxt = next((c for c in tried if (c[0] ** 2 + c[1] ** 2) > (cur[0] ** 2 + cur[1] ** 2) + 1e-9), None)
            if nxt is None:
                return info
            nudged[r] = nxt
    return info


def route_one(info):
    from eval import e2e
    board = info["board"]
    S = V10 / board / "place"
    row10 = next(json.loads(l) for l in open(V10 / "rows.jsonl") if json.loads(l)["board"] == board)
    pin = json.load(open(PIN_FILE))
    pin = {k: pin[k] for k in e2e.PIN_KEYS}
    pin["budget_s"] = row10["budget_s"]["route_s"]
    pin["seed"] = 0
    work = OUT / "out" / board / ("%s-%s" % (info["arm"], info["setting"]))
    placed = e2e.copy_board(ROOT / info["dir"] / "placed.kicad_pcb", work / "in" / "placed.kicad_pcb")
    e2e.input_rules(S / "input.kicad_pcb", placed)
    t0 = time.time()
    row = e2e.score(S / "input.kicad_pcb", S / "fixed.json", placed, work, pin)
    if os.environ.get("PCB_FR_PASSLOG") == "1":   # E588: post-hoc read of Freerouting's own stamped logs
        from router import passlog
        out_pl = passlog.write(work, t0)
    t = row.get("tiers") or {}
    d = t.get("detail") or {}
    out = {"board": board, "arm": info["arm"], "setting": info["setting"], "opens": d.get("unconnected_legal"),
           "required": d.get("required"), "P0": info["p0"], "shorts": t.get("T1_shorts"), "drc": t.get("T3_drc_errors"),
           "route_s": round(time.time() - t0), "causes": None, "done": time.strftime("%Y-%m-%dT%H:%M:%S")}
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        m = importlib.util.module_from_spec(sp)
        sys.modules["autopsy"] = m
        sp.loader.exec_module(m)
        a = m.autopsy(str(work / "routed.kicad_pcb"), str(S / "input.kicad_pcb"))
        out["causes"] = a.get("classes")
    except Exception as ex:  # informational only
        out["causes_err"] = str(ex)[:120]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--route", action="store_true")
    ap.add_argument("--boards", default="bobc,exg")
    ap.add_argument("--only", default="", help="ARM-SETTING,... (route mode)")
    ap.add_argument("--settings", default="", help="override setting list, e.g. state0,spread0,ch0.7")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--passlog", action="store_true", help="E588: write fr_raw.log + fr_passes.jsonl per routed layout")
    ap.add_argument("--out", default="", help="E592: output folder (default runs/e589)")
    ap.add_argument("--arms", default="", help="E592: build only these arms (FREE always built), e.g. FREE,PIN-DES")
    a = ap.parse_args()
    global OUT
    if a.out:
        OUT = ROOT / a.out
    arms_f = set(filter(None, a.arms.split(",")))
    if a.passlog:
        os.environ["PCB_FR_PASSLOG"] = "1"
        print("passlog: ON (PCB_FR_PASSLOG=1)")
    OUT.mkdir(parents=True, exist_ok=True)
    plan_f = OUT / "plan.json"
    if a.route:
        plan = json.load(open(plan_f))
        done = {(r["board"], r["arm"], r["setting"]) for r in map(json.loads, open(OUT / "rows.jsonl"))} \
            if (OUT / "rows.jsonl").is_file() else set()
        only = set(filter(None, a.only.split(",")))
        os.environ["PCB_STAGES"] = "1"
        for info in plan["layouts"]:   # serial: one route alone at a time, as E581/E584
            key = (info["board"], info["arm"], info["setting"])
            if key in done or not info.get("route") or (only and "%s-%s" % key[1:] not in only):
                continue
            row = route_one(info)
            with open(OUT / "rows.jsonl", "a") as f:
                f.write(json.dumps(row) + "\n")
        return
    sets = a.settings.split(",") if a.settings else SET3
    res = {"layouts": [], "settings": sets, "boards": {}}
    for key in a.boards.split(","):
        board = BOARDS[key]
        S = V10 / board / "place"
        big = big_parts(S / "input.kicad_pcb", S / "fixed.json")
        with ThreadPoolExecutor(a.jobs) as ex:
            free = list(ex.map(lambda s: build_layout(board, "FREE", s, {}), sets))
        ours_t, des_t = {}, {}
        dt, dp = designer_targets(board, sorted(big))
        diff = {}
        for s, fi in zip(sets, free):
            fp = poses((ROOT / fi["dir"] / "placed.kicad_pcb").read_text())
            ours_t[s] = {r: fp[r][:3] for r in big}
        # ours-v-designer, from the first setting's FREE layout
        s0 = sets[0]
        for r in sorted(big):
            o, dd = ours_t[s0][r], dt.get(r)
            if dd is None:
                diff[r] = {"missing": True}
                continue
            off = ((o[0] - dd[0]) ** 2 + (o[1] - dd[1]) ** 2) ** 0.5
            turn = (dd[2] - o[2]) % 360
            diff[r] = {"offset_mm": round(off, 2), "turn": turn, "differs": off > 1 or turn > 0.5 and turn < 359.5,
                       "side_differs": dp[r][3] != poses((ROOT / free[0]["dir"] / "placed.kicad_pcb").read_text())[r][3]}
        res["boards"][key] = {"big": sorted(big), "ours_v_designer": diff,
                              "n_differ": sum(1 for v in diff.values() if v.get("differs"))}
        with ThreadPoolExecutor(a.jobs) as ex:
            po = [] if arms_f and "PIN-OURS" not in arms_f else \
                list(ex.map(lambda s: build_layout(board, "PIN-OURS", s, ours_t[s]), sets))
        nudged = {}
        pd = [] if arms_f and "PIN-DES" not in arms_f else [build_des(board, s, dt, nudged) for s in sets]   # serial: the nudges found for one setting carry to the next
        res["boards"][key]["des_nudged"] = {k: list(v) for k, v in nudged.items()}
        if key == "exg":   # E589 step 2: 6-part PIN-DES is blocked by the P0 pad-box rule; legal 3-part arms + waived 6-part tiebreak
            sub = ["U1", "U5", "U6"]
            d3 = [build_layout(board, "PIN-DES3", s_, {r: dt[r] for r in sub}) for s_ in sets]
            o3 = [build_layout(board, "PIN-OURS3", s_, {r: ours_t[s_][r] for r in sub}) for s_ in sets]
            w6 = [build_layout(board, "PIN-DES6W", s_, dt, waive=r"^U[789] overlaps P19 ") for s_ in sets]
            res["boards"][key]["des_nudged"] = {}
            pd = d3 + o3 + w6
        res["layouts"] += free + po + pd
        # distinct: per arm, parts that differ between settings; per setting, parts differing from FREE
        for info in po + pd:
            fi = free[sets.index(info["setting"])]
            if info["p0"] and fi["p0"]:
                a_, b_ = poses((ROOT / info["dir"] / "placed.kicad_pcb").read_text()), \
                    poses((ROOT / fi["dir"] / "placed.kicad_pcb").read_text())
                info["differs_from_free"] = sum(1 for k in a_ if k in b_ and (abs(a_[k][0] - b_[k][0]) > 0.01
                                                or abs(a_[k][1] - b_[k][1]) > 0.01 or abs(a_[k][2] - b_[k][2]) > 0.5))
        for arm in sorted({x["arm"] for x in res["layouts"] if x["board"] == board}):
            L = [x for x in res["layouts"] if x["board"] == board and x["arm"] == arm]
            pp = [poses((ROOT / x["dir"] / "placed.kicad_pcb").read_text()) for x in L if x["p0"]]
            pair = {}
            for i in range(len(pp)):
                for j in range(i + 1, len(pp)):
                    pair["%d-%d" % (i, j)] = sum(1 for k in pp[i] if k in pp[j] and (abs(pp[i][k][0] - pp[j][k][0]) > 0.01
                                                or abs(pp[i][k][1] - pp[j][k][1]) > 0.01 or abs(pp[i][k][2] - pp[j][k][2]) > 0.5))
            res["boards"][key].setdefault("pairwise_differ", {})[arm] = pair
        for x in res["layouts"]:
            if x["board"] == board:
                x["route"] = x["p0"] and not (key in NOVOTE) and not (key == "120ch" and x["arm"] != "FREE" and res["boards"][key]["n_differ"] < 3)
    plan_f.write_text(json.dumps(res, indent=1))
    print(json.dumps({"layouts": len(res["layouts"]), "p0_fail": [(x["board"], x["arm"], x["setting"]) for x in res["layouts"] if not x["p0"]],
                      "n_differ": {k: v["n_differ"] for k, v in res["boards"].items()}}))


if __name__ == "__main__":
    main()
