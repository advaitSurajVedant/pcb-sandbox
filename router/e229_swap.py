"""E229: one-bundle swap inputs on P8000 (default-off tool). Run with /usr/bin/python3 (pcbnew).
Sn = stripped input + the designer's copper of every bundle net (locked), except the nets of bundle n, which take OUR core's
copper (locked, from the E216 ALL input). A net used by two bundles (a pin row shared by two bundles) moves as a whole net.
usage: e229_swap.py build [--only n] [--out runs/builder/e229]   # S1..S13 + copy.json per swap, prints one JSON line each
       e229_swap.py table [--out ...]                            # static per-bundle table -> <out>/static.json, static.md
       e229_swap.py --verify <fixed.kicad_pcb> <routed.kicad_pcb>  (same as e227_handoff --verify)
Copy DRC (kicad-cli, against the input alone) is run by the 'drc' command: e229_swap.py drc [--only n]."""
import importlib.util
import json
import math
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "P8000_WDC_Emulator_P8000_WDC_Emulator"
INP = ROOT / f"runs/structure-freeze/dev-v2-rs2/pcbench__{NAME}/input.kicad_pcb"
DES = ROOT / f"runs/fixtures/{NAME}/raw.kicad_pcb"
OURS = ROOT / "runs/builder/e216/p_ALL_0/input.kicad_pcb"


def bundles():
    spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["autopsy"] = m
    spec.loader.exec_module(m)
    return m.bundles_only(str(INP))["list"]


def clone(pcbnew, bi, t, ni, lock):
    ty = t.Type()
    if ty == pcbnew.PCB_VIA_T:
        c = pcbnew.PCB_VIA(bi)
        c.SetViaType(t.GetViaType())
        c.SetPosition(t.GetPosition())
        c.SetWidth(t.GetWidth())
        c.SetDrill(t.GetDrill())
        c.SetLayerPair(t.TopLayer(), t.BottomLayer())
    elif ty == pcbnew.PCB_ARC_T:
        c = pcbnew.PCB_ARC(bi)
        c.SetStart(t.GetStart())
        c.SetEnd(t.GetEnd())
        c.SetMid(t.GetMid())
        c.SetWidth(t.GetWidth())
        c.SetLayer(t.GetLayer())
    else:
        c = pcbnew.PCB_TRACK(bi)
        c.SetStart(t.GetStart())
        c.SetEnd(t.GetEnd())
        c.SetWidth(t.GetWidth())
        c.SetLayer(t.GetLayer())
    c.SetNet(ni)
    c.SetLocked(lock)
    bi.Add(c)
    return ty == pcbnew.PCB_VIA_T


def build_one(n, bl, out, boards):
    """n: 1-based bundle id; boards: (designer, ours) loaded pcbnew boards. Returns the report dict."""
    import pcbnew
    br, bo = boards
    swap = set(bl[n - 1]["nets"])
    allnets = set()
    for b in bl:
        allnets.update(b["nets"])
    bi = pcbnew.LoadBoard(str(INP))
    cnt = dict(des=[0, 0], ours=[0, 0])
    for src, key, pick in ((br, "des", lambda nm: nm in allnets and nm not in swap), (bo, "ours", lambda nm: nm in swap)):
        for t in src.GetTracks():
            nm = t.GetNetname()
            if not pick(nm):
                continue
            ni = bi.FindNet(nm)
            if ni is None:
                continue
            cnt[key][clone(pcbnew, bi, t, ni, True)] += 1
    d = out / f"S{n}"
    d.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(d / "input.kicad_pcb"), bi)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = INP.with_suffix(ext)
        if s.exists():
            (d / f"input{ext}").write_bytes(s.read_bytes())
    shared = sorted(nm for nm in swap if any(nm in b["nets"] for j, b in enumerate(bl) if j != n - 1))
    rep = dict(swap=n, swap_nets=sorted(swap), shared_nets_with_other_bundles=shared,
               designer_tracks=cnt["des"][0], designer_vias=cnt["des"][1],
               ours_tracks=cnt["ours"][0], ours_vias=cnt["ours"][1],
               copy_tracks=cnt["des"][0] + cnt["ours"][0], copy_vias=cnt["des"][1] + cnt["ours"][1])
    (d / "copy.json").write_text(json.dumps(dict(rep, per_net={nm: 0 for nm in allnets}), indent=1))
    return rep


def drc_types(path, o):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(o),
                    str(path)], capture_output=True, text=True, timeout=900)
    j = json.load(open(o))
    from collections import Counter
    return Counter(v["type"] for v in j["violations"])


# ---- static table -------------------------------------------------------
def seglen(t):
    return math.hypot(t.GetEnd().x - t.GetStart().x, t.GetEnd().y - t.GetStart().y) / 1e6


def net_copper(board, nets):
    import pcbnew
    out = {nm: dict(segs=[], vias=[]) for nm in nets}
    for t in board.GetTracks():
        nm = t.GetNetname()
        if nm not in out:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            out[nm]["vias"].append((t.GetPosition().x / 1e6, t.GetPosition().y / 1e6))
        else:
            a, b = t.GetStart(), t.GetEnd()
            out[nm]["segs"].append((a.x / 1e6, a.y / 1e6, b.x / 1e6, b.y / 1e6, t.GetLayer()))
    return out


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])


