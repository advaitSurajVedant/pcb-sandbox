"""pcb-rqc7 [measure]: preview of option 4C on place-v2 (informational, no version, no line).
  preview_4c_place_v2.py prepare           step A: join, preview project copies, input control -> control.json (no routing)
  preview_4c_place_v2.py route-batch       step B/C: harness control, then boards in task order, until the call's clock runs out
  preview_4c_place_v2.py report            result.json from the stored rows and result_<board>.json files
Folder: runs/builder/pv2-4c-preview/<board>/ (copies only; nothing stored is touched).
"""
from __future__ import annotations

import copy
import csv
import difflib
import fnmatch
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.getcwd())
import screen_width_riser as sw  # noqa: E402
import screen_width_riser_dw as dw  # noqa: E402

OUT = Path("runs/builder/pv2-4c-preview")
LIMITS = Path("runs/referee/pcb-bwt0/limits.tsv")
SUITE = "place-v2"
STORE = {n: Path(f"runs/eval/placement-v4-place-v2-e7-r{n}/place-v2") for n in (1, 2, 3)}
TOL = 0.001
CONTROL_BOARD = "NavigationThing_NavigationThing"
SET_R = ["FlashProgrammer_flash_programmer", "avr_frs_shield_avr_frs", "TMC261-stepstick_TMC261-stepstick-v1.1",
         "phone_rtty_interface_phone_rtty_rev_b", "NavigationThing_NavigationThing", "iCE40-IO_ICE40-IO_Rev_A",
         "OpenHardwareExG_Shield_OpenHardwareExG_Shield", "kitspace_Driverino-Shield", "clock_cb2",
         "VariableGainAmplifier_AnalogFrontEnd"]
SET_L = ["newer-motor-controllers_stm32f407riser", "kitspace_USB-C-Screen-Adapter-LDR6023SS",
         "WeatherSpot_Weather_station_unit", "wavegen_wavegen-alt", "bypass_crossmix_bypass_crossmix",
         "ThinkerShield_ThinkerShield", "ESP07-Breakout_ESP07-Breakout", "NRC2016_z80", "S4A-Mini-board_s4a-mini-board",
         "rgb-strip-controller__autosave-rgb-strip"]
ALL = SET_R + SET_L
CPUS = "8-15,24-31"


# ---- pure parts (tested) ----
def read_limits(board: str, path: Path = LIMITS) -> dict:
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["suite"] == SUITE and r["board"] == board:
                out[r["net"]] = {"limit": float(r["limit_net"]), "given": float(r["given"]), "direction": r["direction"]}
    return out


def net_class(ns: dict, net: str) -> str:
    """class of a net in a project: exact pattern, then wildcard pattern (file order), else Default."""
    pats = ns.get("netclass_patterns") or []
    for q in pats:
        if q["pattern"] == net:
            return q["netclass"]
    for q in pats:
        if any(ch in q["pattern"] for ch in "*?") and fnmatch.fnmatchcase(net, q["pattern"]):
            return q["netclass"]
    return "Default"


def edit_project(pro: dict, limits: dict[str, float]) -> dict:
    """every net of `limits` (net -> width mm) ends in a class whose track_width is that width; a net whose class
    already has it stays. Other nets, clearances, via sizes and the board minimum are untouched. A moved net goes to
    a copy of its OWN class (so its clearance and via sizes stay) named <class>_w<um>. Classes: Default first, then name."""
    p = copy.deepcopy(pro)
    ns = p["net_settings"]
    by_name = {c["name"]: c for c in ns["classes"]}
    pats = ns.get("netclass_patterns") or []
    moved = {}
    for n, w in sorted(limits.items()):
        cur = net_class(ns, n)
        if abs(by_name[cur]["track_width"] - w) <= TOL:
            continue
        nm = f"{cur}_w{round(w * 1000)}"
        if nm not in by_name:
            c = copy.deepcopy(by_name[cur])
            c["name"], c["track_width"] = nm, w
            ns["classes"].append(c)
            by_name[nm] = c
        moved[n] = nm
    seen = set()
    for q in pats:
        if q["pattern"] in moved:
            q["netclass"] = moved[q["pattern"]]
            seen.add(q["pattern"])
    pats += [{"netclass": moved[n], "pattern": n} for n in sorted(set(moved) - seen)]
    ns["netclass_patterns"] = pats
    ns["classes"].sort(key=lambda c: (c["name"] != "Default", c["name"]))
    return p


