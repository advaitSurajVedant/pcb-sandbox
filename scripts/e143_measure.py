"""E143: per routed board under runs/e143/<arm>/<board>/: vias, wire mm per copper layer (by stack position), open
connections (tools/autopsy partial), and which Freerouting settings the log says were used.
usage: e143_measure.py <board id> [out.json]. Prints one line per arm; details to out.json."""
import json, math, re, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
bid = sys.argv[1]
res = {}
for d in sorted((root / "runs/e143").glob(f"*/{bid}")):
    arm = d.parent.name
    pcb = d / "routed.kicad_pcb"
    if not pcb.exists():
        res[arm] = {"error": "no routed board"}
        continue
    t = pcb.read_text()
    order = re.findall(r'\(\d+ "([^"]+\.Cu)" ', t[:20000])
    mm = {}
    for m in re.finditer(r'\(segment \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\)[^\n]*?\(layer "([^"]+)"\)', t):
        x1, y1, x2, y2 = map(float, m.groups()[:4])
        mm[m.group(5)] = mm.get(m.group(5), 0) + math.hypot(x2 - x1, y2 - y1)
    vias = len(re.findall(r"\(via ", t))
    p = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "partial", str(pcb), "--input", str(d / "input.kicad_pcb")],
                       cwd=root, capture_output=True, text=True)
    try:
        part = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        part = {"error": p.stderr[-200:]}
    lg = json.loads(re.search(r"\{.*\}", (d / "log.json").read_text(), re.S).group(0)) if (d / "log.json").exists() else {}
    res[arm] = {"vias": vias, "mm": {k: round(v) for k, v in mm.items()}, "stack": order,
                "open": part.get("connections", 0) - part.get("done", 0), "partial": part,
                "e143": lg.get("e143")}
    inner = sum(v for k, v in mm.items() if k in order[1:-1])
    print(arm, "vias", vias, "inner mm", round(inner), "open", res[arm]["open"], "e143", lg.get("e143"))
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1))
