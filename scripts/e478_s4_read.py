"""E478 s4 reader (informational). usage: python3 scripts/e478_s4_read.py [exp=E478] [tag=s3]
Reads runs/builder/<exp lower>/<tag>/rows.jsonl + the two final boards in work/{A,B}-<board>/routed.kicad_pcb.
Prints per arm: Aleste opens + classes, DRC count by type, bus pair-mm (count-once, from the row), vias on bus nets,
crossers table (nets crossing the bus, from s1.json: routed/open-via/open-other), fix wires + vias surviving (B).
Gate: opens B<=A and <=57, crosser via-class B<=A, pair-mm>=240, no new DRC type. Writes runs/builder/e478/<tag>/read.json."""
import json, subprocess, sys, importlib.util, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
exp = (sys.argv[1] if len(sys.argv) > 1 else "E478"); tag = sys.argv[2] if len(sys.argv) > 2 else "s3"
base = ROOT / "runs/builder" / exp.lower() / tag
sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py"); ap = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
PLAN = ROOT / "data/trunks-e478/1efb10c525127ea8.json"
BUS = ("KK0", "KK1", "KK2")
rows = [json.loads(l) for l in open(base / "rows.jsonl") if l.strip()]
rows = [r for r in rows if "aleste" in r["board"].lower()]
cross = {e[1] for e in json.load(open(ROOT / "runs/builder/e478/s1.json"))["events"]}


def drc_types(board):
    out = base / ("drc-%s.json" % board.parent.name)
    r = subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", str(out), str(board)],
                       capture_output=True, text=True, cwd=ROOT)
    try:
        d = json.load(open(out))
    except Exception:
        return {"err": (r.stderr or r.stdout)[-80:]}
    t = {}
    for v in d.get("violations", []):
        t[v["type"]] = t.get(v["type"], 0) + 1
    return t


res = {}
for r in rows:
    arm = r["arm"]; wd = base / "work" / (arm + "-" + ("aleste" if "aleste" in r["board"].lower() else r["board"]))
    if not (wd / "routed.kicad_pcb").exists():
        cands = list((base / "work").glob(arm + "-*"))
        wd = cands[0] if cands else wd
    out = wd / "routed.kicad_pcb"
    o = {"opens": r.get("opens"), "classes": r.get("classes"), "pair_mm": r.get("pair_mm"), "vias_total": r.get("vias"), "status": r.get("status")}
    if out.exists():
        o["drc"] = drc_types(out)
        b = ap.parse_board(out)
        ids = {i for i, n in enumerate(b["nets"]) if n.endswith(BUS)}
        o["bus_vias"] = sum(1 for v in b.get("vias", []) if v[-1] in ids)
        o["bus_wires"] = sum(1 for t in b["tracks"] if t[6] in ids)
        try:
            a = ap.autopsy(str(out), str(wd / "input.kicad_pcb"))
            cl = {}
            for x in a["list"]:
                if x["net"] in cross:
                    cl[x["class"]] = cl.get(x["class"], 0) + 1
            o["crossers"] = {"nets": len(cross), "open_by_class": cl, "routed": len(cross) - sum(cl.values())}
        except Exception as e:
            o["crossers"] = "err " + str(e)[:60]
        if arm == "B" and PLAN.exists():
            plan = json.load(open(PLAN)); pv = [v for v in plan["vias"]]
            pn = {"/Clocks & CRTC/" + k for k in BUS}
            ps = [s for s in plan["segments"] if s["net"] in pn]
            live = [(t[0], t[1], t[2], t[3]) for t in b["tracks"] if t[6] in ids]
            sv = sum(1 for s in ps if any(max(abs(s["a"][0] - t[0]), abs(s["a"][1] - t[1]), abs(s["b"][0] - t[2]), abs(s["b"][1] - t[3])) < 0.01 or
                                          max(abs(s["a"][0] - t[2]), abs(s["a"][1] - t[3]), abs(s["b"][0] - t[0]), abs(s["b"][1] - t[1])) < 0.01 for t in live))
            vv = [(v[0], v[1]) for v in b.get("vias", []) if v[-1] in ids]
            vs = sum(1 for v in pv if any(math.dist((v["x"], v["y"]), p) < 0.05 for p in vv))
            o["fix_survive"] = {"wires": "%d/%d" % (sv, len(ps)), "vias": "%d/%d" % (vs, len(pv))}
    res[arm] = o
A, B = res.get("A"), res.get("B")
gate = {}
if A and B and A["opens"] is not None and B["opens"] is not None:
    gate["opens_B<=A"] = B["opens"] <= A["opens"]
    gate["opens_B<=57"] = B["opens"] <= 57
    va = (A.get("crossers") or {}).get("open_by_class", {}).get("via", 0) if isinstance(A.get("crossers"), dict) else None
    vb = (B.get("crossers") or {}).get("open_by_class", {}).get("via", 0) if isinstance(B.get("crossers"), dict) else None
    gate["crosser_via_B<=A"] = None if va is None else vb <= va
    pm = sum((B.get("pair_mm") or {}).values())
    gate["pair_mm>=240"] = pm >= 240
    if isinstance(A.get("drc"), dict) and isinstance(B.get("drc"), dict):
        gate["no_new_drc_type"] = not (set(B["drc"]) - set(A["drc"]))
res["gate"] = gate
json.dump(res, open(base / "read.json", "w"), indent=1)
for k in ("A", "B"):
    if res.get(k):
        v = res[k]; print(k, "opens", v["opens"], v["classes"], "pair_mm", v["pair_mm"], "bus vias", v.get("bus_vias"), "wires", v.get("bus_wires"))
        print("  drc", v.get("drc"), "| crossers", v.get("crossers"), "| survive", v.get("fix_survive"))
print("gate", gate)
