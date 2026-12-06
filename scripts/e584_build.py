"""E584: build the 3 diagnostic layouts + P0 each. Output runs/e584/arms/<arm>/placed.kicad_pcb (+ sidecars) and
runs/e584/arms.json. Text edits only (no pcbnew save); pcbnew is read-only (courtyard centre).
Arms: bobc-turned (E581 picked layout, U2,U3,U4,DS3,DS4 turned 180 about courtyard centre),
      exg-u1-des / exg-u1-ours (placer state0 with U1 fixed at the designer's / our picked pose).
usage: python3 scripts/e584_build.py [bobc|exg|all]"""
import json, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")

V = Path("runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2")
BOBC, EXG = "bobc_matrix_clock", "OpenHardwareExG_Shield_OpenHardwareExG_Shield"
OUT = Path("runs/e584/arms")
SIDE = (".kicad_pro", ".kicad_dru", ".designer.json", ".required.json", ".layout.json")
TURN = ["U2", "U3", "U4", "DS3", "DS4"]


def blocks(text):
    """[(start, end, ref)] of top-level footprint blocks (paren matching)."""
    out = []
    for m in re.finditer(r"\n\t\((?:footprint|module) ", text):
        s = m.start() + 1
        d = 0
        i = s
        while True:
            c = text[i]
            if c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    break
            i += 1
        blk = text[s:i + 1]
        r = re.search(r'\(property "Reference" "([^"]*)"', blk) or re.search(r'\(fp_text reference "?([^"\s)]*)', blk)
        out.append((s, i + 1, r.group(1) if r else ""))
    return out


