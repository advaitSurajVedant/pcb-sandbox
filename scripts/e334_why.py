"""E334 step 3: per lay lane (bundle wire), why its laid copper stops short of the designer's net length. Informational."""
import importlib.util, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)

NEAR = 2.0


def L(ss):
    return sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in ss)


def run(name):
    d = ROOT/"runs/builder/e332"/name
    lay = json.loads((d/"lay.json").read_text())
    des = ap._designer(ROOT, "pcbench__"+name) or ap._designer(ROOT, name)
    dpath = e256_lib.norm_path(des)
    db = ap.parse_board(dpath)
    dseg = ap._segs_by_net(db)
    nets = db["nets"]
    nid = {}
    if isinstance(nets, dict):
        nid = {v: k for k, v in nets.items()}
    dvias = {}
    for v in db["vias"]:
        dvias.setdefault(v[3] if len(v) > 3 else None, []).append(v)
    ob = ap._segs_by_net(ap.parse_board(d/"kept_all.kicad_pcb"))
    # pin positions from the input board
    ib = ap.parse_board(d/"input.kicad_pcb")
    pads = {}
    for p in ib["pads"]:
        pads[(p[0], p[1])] = p
    groups = lay["groups"]
    acc = {}
    for ln in lay["lanes"]:
        g = ln["group"]
        net = ln["net"]
        pts = ln["pts"]
        gi = groups[g]
        ds = dseg.get(net, [])
        Ld = L(ds)
        laid_len = sum(math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1))
        lost = max(0.0, Ld-laid_len)
        # designer vias of this net near either end of the lane
        ends = [pts[0], pts[-1]]
        vs = [v for v in db["vias"] if any(math.hypot(v[0]-e[0], v[1]-e[1]) <= NEAR for e in ends)]
        # designer via anywhere on this net
        if not gi.get("laid"):
            reason = "b_no_path"
            lost = Ld
        else:
            # did the laid lane reach the pins? ends of lane vs lane length given by group run
            reason = "f_layer_change_at_stop" if vs else "a_by_design_trunk_only"
        a = acc.setdefault(g, dict(part="-".join(gi.get("parts", [])), wires=0, Ldes=0.0, Llane=0.0, lost=0.0, reason=reason, run_mm=gi.get("run_mm"), grp_laid=gi.get("laid"), dvia_near=0))
        a["wires"] += 1; a["Ldes"] += Ld; a["Llane"] += laid_len; a["lost"] += lost; a["dvia_near"] += len(vs)
        if reason.startswith("f") and not a["reason"].startswith("b"):
            a["reason"] = reason
    tot = {}
    for a in acc.values():
        tot[a["reason"]] = tot.get(a["reason"], 0) + a["lost"]
    rows = sorted(acc.values(), key=lambda a: -a["lost"])
    out = {"totals_mm": {k: round(v, 1) for k, v in tot.items()},
           "groups": [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in a.items()} for a in rows]}
    (ROOT/"runs/builder/e334"/(name+".why.json")).write_text(json.dumps(out))
    print(name, out["totals_mm"])
    for a in out["groups"][:7]:
        print(a["part"], "w", a["wires"], "Ldes", a["Ldes"], "lane", a["Llane"], "run", a["run_mm"], "laid", a["grp_laid"], "dvia_near", a["dvia_near"], a["reason"])


for n in sys.argv[1:]:
    run(n)