def thin_after(per_net_widths: dict[str, list[float]], limits: dict[str, float]):
    """-> (nets with a piece narrower than limit - TOL, nets with more than one width)."""
    thin = sorted(n for n, ws in per_net_widths.items() if n in limits and ws and min(ws) < limits[n] - TOL)
    multi = sorted(n for n, ws in per_net_widths.items() if len({round(w, 4) for w in ws}) > 1)
    return thin, multi


def band(vals: list[float]):
    return min(vals), max(vals)


def place_word(d: float, illegal: bool) -> str:
    if illegal:
        return "ILLEGAL"
    if d <= -0.01:
        return "DOWN"
    if d >= 0.01:
        return "UP"
    if abs(d) < 0.005:
        return "FLAT"
    return "BETWEEN"


# ---- stored side ----
def stored_rows(board: str) -> dict:
    out = {}
    for n, d in STORE.items():
        for ln in (d / "rows.jsonl").read_text().splitlines():
            r = json.loads(ln)
            if r.get("board") == board:
                t = r["tiers"]
                out[n] = {"T2": t["T2_legal_completion"], "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"],
                          "T3": t["T3_drc_errors"], "open": t["detail"].get("unconnected_legal"),
                          "required": t["detail"].get("required")}
                break
    return out


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---- step A ----
def prepare_board(board: str) -> dict:
    res: dict = {"board": board}
    shas = {n: sha(d / board / "placed.kicad_pcb") for n, d in STORE.items()}
    res["placed_bytes_equal_r1_r2_r3"] = len(set(shas.values())) == 1
    src = STORE[1] / board
    d = OUT / board
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / "placed.kicad_pcb", d / "placed.kicad_pcb")
    pro = json.loads((src / "placed.kicad_pro").read_text())
    if board == CONTROL_BOARD:  # harness control: project unchanged
        c = OUT / "_harness_control"
        c.mkdir(exist_ok=True)
        shutil.copyfile(src / "placed.kicad_pcb", c / "placed.kicad_pcb")
        shutil.copyfile(src / "placed.kicad_pro", c / "placed.kicad_pro")
    lim = read_limits(board)
    pads, _, _ = dw.parse_board(d / "placed.kicad_pcb")
    nets = sorted(set(pads.values()))
    miss = [n for n in nets if n not in lim]
    res["nets_with_pad"] = len(nets)
    res["raise"] = sum(1 for n in nets if n in lim and lim[n]["direction"] == "RAISE")
    res["lower"] = sum(1 for n in nets if n in lim and lim[n]["direction"] == "LOWER")
    if miss:
        res.update(not_run="join", missing_nets=miss[:10], n_missing=len(miss))
        return res
    want = {n: lim[n]["limit"] for n in nets}
    bmin = pro.get("board", {}).get("design_settings", {}).get("rules", {}).get("min_track_width")
    if bmin is not None and any(w < bmin - 1e-9 for w in want.values()):
        res.update(not_run="under-min", board_min=bmin)
        return res
    (d / "placed.kicad_pro").write_text(json.dumps(edit_project(pro, want), indent=2) + "\n")
    (d / "limits_used.json").write_text(json.dumps(want, indent=1, sort_keys=True))
    stored = (src / "fr-work" / "board.dsn").read_text()
    w = d / "ctrl"
    w.mkdir(exist_ok=True)
    shutil.copyfile(d / "placed.kicad_pcb", w / "board.kicad_pcb")
    shutil.copyfile(d / "placed.kicad_pro", w / "board.kicad_pro")
    t_on = sw.build_input(w / "board.kicad_pcb", w / "board.dsn")
    cs, co = sw.classes(stored), sw.classes(t_on)
    sclass = {n: v["width"] for v in cs.values() for n in v["nets"]}
    oclass = {n: v["width"] for v in co.values() for n in v["nets"]}
    bad = {n: (oclass.get(n), want[n]) for n in want if n in oclass and abs(oclass[n] - want[n] * 1000) > 1.0}
    not_in_dsn = [n for n in want if n not in oclass]
    given_diff = {n: (sclass[n], lim[n]["given"]) for n in want
                  if n in sclass and abs(sclass[n] / 1000 - lim[n]["given"]) > TOL}
    a, b = sw.strip_classes(sw.norm(stored)).splitlines(), sw.strip_classes(sw.norm(t_on)).splitlines()
    diff = [x for x in difflib.unified_diff(a, b, lineterm="", n=0)
            if not x.startswith(("---", "+++", "@@")) and x[1:].strip()]
    res.update(joined=len(want), moved_nets=sum(1 for n in want if n in sclass and abs(sclass[n] / 1000 - want[n]) > TOL),
               listed_bad=len(bad), listed_bad_head=dict(list(bad.items())[:5]), joined_not_in_dsn=len(not_in_dsn),
               given_differs=len(given_diff), given_differs_head=dict(list(given_diff.items())[:5]),
               outside_class_blocks_diff_lines=len(diff), diff_head=diff[:4])
    res["PASS"] = not bad and not diff
    return res


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for b in ALL:
        try:
            res[b] = prepare_board(b)
        except Exception as e:  # report, do not stop
            res[b] = {"board": b, "not_run": f"error: {type(e).__name__}: {str(e)[:200]}"}
    (OUT / "control.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({b: ("NOT RUN " + r["not_run"]) if "not_run" in r else
                      f"PASS={r['PASS']} moved={r['moved_nets']} bad={r['listed_bad']} diff={r['outside_class_blocks_diff_lines']} givendiff={r['given_differs']}"
                      for b, r in res.items()})[:3000])


