"""E118 step 1: lone-net test (E114 arm A) on the 41 sealed bus nets of 120-channel with PCB_E118=1, plus the designer's
exit at the same pads. usage: /usr/bin/python3 scripts/e118_run.py [limit] -> runs/builder/e118/exits.json"""
import json, math, os, sys, time
from pathlib import Path
TAG = sys.argv[2] if len(sys.argv) > 2 else "m3"
os.environ.update(PCB_E118_MAXLEN={"m3": "3.0", "m6": "6.0", "m6s8": "6.0", "m10s8": "10.0"}[TAG], PCB_E118_MAXSEG="3" if TAG in ("m3", "m6") else "8", PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT="16", PCB_E114_ALLDIRECT="1", PCB_E118="1", PCB_E119="1", PCB_E119_DES=str(Path("/home/advait/pcb-sandbox/runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb")))
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
O = ROOT / "runs/builder/e119"; O.mkdir(parents=True, exist_ok=True)
LOG = O / f"vip_{TAG}.jsonl"; LOG.unlink(missing_ok=True)
os.environ["PCB_E118_LOG"] = str(O / f"e118_{TAG}.jsonl"); os.environ["PCB_E119_LOG"] = str(LOG)
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
des = ROOT / "runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb"
cap = json.load(open(ROOT / "runs/builder/e113/cap.json"))["rows"]
S41 = sorted(n for n, v in cap.items() if v["in59"] and "no_path_room" in v.get("reason_x16", []))
if len(sys.argv) > 1 and int(sys.argv[1]):
    S41 = S41[:int(sys.argv[1])]
import pcbnew
from router.bundle_core import core
from router.bundle_core.__main__ import find_required

NM = 1e6


def designer_exits(nets):
    b = pcbnew.LoadBoard(str(des))
    tr = [(t, b.GetLayerName(t.GetLayer())) for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    out = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            n = pd.GetNetname()
            if n not in nets:
                continue
            p = pd.GetPosition()
            P = (p.x / NM, p.y / NM)
            hit = []
            for t, ly in tr:
                if t.GetNetname() != n:
                    continue
                for e in (t.GetStart(), t.GetEnd()):
                    if math.dist((e.x / NM, e.y / NM), P) < 0.3:
                        hit.append({"layer": ly, "width": round(t.GetWidth() / NM, 4)})
                        break
            vs = [round(math.dist((v.GetPosition().x / NM, v.GetPosition().y / NM), P), 2) for v in vias
                  if v.GetNetname() == n and math.dist((v.GetPosition().x / NM, v.GetPosition().y / NM), P) < 1.0]
            out.setdefault(n, []).append({"pad": pd.GetParentAsString() + "." + pd.GetNumber(), "tracks": hit, "via_within_1mm": vs})
    return out


req = find_required(src)
rows = {}
des_ex = designer_exits(set(S41))
for n in S41:
    core.ONLY_NETS = {n}
    t = time.time()
    lanes, st = core.plan(src, req, 90)
    kinds = [k[5:] for k in st if k.startswith(("e118_", "e119_"))]
    rows[n] = {"exit_kind": kinds[0] if kinds else "none", "laid_alone": bool(lanes),
               "drc_errors": st.get("overlaps"), "vias": len(st.get("vias", [])), "sec": round(time.time() - t, 1),
               "designer": des_ex.get(n),
               "lanes": [{k: ln[k] for k in ("net", "layer", "poly", "width")} for ln in lanes],
               "via_pts": [list(v) for v in st.get("vias", [])]}
    print(n, rows[n]["exit_kind"], rows[n]["laid_alone"], rows[n]["drc_errors"], flush=True)
    json.dump(rows, open(O / f"vip_{TAG}.json", "w"), indent=1)
ok = [r for r in rows.values() if r["exit_kind"] != "none"]
laid = [r for r in rows.values() if r["laid_alone"] and not r["drc_errors"]]
print("exit found", len(ok), "laid clean", len(laid), "of", len(rows))
