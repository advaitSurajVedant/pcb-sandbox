"""E227: copy the designer's copper of every net in the 8.5 bundles onto the stripped input board (default-off tool).
usage: python3 router/e227_handoff.py <input.kicad_pcb> <reference.kicad_pcb> <out.kicad_pcb> <fix|free> [report.json]
Run with /usr/bin/python3 (pcbnew). Prints one JSON line."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def bundle_nets(inp):
    spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["autopsy"] = m
    spec.loader.exec_module(m)
    r = m.bundles_only(inp)
    nets = set()
    for b in r["list"]:
        nets.update(b["nets"])
    return nets, r["bundles"], r["wires"]


def copy(inp, ref, out, mode, rep=None):
    import pcbnew
    nets, nb, nw = bundle_nets(inp)
    bi = pcbnew.LoadBoard(str(inp))
    br = pcbnew.LoadBoard(str(ref))
    nt, nv = 0, 0
    ref_t = {n: [0, 0] for n in nets}
    for t in br.GetTracks():
        n = t.GetNetname()
        if n not in nets:
            continue
        ni = bi.FindNet(n)
        if ni is None:
            continue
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
        c.SetLocked(mode == "fix")
        bi.Add(c)
        if t.Type() == pcbnew.PCB_VIA_T:
            nv += 1
            ref_t[n][1] += 1
        else:
            nt += 1
            ref_t[n][0] += 1
    pcbnew.SaveBoard(str(out), bi)
    # copy the project file (rules) beside the output
    for ext in (".kicad_pro", ".kicad_dru"):
        s = Path(inp).with_suffix(ext)
        if s.exists():
            Path(out).with_suffix(ext).write_bytes(s.read_bytes())
    res = dict(bundles=nb, bundle_wires=nw, nets=len(nets), tracks=nt, vias=nv, mode=mode)
    if rep:
        Path(rep).write_text(json.dumps(dict(res, per_net=ref_t), indent=1))
    return res


def verify(fixed, routed):
    """Every track/via of the fixed input is still in the routed board (same layer, ends, net) and still locked."""
    import pcbnew

    def keys(path):
        out = {}
        for t in pcbnew.LoadBoard(str(path)).GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T:
                k = ("v", t.GetPosition().x, t.GetPosition().y, t.GetNetname())
            else:
                e = sorted([(t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)])
                k = ("t", t.GetLayer(), tuple(e), t.GetNetname())
            out[k] = t.IsLocked()
        return out
    f, r = keys(fixed), keys(routed)
    locked = {k for k, v in f.items() if v}
    return dict(copied_locked=len(locked), missing=sum(k not in r for k in locked),
                unlocked_after=sum(k in r and not r[k] for k in locked), routed_total=len(r))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--verify":
        print(json.dumps(verify(a[1], a[2])))
        sys.exit(0)
    print(json.dumps(copy(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else None)))
