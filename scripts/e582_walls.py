"""E582: for each walled open of stm32f407riser (designer positions, E580 r1) the designer's own copper at that net:
track widths used. Writes runs/e582/walls.json and prints a summary.
usage: uv run python scripts/e582_walls.py"""
import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)
b = "newer-motor-controllers_stm32f407riser"
des = A._designer(ROOT, b)
full = json.load(open(ROOT / "runs/e582/full.json"))
txt = Path(des).read_text()
nets = {int(m.group(1)): m.group(2) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', txt)}
widths = collections.defaultdict(collections.Counter)
seg = r'\(segment \(start [^)]*\) \(end [^)]*\) \(width ([\d.]+)\) \(layer "?([\w.]+)"?\) \(net (\d+)\)'
for m in re.finditer(seg, txt):
    widths[nets.get(int(m.group(3)), "?")][float(m.group(1))] += 1
rows = []
for x in full["list"]:
    if x["class"] != "walled":
        continue
    w = {str(k): v for k, v in widths.get(x["net"], {}).items()}
    rows.append({"net": x["net"], "a": x["a"], "b": x["b"], "len": x["length"], "power": x["power"], "designer_widths": w})
json.dump(rows, open(ROOT / "runs/e582/walls.json", "w"), indent=1)
allw = collections.Counter()
for r in rows:
    for k, v in r["designer_widths"].items():
        allw[k] += v
print(json.dumps({"designer": str(des), "n": len(rows), "widths_all": dict(allw), "no_copper": sum(1 for r in rows if not r["designer_widths"])}))