def set_at(text, ref, x=None, y=None, dang=0.0):
    for s, e, r in blocks(text):
        if r != ref:
            continue
        blk = text[s:e]
        m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        ox, oy, oa = float(m.group(1)), float(m.group(2)), float(m.group(3) or 0)
        nx, ny = (ox if x is None else x), (oy if y is None else y)
        na = (oa + dang) % 360
        new = "\n\t\t(at %s %s %s)" % (("%.6f" % nx).rstrip("0").rstrip("."), ("%.6f" % ny).rstrip("0").rstrip("."),
                                      ("%.6f" % na).rstrip("0").rstrip("."))
        blk = blk[:m.start()] + new + blk[m.end():]
        if dang:  # pad angles in the file include the footprint's rotation
            def at_fix(pm):  # every child at (pads, properties, texts): angle follows the part, added if missing
                a = (float(pm.group(3) or 0) + dang) % 360
                return "(at %s %s %s)" % (pm.group(1), pm.group(2), ("%.6f" % a).rstrip("0").rstrip("."))
            k = m.start() + len(new)
            blk = blk[:k] + re.sub(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", at_fix, blk[k:])
        return text[:s] + blk + text[e:], (ox, oy, oa)
    raise KeyError(ref)


def court_centre(path, ref):
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    fp = b.FindFootprintByReference(ref)
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    ps = fp.GetCourtyard(layer)
    if ps.OutlineCount() > 0:
        bb = ps.BBox()
        src = "courtyard"
    else:
        bb = fp.GetBoundingBox(False)
        src = "bbox"
    c = bb.Centre()
    return c.x / 1e6, c.y / 1e6, src


def copy_side(src_stem, dst_stem):
    for ext in SIDE:
        p = Path(str(src_stem) + ext)
        if p.exists():
            shutil.copyfile(p, str(dst_stem) + ext)


def p0(inp, placed, fixed):
    from eval import placement
    r = placement.check(inp, placed, fixed)
    return {"P0_ok": bool(r["P0_ok"]), "reasons": [str(x)[:200] for x in r["reasons"][:6]]}


def build_bobc():
    d = OUT / "bobc-turned"; d.mkdir(parents=True, exist_ok=True)
    srcp = Path("runs/e581/out/r1") / BOBC / "placed.kicad_pcb"
    text = srcp.read_text()
    info = {}
    for ref in TURN:
        cx, cy, src = court_centre(srcp, ref)
        text, (ox, oy, oa) = set_at(text, ref, None, None, 0.0)  # read origin
        nx, ny = 2 * cx - ox, 2 * cy - oy
        text, _ = set_at(text, ref, nx, ny, 180.0)
        info[ref] = {"centre": [round(cx, 3), round(cy, 3), src], "from": [ox, oy, oa], "to": [round(nx, 4), round(ny, 4), (oa + 180) % 360]}
    (d / "placed.kicad_pcb").write_text(text)
    copy_side(srcp.with_suffix(""), d / "placed")
    S = V / BOBC / "place"
    return d, info, S / "input.kicad_pcb", S / "fixed.json"


def pose(text, ref):
    for st, e, r in blocks(text):
        if r == ref:
            blk = text[st:e]
            m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
            u = re.search(r'\(uuid "([^"]*)"', blk).group(1)
            return float(m.group(1)), float(m.group(2)), float(m.group(3) or 0), u
    raise KeyError(ref)


def build_exg(name, which, nudge=(0.0, 0.0)):
    """placer state0 (= the picked layout's setting, sha-identical) with U1 fixed at the designer's or our picked pose."""
    S = V / EXG / "place"
    d = OUT / name; d.mkdir(parents=True, exist_ok=True)
    inp_text = (S / "input.kicad_pcb").read_text()
    ours = pose((S.parent / "placed.kicad_pcb").read_text(), "U1")
    x, y, rot, uuid = ours
    if which == "des":
        x, y, rot, _ = pose((Path("data/boards/placement") / EXG / "reference.kicad_pcb").read_text(), "U1")
    x, y = x + nudge[0], y + nudge[1]
    cur = pose(inp_text, "U1")
    inp_text, _ = set_at(inp_text, "U1", x, y, (rot - cur[2]) % 360)  # pad angles follow the part rotation
    (d / "input.kicad_pcb").write_text(inp_text)
    copy_side(S / "input", d / "input")
    fx = json.load(open(S / "fixed.json"))
    fx["fixed"].append({"uuid": uuid, "ref": "U1", "footprint": "U1", "reason": "e584 pinned"})
    json.dump(fx, open(d / "fixed.json", "w"))
    from router.e292_launch import VARIANTS
    flags = dict(VARIANTS)["state0"]
    cmd = [sys.executable, "-m", "router.place.placer", str(d / "input.kicad_pcb"), str(d / "fixed.json"),
           str(d / "placed.kicad_pcb"), "--budget-s", "120"] + flags
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    copy_side(S / "placed", d / "placed")
    return d, {"U1_to": [x, y, rot], "U1_ours": list(ours[:3]), "placer_rc": r.returncode, "tail": r.stderr[-200:]}, S / "input.kicad_pcb", S / "fixed.json"


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    res = {}
    if what in ("bobc", "all"):
        d, info, inp, fixed = build_bobc()
        res["bobc-turned"] = {"moves": info, "p0": p0(inp, d / "placed.kicad_pcb", fixed)}
    for nm, w in (("exg-u1-des", "des"), ("exg-u1-ours", "ours")):
        if what in ("exg", "all"):
            tries = [(0.0, 0.0)]
            if w == "des":  # the designer's own pose may fail P0 (fiducial): nudge <= 1 mm, smallest first
                tries += sorted([(a * 0.25, b * 0.25) for a in range(-4, 5) for b in range(-4, 5) if (a, b) != (0, 0)],
                                key=lambda t: (t[0] ** 2 + t[1] ** 2, t))
            for nd in tries:
                d, info, inp, fixed = build_exg(nm, w, nd)
                pl = d / "placed.kicad_pcb"
                res[nm] = {**info, "nudge": nd, "p0": p0(inp, pl, fixed) if pl.is_file() else None}
                if res[nm]["p0"] and res[nm]["p0"]["P0_ok"]:
                    break
    Path("runs/e584").mkdir(exist_ok=True)
    json.dump(res, open("runs/e584/arms_%s.json" % what, "w"), indent=1)
    print(json.dumps(res)[:1800])
