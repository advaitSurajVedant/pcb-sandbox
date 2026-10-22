"""pcb-7rus part 2 (informational): ON (v34 + --fr-via-cost) vs OFF (stored v34 e10 r1) tidy numbers and tiers."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import layout, metrics, structure  # noqa: E402
from router.tidy.metrics import metrics as tm  # noqa: E402

O = Path("runs/builder/tidy-small-r1/part2/on2")
S = Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2")
off = {}
for ln in Path("runs/builder/pcb-7rus/metrics.jsonl").read_text().splitlines():
    r = json.loads(ln)
    off[(r["board"], r["side"])] = r
out = []
for b in ["cobwebb-junction-box_CobwebbJunctionBox", "mini-whip_mini-whip"]:
    d = O / b
    for extra in ("input.rules.json", "input.designer.json", "input.required.json"):
        src = Path("runs/structure-freeze/dev-v2-rs2") / f"pcbench__{b}" / extra
        if src.is_file():
            shutil.copyfile(src, d / extra)
    shutil.copyfile(d / "input.kicad_dru", d / "routed.kicad_dru")
    shutil.copyfile(d / "input.kicad_pro", d / "routed.kicad_pro")
    t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 300)
    dt = t.get("detail", {})
    et = dt.get("error_types") or {}
    bd = structure.read_board(d / "routed.kicad_pcb")
    sd = S / f"pcbench__{b}" / "s0"
    rj = sd / "input.rules.json"
    c = layout.c_of(json.loads(rj.read_text())) if rj.is_file() else 0.2
    on = tm(bd, c)
    o = off[(f"pcbench__{b}", "ours")]
    row = {"board": b, "clean": bool(t.get("clean_pass")), "T2": t.get("T2_legal_completion"), "unconnected": dt.get("unconnected_legal"),
           "errors": sum(et.values()) if isinstance(et, dict) else et}
    for k in ("m2_detour", "m1_vias", "m3_bends_per_10mm", "m5_side_by_side", "m6_bundles"):
        row[k] = [round(o[k], 3), round(on[k], 3)]
    out.append(row)
(O.parent / "result.json").write_text(json.dumps(out, indent=1))
for r in out:
    print(json.dumps(r))
