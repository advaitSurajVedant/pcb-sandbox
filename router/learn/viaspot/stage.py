"""E233: the via-spot stage. After Router v40's route, on a board left with via-cause opens (tools/autopsy.py's own classes):
the E125 model's top spot (copper channels zeroed, as E228) on each via-cause open becomes a layer-change via in a copy of the
input; the copy is routed again with the same route function; the new board is kept only if it is legal (shorts and DRC errors
do not rise, no new DRC type) with fewer opens, else v40's board stays.
Default off: router/fr_keepout/__main__.py calls it only with PCB_E233=1 (PCB_E233_SHARE = the share of the budget the re-route gets, default 0.4)."""
from __future__ import annotations

import collections
import importlib.util
import re
import shutil
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SHARE = 0.4


def _autopsy():
    if "autopsy" in sys.modules:
        return sys.modules["autopsy"]
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["autopsy"] = m
    sp.loader.exec_module(m)
    return m


def via_opens(routed, inp):
    """The autopsy's open connections: [{net,a,b,width,class,...}]."""
    return _autopsy().autopsy(str(routed), str(inp))["list"]


def model_sites(routed, inp, opens):
    """The model's top spot per via-cause open: [{net,x,y,size,drill,open_a,open_b}]. Size/drill: the board's commonest via."""
    A = _autopsy()
    from router.finish import grouped_vias as G
    from router.learn.viaspot import chooser as C, data as D, e228_measure as M
    opens = [o for o in opens if o["class"] == "via"]
    b = A.parse_board(str(routed))
    rules = dict(A.board_rules(str(inp), None, routed=b))
    rules["clearance"] = G.effective_clearance(str(routed), str(inp), rules["clearance"])
    nl = len(b["layers"])
    idx = {n: i for i, n in enumerate(b["nets"])}
    pads_of = {}
    for p in b["pads"]:
        if p[7]:
            pads_of.setdefault(p[7], []).append(p)
    cnt = collections.Counter((v[2], v[3]) for v in b["vias"])
    size, drill = cnt.most_common(1)[0][0] if cnt else (0.8, 0.4)
    fields, out = {}, []
    orig = D.crop

    def patched(F_, k_, win):
        t = orig(F_, k_, win)
        return M.zero(t[0], "copper0"), t[1], t[2]
    for o in opens:
        k = idx.get(o["net"])
        pa = A._pad_at(pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(pads_of.get(k, ()), *o["b"])
        if k is None or pa is None or pb is None:
            continue
        w = round(o["width"], 3)
        if w not in fields:
            fields[w] = G.Field(b, rules, w)
        c = G.Conn(o, k, pa, pb, G.pad_layers(pa, nl), G.pad_layers(pb, nl))
        try:
            D.crop = patched
            t = C.chooser(fields[w], k, c.a, c.b, G._band(c), 1, None, c)
        except Exception:  # noqa: BLE001
            t = None
        finally:
            D.crop = orig
        if t:
            out.append(dict(net=o["net"], x=round(float(t[0][1]), 4), y=round(float(t[0][2]), 4), size=size, drill=drill, open_a=o["a"], open_b=o["b"]))
    return out


def write_input(inp, sites, work):
    """Copy the input (+ .kicad_pro/.kicad_dru) to work/ and append one through via per legal site (E204/E228 filter). Returns (path, offered, dropped)."""
    from router.fr_keepout import e204_vias as V
    A = _autopsy()
    inp, work = Path(inp), Path(work)
    work.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), work / ("input" + ext))
    txt = (work / "input.kicad_pcb").read_text()
    ib = A.parse_board(str(work / "input.kicad_pcb"))
    ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
    rules = A.board_rules(str(inp), None)
    clr = max(float(rules["clearance"]), 0.25) + 0.02
    edge = float(rules.get("edge_clearance", 0.3))
    mind, minv = V._pro_min(work / "input.kicad_pro")
    V.EDGES[:] = []
    placed, lines, dropped = [], [], 0
    for s in sites:
        if s["net"] not in ids:
            continue
        dr = max(s["drill"], mind)
        sz = max(s["size"], minv, dr + 0.26)
        if not V._legal(s["x"], s["y"], sz / 2, s["net"], ib["pads"], ib["nets"], placed, clr, ib["bbox"], edge):
            dropped += 1
            continue
        placed.append((s["x"], s["y"], sz / 2))
        lines.append('\t(via (at %.4f %.4f) (size %s) (drill %s) (layers "F.Cu" "B.Cu") (net %d) (uuid "%s"))\n' % (s["x"], s["y"], sz, dr, ids[s["net"]], uuid.uuid4()))
    i = txt.rstrip().rfind(")")
    (work / "input.kicad_pcb").write_text(txt[:i].rstrip("\n") + "\n" + "".join(lines) + ")\n")
    return work / "input.kicad_pcb", len(lines), dropped


def via_stage(route_fn, out, inp, deadline, seed=0):
    """route_fn(inp, out, budget_s, seed). deadline: a time.monotonic() value. Replaces `out` only if the new board is legal with fewer opens."""
    from router.fr_keepout import last_pass
    t0 = time.monotonic()
    out, inp = Path(out), Path(inp)
    info = {"ran": False}
    opens = via_opens(out, inp)
    nv = sum(1 for o in opens if o["class"] == "via")
    info["via_opens"] = nv
    if not nv:
        return info
    sites = model_sites(out, inp, opens)
    work = out.parent / "e233"
    cin, offered, dropped = write_input(inp, sites, work)
    info.update(sites=len(sites), offered=offered, dropped_illegal=dropped)
    left = deadline - time.monotonic()
    if offered == 0 or left < 120:
        info["skipped"] = "no site" if offered == 0 else "no time"
        return info
    cout = work / "routed.kicad_pcb"
    route_fn(str(cin), str(cout), left, seed)
    info["ran"] = True
    if not cout.exists():
        return info
    before, _, bt0 = last_pass._score(out, inp)
    after, _, bt1 = last_pass._score(cout, inp)
    new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    ok = after[0] <= before[0] and after[2] <= before[2] and after[1] < before[1] and not new_types
    info.update(before=list(before), after=list(after), new_types=new_types, kept=bool(ok))
    if ok:
        shutil.copyfile(cout, out)
        if cout.with_suffix(".kicad_pro").exists():
            shutil.copyfile(cout.with_suffix(".kicad_pro"), out.with_suffix(".kicad_pro"))
    info["s"] = round(time.monotonic() - t0, 1)
    return info
