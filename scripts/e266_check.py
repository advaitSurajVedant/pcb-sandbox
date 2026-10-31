"""E266: DRC (errors, unconnected) and once-counted kept side-by-side mm, base vs tight, for one board. Informational."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e255_split as e  # noqa: E402

ROOT = e.ROOT
prefix = sys.argv[1]
name = next(p.name for p in e.RUN.iterdir() if p.name.startswith(prefix))
d = ROOT / "runs/builder/e266" / name
base = e.RUN / name / "s0/routed.kicad_pcb"
out = {"board": name}
for tag, f in (("base", base), ("tight", d / "tight.kicad_pcb")):
    j = d / f"drc_{tag}.json"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(j), str(f)],
                   capture_output=True)
    r = json.loads(j.read_text())
    kinds = {}
    for v in r["violations"]:
        kinds[v["type"]] = kinds.get(v["type"], 0) + 1
    res = e.run(name, rt_override=str(f))
    K = sum(x["K"] for x in res["rows"])
    out[tag] = {"drc": len(r["violations"]), "unconn": len(r.get("unconnected_items", [])), "kept_mm": round(K), "kinds": kinds}
print(json.dumps(out))
