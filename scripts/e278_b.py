"""E278 step 3 part A: split a3 mm by pin zone / laid group / unlaid / none; J5-RN4/RN5 wires. Informational."""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
src = (HERE / "e273_d2.py").read_text()
head = src.split("res = {}")[0]
head = head.replace('cls = ("a2" if owner[nn] == i else "a3") if nn in owner else "a1"',
                    'cls = ("a2" if owner[nn] == i else "a3") if nn in owner else "a1"; blk = owner.get(nn)')
head = head.replace("cls = None\n                    other", "cls = None; blk = None\n                    other")
head = head.replace("out.append((cls, w))", "out.append((cls, w, i, blk, n1, px, py))")
head = head.replace("Path(__file__)", "Path(HERE_FILE)")
g = {"__name__": "e278b", "HERE_FILE": str(HERE / "e273_d2.py")}
exec(compile(head, "e273_head", "exec"), g)
S, ap, E, NM = g["S"], g["ap"], g["E"], g["NM"]
import pcbnew, e278_a as A
ROOT = g["ROOT"]
det = json.load(open(ROOT / "runs/builder/e278/a.json"))
L = ["# E278 step 3 part A (informational): a3 mm on E270 alone boards by class. pin = sample within 1.5 mm of a pad of either end part; laid = bundle's group laid by search; unlaid; none = bundle in no group"]
out = {}
for pre, name in (("karabas", "pcbench__karabas-nano_karabas-nano-revB"), ("srambo", "pcbench__srambo_1_srambo_1")):
    only, _ = g["same_side"](name)
    inp = E / name / "s0/input.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    al = next(p for p in E.iterdir() if pre in p.name) / "s0/alone_in.kicad_pcb"
    pb = pcbnew.LoadBoard(str(al))
    pal = ap.parse_board(Path(al))
    bundles2 = ap.find_bundles(pal, str(al), ap.ratsnest(pal, max_pads=5000))
    groups, _m = A.groups_of(pb, bundles2)
    order = sorted(groups, key=lambda gg: -sum(bundles2[i]["wires"] for i in gg))
    det_r = next(d for d in det if d["board"] == pre)["groups_detail"]
    assert len(order) == len(det_r)
    laid_b = set(); gid = {}
    for k, (gg, d) in enumerate(zip(order, det_r)):
        for i in gg:
            gid[i] = k
            if d["laid"]:
                laid_b.add(i)
    pads = {}
    for p in pb.GetPads():
        pads.setdefault(p.GetParentFootprint().GetReference(), []).append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6))
    b = ap.parse_board(E / name / "s0/routed.kicad_pcb")
    NM.clear(); NM.update(dict(enumerate(b["nets"])))
    on = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    nid = {x: i for i, x in enumerate(b["nets"])}
    sm = g["samples"](bundles, S.build_grid(b), ap._segs_by_net(b), on, nid, only, len(b["layers"]))
    cl = {"pin": 0.0, "laid": 0.0, "unlaid": 0.0, "none": 0.0}
    j5 = dict(cl)
    a3 = 0
    for cls, w, i, blk, n1, px, py in sm:
        if cls != "a3":
            continue
        a3 += w
        bd = bundles[i]
        near = any(math.hypot(px - x, py - y) < 1.5 for r in (bd["a"], bd["b"]) for x, y in pads.get(r, []))
        c = "pin" if near else ("laid" if i in laid_b else "unlaid" if i in gid else "none")
        cl[c] += w
        if "J5" in (bd["a"], bd["b"]) and {bd["a"], bd["b"]} & {"RN4", "RN5"}:
            j5[c] += w
    L.append(f"- {pre}: a3 total {a3:.0f}; classes {json.dumps({k: round(v) for k, v in cl.items()})}; J5-RN4/5 wires {json.dumps({k: round(v) for k, v in j5.items()})}")
    sg = ap._segs_by_net(b)
    for bd in bundles:
        if "J5" in (bd["a"], bd["b"]) and {bd["a"], bd["b"]} & {"RN4", "RN5"}:
            for nm, ea, eb in zip(bd["nets"], bd["ends_a"], bd["ends_b"]):
                ln = sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in sg.get(nm, []))
                L.append(f"    {bd['a']}-{bd['b']} {nm}: routed {ln:.1f} mm, straight {math.hypot(ea[0]-eb[0], ea[1]-eb[1]):.1f}")
    out[pre] = dict(a3=a3, cl=cl, j5=j5)
L.append("Designer a3 at J5 pair: not measured here.")
Path(ROOT / "runs/builder/e278/b.json").write_text(json.dumps(out))
Path(ROOT / "runs/builder/e278/b_raw.md").write_text("\n".join(L) + "\n")
print("\n".join(L)[:3000])
