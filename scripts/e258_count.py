"""E258 step 4: split each board's E258 out, then kept mm (counted once) per bundle for E258 vs the same-seed control.
Writes runs/builder/e258/s4_counts.json; prints one summary table."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e255_split as e5  # noqa: E402

ap = e5.ap
TAGS = ["srambo_1_srambo_1", "kitspace_Control_20Board", "wavegen_waveform-generator", "Thremal-Printer_thermal_printer", "tiny-8088_Computer"]
res, tot = {}, [0, 0, 0]
for t in TAGS:
    d = ROOT / "runs/builder/e258" / t
    name = "pcbench__" + t
    plan = json.loads((d / "plan.json").read_text())["plan"]
    sb = {p["bidx"] for p in plan}
    rep = {}
    if plan and (d / "out.kicad_pcb").exists():
        r = subprocess.run(["python3", "scripts/e258_split.py", t], capture_output=True, text=True, cwd=ROOT)
        try:
            rep = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            rep = {"err": (r.stdout + r.stderr)[-300:]}
        fin = d / "final.kicad_pcb"
    else:
        fin = d / "out.kicad_pcb"
    ctl = d / "ctl/final.kicad_pcb"
    inp = e5.RUN / name / "s0" / "input.kicad_pcb"
    row = {"wires_bundled": sum(len(p["nets"]) for p in plan), "standins": len(plan), "split": rep.get("split"), "why": rep.get("why")}
    for arm, f in (("e258", fin), ("ctl", ctl)):
        x = e5.run(name, rt_override=f)
        rows = x.get("rows", [])
        row[arm + "_kept"] = round(sum(q["K"] for q in rows), 1)
        row[arm + "_kept_standin"] = round(sum(q["K"] for i, q in enumerate(rows) if i in sb), 1)
        row[arm + "_designer"] = round(sum(q.get("D", 0) for q in rows), 1)
        row[arm + "_bundle_kept"] = [round(q["K"], 1) for q in rows]
        row[arm + "_opens"] = len(ap.ratsnest(ap.parse_board(f), max_pads=5000))
    res[t] = row
    print(t[:14], row["wires_bundled"], row["split"], "kept", row["ctl_kept"], "->", row["e258_kept"], "standin", row["ctl_kept_standin"], "->", row["e258_kept_standin"], "opens", row["ctl_opens"], row["e258_opens"], flush=True)
    tot[0] += row["ctl_kept"]; tot[1] += row["e258_kept"]
print("total kept ctl", round(tot[0], 1), "E258", round(tot[1], 1))
(ROOT / "runs/builder/e258/s4_counts.json").write_text(json.dumps(res))
