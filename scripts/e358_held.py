import json, glob, pcbnew


def norm(l):
    if l == "Front" or l.startswith("F.Cu"):
        return "F.Cu"
    if l == "Back" or l.startswith("B.Cu"):
        return "B.Cu"
    return l


for b in sorted(glob.glob("runs/builder/e358/*/r*")):
    plan = json.load(open("router/e358/" + b.split("/")[3] + "/plan.json"))
    bd = pcbnew.LoadBoard(b + "/routed.kicad_pcb")
    L = {}
    for t in bd.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            n = t.GetNetname()
            l = norm(bd.GetLayerName(t.GetLayer()))
            L.setdefault(n, {})
            L[n][l] = L[n].get(l, 0) + t.GetLength() / 1e6
    sig = lambda d: {k: v for k, v in d.items() if k in ("F.Cu", "B.Cu")}
    ok = sum(1 for n, l in plan.items() if n in L and sig(L[n]) and max(sig(L[n]), key=sig(L[n]).get) == l)
    print(b.split("/")[3][:10], b[-2:], "held", len(plan), "routed", sum(1 for n in plan if n in L), "majority_on_designer_layer", ok)
