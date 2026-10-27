import sys, json, os
sys.path.insert(0, ".")
from pathlib import Path
from router.fr_keepout import e177, e161
out = {}
for n in ("kitspace_120-channel-test-board", "kitspace_PSLab"):
    inp = Path("runs/structure-freeze/dev-v2-rs2/pcbench__" + n + "/input.kicad_pcb")
    for w in ("model", "plain"):
        bi, ch = e177.picks(inp, w, 10)
        out[n + ":" + w] = [(c["net"], round(float(c["score"]), 2)) for c in ch][:10]
    d = Path(os.environ.get("TMPDIR", "/tmp")) / "e180dry" / ("pcbench__" + n)
    d.mkdir(parents=True, exist_ok=True)
    r = e161.with_rules(inp, d / "routed.kicad_pcb")
    out[n + ":rules"] = [r.with_suffix(e).is_file() for e in (".kicad_pro", ".kicad_dru")]
json.dump(out, open("runs/builder/e180_dry.json", "w"), indent=0)
print({k: (len(v) if k[-5:] != "rules" else v) for k, v in out.items()})