# ---- routes ----
def route_folder(d: Path, board: str, key: str, lim: dict | None) -> dict:
    res_path = OUT / f"result_{key}.json"
    placed, routed = d / "placed.kicad_pcb", d / "routed.kicad_pcb"
    load0 = Path("/proc/loadavg").read_text().strip()
    log = open(d / "router.log", "w")
    log.write(f"loadavg before route: {load0}\n")
    log.flush()
    t0 = time.monotonic()
    p = subprocess.Popen(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout", str(placed),
                          str(routed), "300", "0"], stdout=log, stderr=subprocess.STDOUT)
    try:
        p.wait(timeout=340)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()
    res = {"board": board, "key": key, "wall_s": round(time.monotonic() - t0, 1), "rc": p.returncode,
           "loadavg_before": load0, "loadavg_after": Path("/proc/loadavg").read_text().strip(),
           "router": "fr-keepout v21 f5d8428 via router.fr_keepout (main tree), budget_s 300, seed 0"}
    if not routed.exists() or p.returncode != 0:
        res.update(word="NOT MEASURED", why="the route did not finish")
        res_path.write_text(json.dumps(res, indent=1))
        return res
    from eval import drc, metrics
    t = metrics.tiers(str(placed), str(routed))
    res.update(T2=t["T2_legal_completion"], T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T3=t["T3_drc_errors"],
               open=t["detail"].get("unconnected_legal"), required=t["detail"].get("required"))
    drc.run(routed, rules_from=placed, severity_overrides=metrics.POLICY, keep_json=d / "routed_drc.json")
    if lim is not None:
        _, seg, arc = dw.parse_board(routed)
        per = {n: sorted(set(seg.get(n, [])) | set(arc.get(n, []))) for n in set(seg) | set(arc)}
        allw = {n: seg.get(n, []) + arc.get(n, []) for n in per}
        thin, multi = thin_after(allw, lim)
        res.update(thin_after=thin, n_thin_after=len(thin), multi_width=multi, n_multi_width=len(multi))
    res_path.write_text(json.dumps(res, indent=1))
    return res


def gate() -> str | None:
    for d in Path("runs/jobs").iterdir():
        if d.is_dir() and (d / "pid").exists() and not (d / "exit_code").exists():
            return f"{d.name} has a pid file and no exit_code"
    return None