def cross(p, q, r, s):
    return ccw(p, r, s) != ccw(q, r, s) and ccw(p, q, r) != ccw(p, q, s)


def pdist(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy)


def static(out, boards):
    import pcbnew
    bl = bundles()
    br, bo = boards
    pads = []
    for fp in br.GetFootprints():
        for p in fp.Pads():
            pads.append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6, p.GetNetname()))
    allnets = {nm for b in bl for nm in b["nets"]}
    cd, co = net_copper(br, allnets), net_copper(bo, allnets)
    lname = {pcbnew.F_Cu: "F", pcbnew.B_Cu: "B"}
    rows = []
    for i, b in enumerate(bl):
        nets = b["nets"]
        row = dict(bundle=i + 1, a=b["a"], b=b["b"], wires=b["wires"], order=b["order"])
        for tag, cu in (("des", cd), ("ours", co)):
            laid = [nm for nm in nets if cu[nm]["segs"]]
            length = sum(math.hypot(s[2] - s[0], s[3] - s[1]) for nm in nets for s in cu[nm]["segs"])
            vias = [v for nm in nets for v in cu[nm]["vias"]]
            # vias in rows: a via with another via of another net of this bundle within 2 mm
            inrow = 0
            for nm in nets:
                for v in cu[nm]["vias"]:
                    if any(math.hypot(v[0] - w[0], v[1] - w[1]) <= 2.0 for nm2 in nets if nm2 != nm for w in cu[nm2]["vias"]):
                        inrow += 1
            layers = {nm: "".join(sorted({lname.get(s[4], str(s[4])) for s in cu[nm]["segs"]})) for nm in nets}
            # other-net pads within 0.5 mm of this bundle's copper, other nets' straight lines (wires of other bundles) crossed
            near = set()
            for nm in nets:
                for s in cu[nm]["segs"]:
                    for p in pads:
                        if p[2] not in nets and pdist(p, s[:2], s[2:4]) <= 0.5:
                            near.add((round(p[0], 2), round(p[1], 2)))
            crossed = 0
            for j, ob in enumerate(bl):
                if j == i:
                    continue
                for k in range(len(ob["nets"])):
                    if ob["nets"][k] in nets:
                        continue
                    p, q = ob["ends_a"][k], ob["ends_b"][k]
                    if any(cross(p, q, s[:2], s[2:4]) for nm in nets for s in cu[nm]["segs"]):
                        crossed += 1
            row[tag] = dict(laid=len(laid), len_mm=round(length, 1), vias=len(vias), vias_in_rows=inrow, layers=layers,
                            pads_near=len(near), lines_crossed=crossed)
        d, o = row["des"], row["ours"]
        row["layer_same"] = sum(d["layers"][nm] == o["layers"][nm] and d["layers"][nm] != "" for nm in nets)
        row["len_ratio"] = round(o["len_mm"] / d["len_mm"], 2) if d["len_mm"] else None
        rows.append(row)
    (out / "static.json").write_text(json.dumps(rows, indent=1))
    hd = "| B | a-b | wires | laid d/o | same layer | len d/o mm (ratio) | vias d/o | in rows d/o | pads<0.5 d/o | lines crossed d/o |"
    md = [hd, "|" + "---|" * 10]
    for r in rows:
        d, o = r["des"], r["ours"]
        md.append(f"| {r['bundle']} | {r['a']}-{r['b']} | {r['wires']} | {d['laid']}/{o['laid']} | {r['layer_same']} | "
                  f"{d['len_mm']}/{o['len_mm']} ({r['len_ratio']}) | {d['vias']}/{o['vias']} | {d['vias_in_rows']}/{o['vias_in_rows']} | "
                  f"{d['pads_near']}/{o['pads_near']} | {d['lines_crossed']}/{o['lines_crossed']} |")
    (out / "static.md").write_text("\n".join(md) + "\n")
    return rows


def arg(a, k, dflt=None):
    return a[a.index(k) + 1] if k in a else dflt


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--verify":
        sys.path.insert(0, str(ROOT / "router"))
        from e227_handoff import verify
        print(json.dumps(verify(a[1], a[2])))
        sys.exit(0)
    import pcbnew
    out = Path(arg(a, "--out", ROOT / "runs/builder/e229"))
    out.mkdir(parents=True, exist_ok=True)
    only = arg(a, "--only")
    boards = (pcbnew.LoadBoard(str(DES)), pcbnew.LoadBoard(str(OURS)))
    if a[0] == "table":
        static(out, boards)
        print("ok")
        sys.exit(0)
    bl = bundles()
    for n in ([int(only)] if only else range(1, len(bl) + 1)):
        if a[0] == "build":
            print(json.dumps(build_one(n, bl, out, boards)), flush=True)
        elif a[0] == "drc":
            bf = out / "drc_base.json"
            if not bf.exists():
                bf.write_text(json.dumps(dict(drc_types(INP, out / "drc_base_raw.json"))))
            base = json.load(open(bf))
            cur = dict(drc_types(out / f"S{n}" / "input.kicad_pcb", out / f"S{n}" / "drc_copy.json"))
            new = {k: v - base.get(k, 0) for k, v in cur.items() if v - base.get(k, 0)}
            r = dict(swap=n, drc=cur, new_vs_input=new)
            print(json.dumps(r), flush=True)
