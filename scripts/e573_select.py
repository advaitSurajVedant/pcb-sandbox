"""E573: apply runs/e573/selection.md. Prints one JSON summary; full list in runs/e573/candidates.json."""
import csv, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
pool = Path.home() / "pcb-data/pcbench"
man = set()
for f in (ROOT / "data/manifests").glob("*.json"):
    for s in re.findall(r'"([^"]+)"', f.read_text()):
        man.add(s[len("pcbench__"):] if s.startswith("pcbench__") else s)
scr = {}
for l in (ROOT / "runs/builder/c6x/screen.jsonl").read_text().splitlines():
    r = json.loads(l); scr[r["board"]] = r
out, why = [], {}
for d in sorted(p.name for p in pool.iterdir() if p.is_dir()):
    r = scr.get(d)
    def no(k): why[k] = why.get(k, 0) + 1
    if d in man: no("manifest"); continue
    if not (ROOT / "runs/fixtures" / d / "raw.kicad_pcb").is_file(): no("noraw"); continue
    if r is None or not 2 <= r["layers"] <= 4: no("layers"); continue
    txt = (pool / d / "unrouted.kicad_pcb").read_text(errors="replace")
    if r["input_errors"] != 0: no("input_errors"); continue
    if r["unconnected"] < 20: no("req<20"); continue
    n = len(re.findall(r"\(pad ", txt))
    band = "small" if n <= 120 else "medium" if n <= 250 else "large"
    out.append(dict(name=d, pads=n, band=band, required=r["unconnected"], layers=r["layers"], key=hashlib.sha256(d.encode()).hexdigest()))
out.sort(key=lambda x: x["key"])
(ROOT / "runs/e573/candidates.json").write_text(json.dumps(out, indent=0))
pick = {b: [x["name"] for x in out if x["band"] == b][:6] for b in ("small", "medium", "large")}
print(json.dumps(dict(manifest_names=len(man), excluded=why, passing=len(out), by_band={b: sum(x["band"] == b for x in out) for b in pick}, first6=pick)))
