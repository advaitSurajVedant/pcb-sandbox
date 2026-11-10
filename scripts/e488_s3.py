"""E488 s3 offline re-score of runs/builder/e488/karabas/<A|A2|C>. No job. Writes runs/builder/e488/s3.json."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.argv = [sys.argv[0]]
import importlib.util
sp = importlib.util.spec_from_file_location("e488l", ROOT / "router/e488_launch.py")
L = importlib.util.module_from_spec(sp)
sp.loader.exec_module(L)
OUT = ROOT / "runs/builder/e488"
res = {}
for arm in ("A", "A2", "C"):
    d = OUT / "karabas" / arm
    t = (d / "autopsy.json").read_text()
    o, i = json.JSONDecoder().raw_decode(t)
    rows = [re.match(r"\s+(\w+)\s+(\S.*?)\s+([\d.]+) mm\s+at.*?(?:crossed by (.*))?$", l) for l in t[i:].splitlines()]
    rows = [m for m in rows if m]
    bus = [m.group(2) for m in rows if m.group(2) in L.KK]
    non = [(m.group(2), m.group(1), m.group(3), m.group(4)) for m in rows if m.group(2) not in L.KK]
    r = dict(opens=o["opens"], listed=len(rows), bus_opens=len(bus), bus_open_nets=bus, nonbus_opens=o["opens"] - len(bus),
             classes=o["classes"], vias=o["vias"]["ours"], nonbus=non)
    tr = [json.loads(l) for l in (d / "stages/trace.jsonl").read_text().splitlines()]
    for key in ("import", "legalize", "dangling", "last_pass"):
        f = next((x["file"] for x in tr if key in x["stage"]), None)
        if f:
            r[key] = L.board_stats(d / "stages" / f)
    r["final"] = L.board_stats(d / "routed.kicad_pcb")
    try:
        from eval import drc, metrics
        s = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY)
        r["drc"] = s
    except Exception as e:
        r["drc_err"] = str(e)[:200]
    res[arm] = r
(OUT / "s3.json").write_text(json.dumps(res, indent=1, default=str))
for a, r in res.items():
    print(a, "opens", r["opens"], "bus", r["bus_opens"], "nonbus", r["nonbus_opens"], "vias", r["vias"],
          "imp", r.get("import", {}).get("sbs_mm"), r.get("import", {}).get("vias"),
          "fin", r["final"]["sbs_mm"], r["final"]["vias"], "drc", str(r.get("drc", r.get("drc_err")))[:160])
