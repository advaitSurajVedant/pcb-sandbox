"""E112: per bus net on kitspace_120-channel-test-board, designer trunk (E106 TR arm input copper) vs our bus router's
core copper (E096 arm3 core.kicad_pcb, run alone) vs whether Router v40 leaves it open (E106 arm 0) / closes it (TR).
usage: python3 scripts/e112_trunks.py   (system python3: pcbnew). Writes runs/builder/e112/trunks.json."""
import json
from collections import Counter, defaultdict
from pathlib import Path

import pcbnew

R = Path(__file__).resolve().parents[1] / "runs/builder/e077"
B = "kitspace_120-channel-test-board"
E106 = R / "e106run106" / B
E096 = R / "e096run" / B
OUT = Path(__file__).resolve().parents[1] / "runs/builder/e112"
NM = 1e6


def copper(path):
    b = pcbnew.LoadBoard(str(path))
    d = defaultdict(lambda: dict(mm=0.0, layers=set(), vias=0))
    for t in b.GetTracks():
        n = t.GetNetname()
        if not n:
            continue
        if t.GetClass() == "PCB_VIA":
            d[n]["vias"] += 1
        else:
            d[n]["mm"] += t.GetLength() / NM
            d[n]["layers"].add(b.GetLayerName(t.GetLayer()))
    return d


def opens(p):
    d = json.loads(Path(p).read_text())
    c = Counter()
    for u in d.get("unconnected_items", []):
        for it in u.get("items", []):
            s = it.get("description", "")
            if "[" in s and "]" in s:
                c[s[s.index("[") + 1:s.rindex("]")]] += 1
                break
    return c


des = copper(E106 / "arm8/input.kicad_pcb")
ours = copper(E096 / "arm3/core.kicad_pcb")
o0, otr = opens(E106 / "arm0/drc.json"), opens(E106 / "arm8/drc.json")
rows = {}
for n in sorted(set(des) | set(ours)):
    d, o = des.get(n), ours.get(n)
    rows[n] = dict(
        designer=dict(mm=round(d["mm"], 1), layers=sorted(d["layers"]), vias=d["vias"]) if d else None,
        ours=dict(mm=round(o["mm"], 1), layers=sorted(o["layers"]), vias=o["vias"]) if o else None,
        open_arm0=o0.get(n, 0) > 0, open_tr=otr.get(n, 0) > 0)
core = json.loads(Path(E096 / "arm3/info.json").read_text()) if (E096 / "arm3/info.json").is_file() else {}
sel = [n for n, r in rows.items() if r["open_arm0"] and not r["open_tr"]]
a = [n for n in sel if rows[n]["ours"] is None]
b = [n for n in sel if rows[n]["ours"] and rows[n]["designer"] and len(rows[n]["designer"]["layers"]) > len(rows[n]["ours"]["layers"])]
c = [n for n in sel if n not in a and n not in b]
nodes = [n for n, r in rows.items() if r["ours"] and not r["designer"]]
summ = dict(nets_designer_trunk=sum(1 for r in rows.values() if r["designer"]), nets_ours_laid=sum(1 for r in rows.values() if r["ours"]),
            open_arm0_nets=sum(1 for n in rows if rows[n]["open_arm0"]), open_arm0_closed_tr=len(sel),
            a_not_laid=len(a), b_one_layer_where_designer_changes=len(b), c_laid_like_designer_still_open=len(c),
            ours_without_designer_trunk=len(nodes),
            ours_laid_and_open_arm0=sum(1 for r in rows.values() if r["ours"] and r["open_arm0"]),
            core_reasons="no_path_cap 60, walls_off 10 of 91 conns, 27 made (core.log)")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "trunks.json").write_text(json.dumps(dict(summary=summ, rows=rows), indent=1))
print(json.dumps(summ, indent=1))
for n in sel[:8]:
    print(n, rows[n]["designer"], rows[n]["ours"])