def route_batch(call_s: float = 180.0, step_clock_file: Path | None = None):
    clock = OUT / "step_start.txt"
    if not clock.exists():
        clock.write_text(str(time.time()))
    start = float(clock.read_text())
    g = gate()
    if g:
        print(json.dumps({"word": "NOT RUN", "gate": g}))
        return
    ctl = json.loads((OUT / "control.json").read_text())
    t_call = time.time()
    done = []
    todo = ["_harness_control"] + ALL
    for key in todo:
        if (OUT / f"result_{key}.json").exists():
            continue
        if time.time() - t_call > call_s:
            break
        if time.time() - start > 60 * 60:
            print(json.dumps({"stopped": "minute 60 of the step", "done": done}))
            return
        if key == "_harness_control":
            if not ctl.get(CONTROL_BOARD) or "not_run" in ctl[CONTROL_BOARD]:
                print(json.dumps({"stopped": "control board not prepared"}))
                return
            r = route_folder(OUT / "_harness_control", CONTROL_BOARD, key, None)
            rows = stored_rows(CONTROL_BOARD)
            need = rows[1]["required"] or 1
            ts = [v["T2"] for v in rows.values()]
            lo, hi = min(ts) - 1 / need, max(ts) + 1 / need
            r["harness_pass"] = r.get("T2") is not None and lo - 1e-9 <= r["T2"] <= hi + 1e-9
            r["stored_band_widened"] = [lo, hi]
            (OUT / f"result_{key}.json").write_text(json.dumps(r, indent=1))
            done.append((key, r.get("T2"), r["harness_pass"]))
            if not r["harness_pass"]:
                print(json.dumps({"word": "HARNESS-DIFFERS", "result": {k: r.get(k) for k in ("T2", "stored_band_widened", "wall_s")}}))
                return
            continue
        c = ctl.get(key, {})
        if "not_run" in c or not c.get("PASS"):
            (OUT / f"result_{key}.json").write_text(json.dumps({"board": key, "word": "NOT RUN",
                                                                "why": c.get("not_run") or "input control failed"}))
            done.append((key, "NOT RUN"))
            continue
        lim = json.loads((OUT / key / "limits_used.json").read_text())
        print(f"loadavg {Path('/proc/loadavg').read_text().strip()} routing {key}", file=sys.stderr, flush=True)
        r = route_folder(OUT / key, key, key, lim)
        done.append((key, r.get("T2"), r.get("T0"), r.get("T1"), r.get("wall_s")))
    left = [k for k in ALL if not (OUT / f"result_{k}.json").exists()]
    print(json.dumps({"done": done, "left": len(left)}))


# ---- report ----
def report():
    ctl = json.loads((OUT / "control.json").read_text())
    rows, sets = {}, {}
    for name, S in (("R", SET_R), ("L", SET_L)):
        tot, illegal, pend = 0.0, [], []
        for b in S:
            rp = OUT / f"result_{b}.json"
            st = stored_rows(b)
            if not rp.exists():
                pend.append(b)
                continue
            r = json.loads(rp.read_text())
            row = {"set": name, "stored_T2": [st[n]["T2"] for n in (1, 2, 3)], "open_stored_r1": st[1]["open"]}
            if "T2" not in r:
                row.update(status=r.get("word"), why=r.get("why"))
                rows[b] = row
                continue
            lo, hi = band(row["stored_T2"])
            mean = sum(row["stored_T2"]) / 3
            row.update(preview_T2=r["T2"], vs_band="BELOW" if r["T2"] < lo - 1e-9 else "ABOVE" if r["T2"] > hi + 1e-9 else "INSIDE",
                       delta_vs_mean=r["T2"] - mean, open_preview=r["open"], T0=r["T0"], T1=r["T1"], T3=r["T3"],
                       wall_s=r["wall_s"], thin_after=r.get("n_thin_after"), multi_width=r.get("n_multi_width"),
                       raise_n=ctl[b].get("raise"), lower_n=ctl[b].get("lower"))
            if (not r["T0"] or r["T1"] > 0) and all(st[n]["T0"] and st[n]["T1"] == 0 for n in (1, 2, 3)):
                illegal.append(b)
            tot += r["T2"] - mean
            rows[b] = row
        d = tot / 35
        sets[name] = {"D": d, "word": place_word(d, bool(illegal)) if not pend else "PENDING", "illegal": illegal,
                      "pending": pend, "not_run": [b for b in S if rows.get(b, {}).get("status")]}
    ctrl = OUT / "result__harness_control.json"
    out = {"sets": sets, "D_R_plus_D_L": sets["R"]["D"] + sets["L"]["D"], "boards": rows,
           "harness_control": json.loads(ctrl.read_text()) if ctrl.exists() else None,
           "thin_after_total": sum((r.get("thin_after") or 0) for r in rows.values())}
    (OUT / "result.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"R": sets["R"]["word"], "L": sets["L"]["word"], "D_R": round(sets["R"]["D"], 5),
                      "D_L": round(sets["L"]["D"], 5), "thin": out["thin_after_total"]}))


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    {"prepare": prepare, "route-batch": route_batch, "report": report}.get(cmd, lambda: print(__doc__))()


if __name__ == "__main__":
    main(sys.argv)
