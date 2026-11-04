"""E334: per bundle, designer sbs mm vs lay (kept_all) sbs mm, lost mm split by reason. Informational."""
import importlib.util, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)


def sbs(s1, s2, pitch, same_layer=True, scale=1.0, cosmin=0.94, clearance=0.15, step=0.25):
    tot = 0.0
    for s in s1:
        L = math.hypot(s[2]-s[0], s[3]-s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2]-s[0])/L, (s[3]-s[1])/L
        dmax = scale*max(0.6, 2.5*(s[4]+clearance), 1.2*pitch)
        cand = [o for o in s2 if (o[5] == s[5] or not same_layer)]
        n = max(1, int(L/step))
        for k in range(n):
            px, py = s[0]+ux*(k+.5)*L/n, s[1]+uy*(k+.5)*L/n
            for o in cand:
                Lo = math.hypot(o[2]-o[0], o[3]-o[1])
                if Lo < 1e-6 or abs(ux*(o[2]-o[0])/Lo+uy*(o[3]-o[1])/Lo) < cosmin:
                    continue
                if ap._pt_seg(px, py, o) <= dmax:
                    tot += L/n
                    break
    return tot


def length(ss):
    return sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in ss)


def run(name):
    d = ROOT/"runs/builder/e332"/name
    inp = d/"input.kicad_pcb"
    lay = d/"kept_all.kicad_pcb"
    des = ap._designer(ROOT, "pcbench__"+name) or ap._designer(ROOT, name)
    bi = ap.parse_board(inp)
    seg = ap.ratsnest(bi, max_pads=5000)
    bundles = ap.find_bundles(bi, str(inp), seg)
    ob = ap._segs_by_net(ap.parse_board(lay))
    db = ap._segs_by_net(ap.parse_board(e256_lib.norm_path(des)))
    rows = []
    for bd in bundles:
        nets = bd["nets"]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        R = dict(a=bd["a"], b=bd["b"], wires=bd["wires"], D=0, O=0, notlaid=0, layer=0, gap=0, path=0, short=0)
        dlayers = set()
        for i in range(len(nets)-1):
            n1, n2 = nets[i], nets[i+1]
            D = sbs(db.get(n1, []), db.get(n2, []), pp)
            if D <= 0:
                continue
            for n in (n1, n2):
                dlayers |= {s[5] for s in db.get(n, [])}
            O = sbs(ob.get(n1, []), ob.get(n2, []), pp) if ob.get(n1) and ob.get(n2) else 0
            R["D"] += D
            R["O"] += min(O, D)
            lost = max(0, D-O)
            if lost <= 0:
                continue
            if not ob.get(n1) or not ob.get(n2):
                R["notlaid"] += lost
                continue
            Ol = sbs(ob[n1], ob[n2], pp, same_layer=False)
            Og = sbs(ob[n1], ob[n2], pp, same_layer=False, scale=4.0)
            lay_ = min(max(0, Ol-O), lost)
            gap_ = min(max(0, Og-max(O, Ol)), lost-lay_)
            rest = lost-lay_-gap_
            sh = min(rest, max(0, D-min(length(ob[n1]), length(ob[n2]))))
            R["layer"] += lay_
            R["gap"] += gap_
            R["short"] += sh
            R["path"] += rest-sh
        R["dlayers"] = len(dlayers)
        R["Ldes"] = sum(length(db.get(n, [])) for n in nets)
        R["Llay"] = sum(length(ob.get(n, [])) for n in nets)
        rows.append({k: (round(v, 1) if isinstance(v, float) else v) for k, v in R.items()})
    T = {k: round(sum(r[k] for r in rows), 1) for k in ("D", "O", "notlaid", "layer", "gap", "path", "short")}
    rows.sort(key=lambda r: -(r["D"]-r["O"]))
    (ROOT/"runs/builder/e334"/(name+".json")).write_text(json.dumps({"total": T, "bundles": rows}))
    print(name, T)
    print("bundle      wires  D     O    notlaid layer gap path short dlay")
    for r in rows[:6]:
        print(f'{r["a"]}-{r["b"]}'[:11].ljust(11), r["wires"], r["D"], r["O"], r["notlaid"], r["layer"], r["gap"], r["path"], r["short"], r["dlayers"], "Ldes", r["Ldes"], "Llay", r["Llay"])
    one = sum(1 for r in rows if r["D"] > 0 and r["dlayers"] <= 1)
    print("designer bundles on one layer:", one, "of", sum(1 for r in rows if r["D"] > 0))


for n in sys.argv[1:]:
    run(n)
