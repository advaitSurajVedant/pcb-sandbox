"""pcb-jnhd [measure, informational]: does fr-keepout-v25's width fix hold on 14 dev-v2 boards outside its trial set?
Copy of the v24/v25 trial harness adapted to dev-v2's own unrouted inputs; no router/ edit, no version.
  v25_dev_check.py prepare   folders <board>/{on2,off}/ with input board + release-form rule file
  v25_dev_check.py route     route missing sides (on2 all boards first, then off; no route starts 200 s after the call began)
  v25_dev_check.py report    table.tsv, rows.json, summary.json
"""
from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.getcwd())
import preview_4c_place_v2 as P  # noqa: E402
import v24_trial as T  # noqa: E402

OUT = Path("runs/builder/v25-dev-check")
T.OUT = OUT
SAMPLE = [x + "" for x in """cobwebb-junction-box_CobwebbJunctionBox rotorcontrol_nanomount
E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver beast-phat_beast-phat mechkeys_isp badge2016_Badge_init
hm-mod-rpi-rtc_hm-mod-rpi-rtc kitspace_Control_20Board prog-cc-100mA_prog-cc-100mA kitspace_flypi
bypass_crossmix_bypass_crossmix nunchuk_rf_hw_NunchukRF_V3 wavegen_waveform-generator kitspace_PSLab""".split()]
BOARDS = ["pcbench__" + s for s in SAMPLE]
SIDES = {"on2": ["--grid-net-width", "--reroute-net-width"], "off": []}
CPUS = "8-15,24-31"


def prepare():
    info = {}
    for b in BOARDS:
        src = Path("data/boards") / b
        lim = P.read_limits(b, P.LIMITS) if False else None
        nets, bmin = {}, None
        with open(P.LIMITS, newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["suite"] == "dev-v2" and r["board"] == b:
                    nets[r["net"]] = float(r["limit_net"])
                    bmin = float(r["limit_board"])
        if not (src / "input.kicad_pcb").exists() or not nets:
            info[b] = {"not_prepared": "no input or no limits"}
            continue
        pro = json.loads((src / "input.kicad_pro").read_text())
        new = P.edit_project(pro, nets)
        new.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})["min_track_width"] = bmin
        moved = sum(1 for c in new["net_settings"]["classes"]) - len(pro["net_settings"]["classes"])
        old_pat = {q["pattern"]: q["netclass"] for q in pro["net_settings"].get("netclass_patterns") or []}
        changed = sum(1 for q in new["net_settings"]["netclass_patterns"] if old_pat.get(q["pattern"]) != q["netclass"])
        for side in SIDES:
            d = OUT / b / side
            d.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / "input.kicad_pcb", d / "placed.kicad_pcb")
            (d / "placed.kicad_pro").write_text(json.dumps(new, indent=2) + "\n")
        (OUT / b / "limits.json").write_text(json.dumps({"nets": nets, "board_min": bmin}, indent=1, sort_keys=True))
        info[b] = {"changed_nets": changed, "new_classes": moved, "nets": len(nets)}
    (OUT / "prepare.json").write_text(json.dumps(info, indent=1))
    print(json.dumps({"prepared": sum(1 for v in info.values() if "not_prepared" not in v), "of": len(BOARDS)}))


def route():
    start = time.monotonic()
    n = 0
    for side, extra in SIDES.items():
        for b in BOARDS:
            d = OUT / b / side
            if (d / "routed.kicad_pcb").exists() or not (d / "placed.kicad_pcb").exists():
                continue
            if (d / "route.json").exists() and json.loads((d / "route.json").read_text()).get("tries", 1) >= 2:
                continue
            if time.monotonic() - start > 200:
                continue
            tries = 1
            if (d / "route.json").exists():
                tries = json.loads((d / "route.json").read_text()).get("tries", 1) + 1
            log = open(d / "router.log", "w")
            log.write(f"loadavg before route: {Path('/proc/loadavg').read_text().strip()}\n")
            log.flush()
            t0 = time.monotonic()
            p = subprocess.Popen(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout",
                                  str(d / "placed.kicad_pcb"), str(d / "routed.kicad_pcb"), "300", "0"] + extra,
                                 stdout=log, stderr=subprocess.STDOUT)
            try:
                p.wait(timeout=360)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            (d / "route.json").write_text(json.dumps({"wall_s": round(time.monotonic() - t0, 1), "rc": p.returncode,
                                                      "tries": tries}))
            n += 1
            print(b, side, p.returncode, flush=True)
    left = sum(1 for b in BOARDS for sd in SIDES if (OUT / b / sd / "placed.kicad_pcb").exists()
               and not (OUT / b / sd / "routed.kicad_pcb").exists())
    print(json.dumps({"routed_now": n, "left": left}))


def report():
    from eval import metrics
    prep = json.loads((OUT / "prepare.json").read_text())
    rows = []
    for b in BOARDS:
        for side in SIDES:
            d = OUT / b / side
            if not (d / "routed.kicad_pcb").exists():
                continue
            T.analyse(b, side, rows)
            r = rows[-1]
            t = metrics.tiers(str(d / "placed.kicad_pcb"), str(d / "routed.kicad_pcb"))
            r["T0"], r["T1"] = t.get("T0_integrity_ok"), t.get("T1_shorts")
            rj = json.loads((d / "route.json").read_text())
            r["route_s"] = rj["wall_s"]
            lg = (d / "router.log").read_text() if (d / "router.log").exists() else ""
            m = re.search(r'"ses_widened": (\d+), "ses_class_widened": (\d+)', lg)
            r["ses_widened"] = f"{m.group(1)}+{m.group(2)}" if (side == "on2" and m) else ""
            r["changed_nets"] = prep.get(b, {}).get("changed_nets")
    cols = ["board", "side", "thin_nets_1B", "thin_pieces_1B", "stages_1B", "C_1B", "C_1A", "C_raw", "total",
            "ses_widened", "T0", "T1", "route_s", "changed_nets"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c) for c in cols])
    by = {(r["board"], r["side"]): r for r in rows}
    on = [r for r in rows if r["side"] == "on2"]
    both = [b for b in BOARDS if (b, "on2") in by and (b, "off") in by]
    Tsum = sum(r["thin_pieces_1B"] for r in on)
    dC = sum(by[(b, "on2")]["C_1B"] - by[(b, "off")]["C_1B"] for b in both)

    def bad(r):
        return r["T0"] is False or bool(r["T1"])
    S = [b for b in both if bad(by[(b, "on2")]) and not bad(by[(b, "off")])]
    missing = [b for b in BOARDS if (b, "on2") not in by or (b, "off") not in by]
    if len(missing) > 2:
        word = "NOT MEASURED"
    elif Tsum > 0:
        word = "LEAKS"
    elif dC < -4 or S:
        word = "HOLDS-COSTS"
    else:
        word = "HOLDS"
    s = {"word": word, "label": "informational", "T": Tsum, "dC_1B": dC, "S": S, "missing_side_boards": missing,
         "boards_both": len(both)}
    for side in SIDES:
        rs = [r for r in rows if r["side"] == side]
        s[side] = {k: sum(r[k] for r in rs) for k in ("thin_pieces_1B", "C_1B", "C_raw", "total")}
        s[side]["boards"] = len(rs)
    (OUT / "summary.json").write_text(json.dumps(s, indent=1))
    (OUT / "rows.json").write_text(json.dumps(rows, indent=1, default=str))
    print(json.dumps(s)[:1500])


if __name__ == "__main__":
    {"prepare": prepare, "route": route, "report": report}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
