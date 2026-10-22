"""pcb-w82s part 1: table of js-v5's unclean e10 place-v2 boards (informational). Writes runs/builder/pcb-w82s/part1.md rows."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, "scoreboard/tools")
from e9_tables import is_clean, manifest
R = Path("runs/eval/joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2")
man = manifest("place-v2-rs2")
band = {b["id"]: b["band"] for b in man["boards"]}
rows = [json.loads(l) for l in open(R / "rows.jsonl")]
out = []
for r in rows:
    if is_clean("place", r):
        continue
    b = r["board"]; t = r["tiers"]; d = t["detail"]
    D = R / b
    pro = json.load(open(D / "routed.kicad_pro"))["net_settings"]
    cw = {c["name"]: c.get("track_width") for c in pro["classes"]}
    pats = [(p["pattern"].replace("\\", ""), cw.get(p["netclass"], 0)) for p in pro["netclass_patterns"]]
    drc = json.load(open(D / "routed_drc.json"))
    opens = drc.get("unconnected_items", [])
    wide = 0
    for u in opens:
        nets = set()
        for it in u["items"]:
            m = re.search(r"\[(.*?)\]", it["description"])
            if m: nets.add(m.group(1))
        n = next(iter(nets), "")
        if any(p == n and w > 0.25 for p, w in pats):
            wide += 1
    des = len((json.load(open(D / "routed.designer.json")) or {}).get("errors", []))
    pw = r["placer"].get("wall_s"); rw = r["router"].get("wall_s")
    out.append(dict(board=b, band=band[b], opens=d["unconnected_legal"], T3=t["T3_drc_errors"], shorts=t["T1_shorts"],
                    P0=r["P0_ok"], wide=wide, n_open_items=len(opens), placer=pw, router=rw, rstatus=r["router"]["status"],
                    total=round((pw or 0) + (rw or 0), 1), types=d["error_types"], integ=t["T0_integrity_ok"]))
json.dump(out, open("runs/builder/pcb-w82s/part1_rows.json", "w"), indent=1)
print(len(out))
print("board|band|opens|T3|short|wide/opens|placer|router|total|rstat")
for o in sorted(out, key=lambda o: (o["band"], o["opens"])):
    print(f'{o["board"][:22]}|{o["band"][0]}|{o["opens"]}|{o["T3"]}|{o["shorts"]}|{o["wide"]}/{o["n_open_items"]}|{o["placer"]}|{o["router"]}|{o["total"]}|{o["rstatus"]}|P0={o["P0"]}')
