"""pcb-5pem (informational): score ON runs. usage: tidy_small_score.py ONDIR out.json board [board...]
Per board: ON clean/vias/tidy numbers (e11 tiers), v37 r1-r3 clean (stored), v37 r1 numbers, designer numbers."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import layout, metrics, structure  # noqa: E402
from router.tidy.metrics import metrics as tm  # noqa: E402

on_dir, outf, boards = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
R = [Path(f"runs/eval/fr-keepout@v37-e10-r{i}/dev-v2-rs2") for i in (1, 2, 3)]
des = {}
for ln in Path("runs/builder/pcb-7rus/metrics.jsonl").read_text().splitlines():
    r = json.loads(ln)
    if r["side"] == "designer":
        des[r["board"]] = r
stored = []
for rd in R:
    m = {}
    for ln in (rd / "results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        m[r["board"]] = r
    stored.append(m)
KEYS = ("m1_vias", "m3_bends_per_10mm", "m2_detour", "m5_side_by_side", "m6_bundles")
rows = []
for b in boards:
    pb = f"pcbench__{b}"
    d = on_dir / b
    for extra in ("input.rules.json", "input.designer.json", "input.required.json"):
        src = Path("runs/structure-freeze/dev-v2-rs2") / pb / extra
        if src.is_file():
            shutil.copyfile(src, d / extra)
    shutil.copyfile(d / "input.kicad_dru", d / "routed.kicad_dru")
    shutil.copyfile(d / "input.kicad_pro", d / "routed.kicad_pro")
    row = {"board": b}
    if not (d / "routed.kicad_pcb").is_file():
        row["on_clean"] = False
        row["note"] = "no routed file"
        rows.append(row)
        continue
    t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
    row["on_clean"] = bool(t.get("clean_pass"))
    row["on_T2"] = t.get("T2_legal_completion")
    row["off_clean"] = [bool(s[pb]["tiers"].get("clean_pass")) for s in stored if pb in s]
    sd = R[0] / pb / "s0"
    rj = sd / "input.rules.json"
    c = layout.c_of(json.loads(rj.read_text())) if rj.is_file() else 0.2
    on = tm(structure.read_board(d / "routed.kicad_pcb"), c)
    off = tm(structure.read_board(sd / "routed.kicad_pcb"), c)
    for k in KEYS:
        row[k] = {"on": round(on[k], 3), "off": round(off[k], 3), "des": round(des[pb][k], 3) if pb in des else None}
    rows.append(row)
outf.write_text(json.dumps(rows, indent=1))
for r in rows:
    print(r["board"], r.get("on_clean"), r.get("off_clean"), {k: (r[k]["on"], r[k]["off"]) for k in KEYS[:1] if k in r})
