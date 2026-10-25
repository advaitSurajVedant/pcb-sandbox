"""E077 bus-ceiling test job (a test, not a version). Nothing in Router v40 changes.
Per board, three arms; the board is the plan input of E074 (placed, rule files) with the designer's copper
(runs/fixtures/<id>/raw.kicad_pcb) grafted back where an arm keeps it:
  arm 0  all copper stripped, Router v40 (Freerouting step frozen: the V40 flags of router.bundle_core).
         On dev-v2 boards the stored e11 routed board is reused if it is on disk (--rerun0 forces a run).
  arm 1  keep only the designer's bus wires: nets whose tracks run side by side (same layer, parallel within 3 x the
         track pitch, 5 mm or more in total) in groups of 3 or more nets; Router v40 routes the rest.
  arm 2  keep all designer copper except the nets arm 0 leaves open; Router v40 routes those (upper bound).
Pre-laid copper reaches Freerouting the same way E074's hand-off did: it is in the input file.
usage: python3 router/e077_ceiling.py [--dry] [--boards a,b] [--budget 600] [--jobs 6] [--tag name] [--rerun0]
  (system python3: pcbnew lives there; Freerouting is started through `uv run` as the E074 hand-off does)
Output: runs/builder/e077/<tag>/rows.jsonl and runs/builder/e077/<tag>.json; one summary line on stdout.
Row: board, arm, opens, shorts, clearance, errors, seconds, kept_share (kept designer track length / all), kept_nets,
bus_nets, bus_groups, open_nets_arm0, placement_mismatch (footprints that moved between the input and the designer)."""
import json
import math
import os
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PLAN = ROOT / "runs/builder/e074/plan.json"
OUT = ROOT / "runs/builder/e077"
FIX = ROOT / "runs/fixtures"
STORED = ROOT / "runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2"
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]  # = router.bundle_core.__main__.V40 (checked in --dry)
NM = 1e6
ARMS = [0, 1, 2, 3]  # --arms 0,1 skips the arm-2 route
EXTRA = []  # --extra-flags "--board-rules" appends router flags (E082: Router v48); default unchanged
PITCH_X, MIN_LEN, MIN_NETS = 3.0, 5.0, 3


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def fixture_id(row):
    n = row["board"]
    if n.startswith("pcbench__"):
        n = n[len("pcbench__"):]
    p = Path(row["input"]).parent
    if row["set"] == "A":
        n = p.name  # suite folder names are the fixture ids
    return n if (FIX / n / "raw.kicad_pcb").is_file() else None


def unique_rows(rows):
    seen, out = set(), []
    for r in rows:
        f = fixture_id(r)
        if f is None or f in seen:
            continue
        seen.add(f)
        out.append(dict(r, fixture=f))
    return out


# ---------------------------------------------------------------- copper analysis (pcbnew, system python)
def segs_of(b):
    """[(net, layer, x1, y1, x2, y2, width_mm)] for tracks and arcs (arcs by their chord)."""
    out = []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            continue
        s, e = t.GetStart(), t.GetEnd()
        out.append((t.GetNetname(), t.GetLayer(), s.x / NM, s.y / NM, e.x / NM, e.y / NM, t.GetWidth() / NM,
                    t.GetLength() / NM))
    return out


def bus_nets(segs, clearance):
    """Nets in groups of >= 3 whose tracks run side by side. Parallel (<= 4 deg), centre-line gap <= 3 x pitch,
    overlap along the line summed per net pair and layer >= MIN_LEN mm. Returns (set(nets), groups)."""
    cell = 4.0
    grid = defaultdict(list)
    for i, s in enumerate(segs):
        if not s[0]:
            continue
        x0, x1 = sorted((s[2], s[4]))
        y0, y1 = sorted((s[3], s[5]))
        for cx in range(int(x0 // cell) - 1, int(x1 // cell) + 2):
            for cy in range(int(y0 // cell) - 1, int(y1 // cell) + 2):
                grid[(s[1], cx, cy)].append(i)
    ov = defaultdict(float)
    done = set()
    for ids in grid.values():
        for a in range(len(ids)):
            for c in range(a + 1, len(ids)):
                i, j = ids[a], ids[c]
                if (i, j) in done:
                    continue
                done.add((i, j))
                s, t = segs[i], segs[j]
                if s[0] == t[0]:
                    continue
                dx, dy = s[4] - s[2], s[5] - s[3]
                L = math.hypot(dx, dy)
                ex, ey = t[4] - t[2], t[5] - t[3]
                M = math.hypot(ex, ey)
                if L < 0.2 or M < 0.2:
                    continue
                ux, uy = dx / L, dy / L
                if abs(ux * ey - uy * ex) / M > math.sin(math.radians(4)):
                    continue
                pitch = (s[6] + t[6]) / 2 + clearance
                # perpendicular gap of t's endpoints to s's line, and overlap along s's direction
                gap = (abs((t[2] - s[2]) * uy - (t[3] - s[3]) * ux) + abs((t[4] - s[2]) * uy - (t[5] - s[3]) * ux)) / 2
                if gap > PITCH_X * pitch:
                    continue
                p1, p2 = sorted(((t[2] - s[2]) * ux + (t[3] - s[3]) * uy, (t[4] - s[2]) * ux + (t[5] - s[3]) * uy))
                o = min(L, p2) - max(0.0, p1)
                if o > 0:
                    ov[(min(s[0], t[0]), max(s[0], t[0]), s[1])] += o
    adj = defaultdict(set)
    pair = defaultdict(float)
    for (a, b, _l), o in ov.items():
        pair[(a, b)] += o
    for (a, b), o in pair.items():
        if o >= MIN_LEN:
            adj[a].add(b)
            adj[b].add(a)
    seen, groups = set(), []
    for n in adj:
        if n in seen:
            continue
        comp, st = set(), [n]
        while st:
            x = st.pop()
            if x in comp:
                continue
            comp.add(x)
            st.extend(adj[x] - comp)
        seen |= comp
        if len(comp) >= MIN_NETS:
            groups.append(sorted(comp))
    return {n for g in groups for n in g}, groups


FO_ZONE_MM = 3.0  # E106: fan-out zone without a via = this far along the copper from the pad


def fan_split(designer, nets):
    """E106. For each bus net in `nets`: split the designer's copper into the fan-out zone of each pad (from the pad
    along its copper to the first via; FO_ZONE_MM along it when no via is met) and the rest. Returns (fo, tr, stats):
    lists of unattached copies of tracks/vias; a track cut by the 3 mm limit is cut in two (zone part, rest)."""
    import pcbnew
    fo, tr = [], []
    st = dict(pads=0, pads_no_via=0)
    by_net = defaultdict(list)
    for t in designer.GetTracks():
        if t.GetNetname() in nets:
            by_net[t.GetNetname()].append(t)
    pads = defaultdict(list)
    for f in designer.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() in nets:
                pads[pd.GetNetname()].append(pd)

    def key(pt):
        return (round(pt.x / 1e4), round(pt.y / 1e4))  # 10 um buckets
    for n in nets:
        items = by_net[n]
        trk = [t for t in items if t.GetClass() != "PCB_VIA"]
        vias = {key(v.GetPosition()): v for v in items if v.GetClass() == "PCB_VIA"}
        at = defaultdict(list)  # node -> [(track index, other end point, other key)]
        for i, t in enumerate(trk):
            at[key(t.GetStart())].append(i)
            at[key(t.GetEnd())].append(i)
        zone = {}  # track index -> (start point of the covered part, covered mm from the start) or "all"
        zvia = set()
        for pd in pads[n]:
            st["pads"] += 1
            roots = [i for i, t in enumerate(trk) if t.GetLayer() in pd.GetLayerSet().Seq() and
                     (pd.HitTest(t.GetStart()) or pd.HitTest(t.GetEnd()))]
            # unlimited walk to vias
            seen, order, found = {}, [], False
            stack = []
            for i in roots:
                t = trk[i]
                a = t.GetStart() if pd.HitTest(t.GetStart()) else t.GetEnd()
                stack.append((i, key(a), 0.0))
            while stack:
                i, k0, d0 = stack.pop()
                if i in seen:
                    continue
                t = trk[i]
                ks, ke = key(t.GetStart()), key(t.GetEnd())
                k1 = ke if k0 == ks else ks
                seen[i] = (k0, d0)
                order.append(i)
                L = t.GetLength() / NM
                if k1 in vias:
                    found = True
                    zvia.add(k1)
                    continue
                for j in at[k1]:
                    stack.append((j, k1, d0 + L))
            if found:
                for i in order:
                    zone[i] = "all"
            else:
                st["pads_no_via"] += 1
                for i in order:
                    k0, d0 = seen[i]
                    cover = FO_ZONE_MM - d0
                    if cover <= 0 or zone.get(i) == "all":
                        continue
                    zone[i] = (k0, min(cover, trk[i].GetLength() / NM), zone.get(i))
        for i, t in enumerate(trk):
            z = zone.get(i)
            if z is None:
                tr.append(t.Duplicate())
            elif z == "all":
                fo.append(t.Duplicate())
            else:
                k0, cover, _ = z
                L = t.GetLength() / NM
                if cover >= L - 1e-6 or t.GetClass() == "PCB_ARC":
                    fo.append(t.Duplicate())
                    continue
                s_, e_ = t.GetStart(), t.GetEnd()
                a, b_ = (s_, e_) if key(s_) == k0 else (e_, s_)
                f = cover / L
                m = pcbnew.VECTOR2I(int(a.x + (b_.x - a.x) * f), int(a.y + (b_.y - a.y) * f))
                c1, c2 = t.Duplicate(), t.Duplicate()
                c1.SetStart(a); c1.SetEnd(m)
                c2.SetStart(m); c2.SetEnd(b_)
                fo.append(c1)
                tr.append(c2)
        for k, v in vias.items():
            (fo if k in zvia else tr).append(v.Duplicate())
    return fo, tr, st


def prep_arms(fixture, inp, outdir, arms, open_nets):
    """pcbnew side: write outdir/arm<k>/input.kicad_pcb for each requested arm; returns the info dict."""
    import pcbnew
    src = Path(inp)
    designer = pcbnew.LoadBoard(str(FIX / fixture / "raw.kicad_pcb"))
    base = pcbnew.LoadBoard(str(src))
    pos = {f.GetReference(): (f.GetPosition().x, f.GetPosition().y) for f in designer.GetFootprints()}
    mism = sum(1 for f in base.GetFootprints()
               if f.GetReference() in pos and abs(pos[f.GetReference()][0] - f.GetPosition().x) +
               abs(pos[f.GetReference()][1] - f.GetPosition().y) > 1000)
    clr = 0.2
    try:
        clr = designer.GetDesignSettings().m_MinClearance / NM or 0.2
    except Exception:  # noqa: BLE001
        pass
    segs = segs_of(designer)
    total = sum(s[7] for s in segs) or 1.0
    bus, groups = bus_nets(segs, clr)
    all_nets = {s[0] for s in segs if s[0]}
    for t in designer.GetTracks():
        if t.GetNetname():
            all_nets.add(t.GetNetname())
    keep = {0: set(), 1: bus, 2: all_nets - set(open_nets or []), 7: bus, 8: bus}
    info = dict(placement_mismatch=mism, bus_nets=len(bus), bus_groups=len(groups), designer_track_mm=round(total))
    for k in arms:
        d = Path(outdir) / f"arm{k}"
        d.mkdir(parents=True, exist_ok=True)
        b = pcbnew.LoadBoard(str(src))  # fresh copy (stripped input + zones, footprints, outline)
        for t in list(b.GetTracks()):
            b.Remove(t)
        if k in (7, 8):  # E106: FO keeps the fan-out zones of the bus nets, TR keeps the rest of their copper
            fo, tr, st7 = fan_split(designer, bus)
            sel = fo if k == 7 else tr
            kept_len, kept_vias, kept_segs, kept_nets = 0.0, 0, 0, set()
            for c in sel:
                c.SetNetCode(b.GetNetcodeFromNetname(c.GetNetname()))
                b.Add(c)
                kept_nets.add(c.GetNetname())
                if c.GetClass() == "PCB_VIA":
                    kept_vias += 1
                else:
                    kept_segs += 1
                    kept_len += c.GetLength() / NM
            b.Save(str(d / "input.kicad_pcb"))
            for ext in (".kicad_pro", ".kicad_dru"):
                r = src.parent / ("input" + ext)
                if r.is_file():
                    shutil.copyfile(r, d / ("input" + ext))
            info[f"arm{k}"] = dict(kept_share=round(kept_len / total, 3), kept_nets=len(kept_nets),
                                   kept_segments=kept_segs, kept_vias=kept_vias, **st7)
            continue
        netcodes = {n: b.GetNetcodeFromNetname(n) for n in keep[k]}
        kept_len = 0.0
        kept_nets = set()
        for t in designer.GetTracks():
            n = t.GetNetname()
            if n in keep[k] and netcodes.get(n, 0) > 0:
                c = t.Duplicate()
                c.SetNetCode(netcodes[n])
                b.Add(c)
                kept_nets.add(n)
                if t.GetClass() != "PCB_VIA":
                    kept_len += t.GetLength() / NM
        b.Save(str(d / "input.kicad_pcb"))
        for ext in (".kicad_pro", ".kicad_dru"):
            r = src.parent / ("input" + ext)
            if r.is_file():
                shutil.copyfile(r, d / ("input" + ext))
        info[f"arm{k}"] = dict(kept_share=round(kept_len / total, 3), kept_nets=len(kept_nets))
    info["bus_group_sizes"] = sorted((len(g) for g in groups), reverse=True)[:8]
    return info


CORE_S = 150  # E086 arm 3: seconds of budget given to the bundle core alone (core uses 25% of what it is given: 600)


def prep3(fixture, inp, outdir, core_budget=600, name="arm3", pen=""):
    """E086 arm 3 (pcbnew side): run our bundle core alone (--core-only) on arm0/input (all copper stripped), keep
    only its tracks and vias on the nets arm 1 keeps (the designer's bus nets), write arm3/input.kicad_pcb.
    Returns core_bus_nets_laid, bus_nets, core_seconds, core_track_mm, designer_track_mm (same nets)."""
    import pcbnew
    core_budget = int(core_budget)
    designer = pcbnew.LoadBoard(str(FIX / fixture / "raw.kicad_pcb"))
    clr = designer.GetDesignSettings().m_MinClearance / NM or 0.2
    segs = segs_of(designer)
    bus, groups = bus_nets(segs, clr)
    d = Path(outdir) / name
    d.mkdir(parents=True, exist_ok=True)
    a0 = Path(outdir) / "arm0" / "input.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        r = Path(outdir) / "arm0" / ("input" + ext)
        if r.is_file():
            shutil.copyfile(r, d / ("core" + ext))
            shutil.copyfile(r, d / ("input" + ext))
    t0 = time.monotonic()
    env = dict(os.environ)
    if pen:  # E098: the corridor network steers the core's corridors (arm 3L), w fixed on the dry
        env.update(PCB_E098_PEN=pen, PCB_E098_W=os.environ.get("PCB_E098_W", "3"))
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(a0), str(d / "core.kicad_pcb"),
                        str(core_budget), "0", "--core-only"], capture_output=True, text=True, cwd=ROOT,
                       timeout=core_budget + 300, env=env)
    secs = round(time.monotonic() - t0, 1)
    (d / "core.log").write_text("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "Debug:" not in x)[-3000:])
    b = pcbnew.LoadBoard(str(d / "core.kicad_pcb"))
    laid, mm = set(), 0.0
    for t in list(b.GetTracks()):
        n = t.GetNetname()
        if n in bus:
            laid.add(n)
            if t.GetClass() != "PCB_VIA":
                mm += t.GetLength() / NM
        else:
            b.Remove(t)
    b.Save(str(d / "input.kicad_pcb"))
    dmm = sum(s[7] for s in segs if s[0] in bus)
    res = dict(core_bus_nets_laid=len(laid), bus_nets=len(bus), core_seconds=secs, core_track_mm=round(mm),
               designer_track_mm=round(dmm), core_rc=r.returncode)
    (d / "info.json").write_text(json.dumps(res))  # stdout is shared with swig leak chatter
    return res


def open_net_names(drc_json):
    d = json.loads(Path(drc_json).read_text())
    names = set()
    for u in d.get("unconnected_items", []):
        for it in u.get("items", []):
            s = it.get("description", "")
            if "[" in s and "]" in s:
                names.add(s[s.index("[") + 1:s.rindex("]")])
                break
    return sorted(names)


def drc(pcb, out):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                    "--output", str(out), str(pcb)], capture_output=True, text=True, timeout=900)
    d = json.loads(Path(out).read_text())
    c = Counter(v["type"] for v in d["violations"])
    return dict(c), len(d.get("unconnected_items", []))


def route(d, budget):
    """Router v40 on d/input.kicad_pcb -> d/out.kicad_pcb (the E074 hand-off call, the same flags)."""
    t0 = time.monotonic()
    r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                        str(d / "out.kicad_pcb"), str(int(budget)), "0"] + V40 + EXTRA,
                       capture_output=True, text=True, cwd=ROOT, timeout=budget + 600,
                       env={k: v for k, v in os.environ.items() if k != "DISPLAY"})  # no X: Java runs headless
    (d / "run.log").write_text(r.stdout[-3000:] + "\n" + r.stderr[-3000:])
    return round(time.monotonic() - t0), r.returncode


def measure(row, arm, d, secs, rc, extra):
    for ext in (".kicad_pro", ".kicad_dru"):  # the DRC reads the rules next to the board, as the scorer does
        if (d / ("input" + ext)).is_file():
            shutil.copyfile(d / ("input" + ext), d / ("out" + ext))
    res = dict(board=row["board"], arm=arm, seconds=secs, rc=rc, **extra)
    out = d / "out.kicad_pcb"
    try:
        c, unc = drc(out, d / "drc.json")
        res.update(opens=unc, shorts=c.get("shorting_items", 0), clearance=c.get("clearance", 0),
                   errors=sum(c.values()))
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:300]
    return res


def prep_sub(row, wd, arms, open_nets):
    """Run prep_arms in the pcbnew python (this very interpreter when it has pcbnew); returns its info dict."""
    r = subprocess.run(["/usr/bin/python3", __file__, "--prep", row["fixture"], str(ROOT / row["input"]), str(wd),
                        ",".join(map(str, arms)), json.dumps(open_nets or [])], capture_output=True, text=True,
                       cwd=ROOT)
    return json.loads(r.stdout.strip().splitlines()[-1])


def run_board(row, tag, budget, rerun0, skip_route=False):
    wd = OUT / tag / row["board"]
    wd.mkdir(parents=True, exist_ok=True)
    rows = []
    info = prep_sub(row, wd, [0, 1], [])
    base = dict(placement_mismatch=info["placement_mismatch"], bus_nets=info["bus_nets"],
                bus_groups=info["bus_groups"])
    # arm 0: stored Router v40 result if on disk, else a run
    stored = STORED / row["board"] / "s0" / "routed.kicad_pcb"
    d0 = wd / "arm0"
    if stored.is_file() and not rerun0:
        shutil.copyfile(stored, d0 / "out.kicad_pcb")
        secs, rc = 0, 0
    elif skip_route:
        secs, rc = 0, -1
    else:
        secs, rc = route(d0, budget)
    r0 = measure(row, 0, d0, secs, rc, dict(base, kept_share=0.0, source="stored" if secs == 0 and rc == 0 else "run"))
    rows.append(r0)
    open0 = open_net_names(d0 / "drc.json") if (d0 / "drc.json").is_file() else []
    r0["open_nets_arm0"] = len(open0)
    if 3 in ARMS:
        p3 = subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]),
                             str(wd)], capture_output=True, text=True, cwd=ROOT)
        i3 = json.loads((wd / "arm3" / "info.json").read_text())
        if skip_route:
            rows.append(dict(board=row["board"], arm=3, dry=True, **i3))
            return rows
        d3 = wd / "arm3"
        secs, rc = route(d3, budget)
        rows.append(measure(row, 3, d3, secs, rc, dict(base, **i3)))
    if 4 in ARMS:  # E098 arm 3L = arm 3 with the corridor network steering the core
        pen = wd / "pen.npz"
        mj = wd / "pen.json"
        subprocess.run(["/usr/bin/python3", "-m", "router.learn.corridor.pencache", "extract",
                        str(wd / "arm0" / "input.kicad_pcb"), str(mj)], capture_output=True, text=True, cwd=ROOT)
        subprocess.run(["uv", "run", "python", "-m", "router.learn.corridor.pencache", "netpens", str(mj),
                        "runs/builder/e076/train/t1/model.pt", str(pen)], capture_output=True, text=True, cwd=ROOT)
        subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]), str(wd),
                        "600", "arm3L", str(pen)], capture_output=True, text=True, cwd=ROOT)
        i3 = json.loads((wd / "arm3L" / "info.json").read_text())
        if skip_route:
            rows.append(dict(board=row["board"], arm="3L", dry=True, **i3))
            return rows
        d3 = wd / "arm3L"
        secs, rc = route(d3, budget)
        rows.append(measure(row, "3L", d3, secs, rc, dict(base, **i3)))
    if 5 in ARMS:  # E100 arm 3O = arm 3 with each bus forced onto the designer's layer (PCB_E100_ORACLE_LAYER=1)
        subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]), str(wd),
                        "600", "arm3O"], capture_output=True, text=True, cwd=ROOT,
                       env=dict(os.environ, PCB_E100_ORACLE_LAYER="1"))
        i3 = json.loads((wd / "arm3O" / "info.json").read_text())
        if skip_route:
            rows.append(dict(board=row["board"], arm="3O", dry=True, **i3))
            return rows
        d3 = wd / "arm3O"
        secs, rc = route(d3, budget)
        rows.append(measure(row, "3O", d3, secs, rc, dict(base, **i3)))
    if 6 in ARMS:  # E104 arm 3OS = arm 3O + E103 pad vias + E104 staggered fan-out (via steps out along the stub)
        subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]), str(wd),
                        "600", "arm3OS"], capture_output=True, text=True, cwd=ROOT,
                       env=dict(os.environ, PCB_E100_ORACLE_LAYER="1", PCB_E103_PADVIA="1", PCB_E104_STAGGER="1"))
        i3 = json.loads((wd / "arm3OS" / "info.json").read_text())
        if skip_route:
            rows.append(dict(board=row["board"], arm="3OS", dry=True, **i3))
            return rows
        d3 = wd / "arm3OS"
        secs, rc = route(d3, budget)
        rows.append(measure(row, "3OS", d3, secs, rc, dict(base, **i3)))
    for k7 in (7, 8):  # E106 arms FO (7) and TR (8): designer bus copper in / outside the pad fan-out zones
        if k7 not in ARMS:
            continue
        i7 = prep_sub(row, wd, [k7], [])[f"arm{k7}"]
        d7 = wd / f"arm{k7}"
        if skip_route:  # dry: DRC of the kept copper alone = clashes with our rules
            try:
                for ext in (".kicad_pro", ".kicad_dru"):
                    if (d7 / ("input" + ext)).is_file():
                        shutil.copyfile(d7 / ("input" + ext), d7 / ("probe" + ext))
                shutil.copyfile(d7 / "input.kicad_pcb", d7 / "probe.kicad_pcb")
                c, _ = drc(d7 / "probe.kicad_pcb", d7 / "drc_dry.json")
                i7.update(clash=c.get("clearance", 0), dry_shorts=c.get("shorting_items", 0))
            except Exception as e:  # noqa: BLE001
                i7["drc_error"] = repr(e)[:200]
            rows.append(dict(board=row["board"], arm=("FO" if k7 == 7 else "TR"), dry=True,
                             bus_nets=info["bus_nets"], **i7))
        else:
            secs, rc = route(d7, budget)
            rows.append(measure(row, "FO" if k7 == 7 else "TR", d7, secs, rc, dict(base, **i7)))
    if skip_route and (7 in ARMS or 8 in ARMS) and 1 not in ARMS:
        return rows
    if skip_route:
        info2 = prep_sub(row, wd, [2], open0)
        rows.append(dict(board=row["board"], arm=1, dry=True, **info["arm1"], **base))
        rows.append(dict(board=row["board"], arm=2, dry=True, **info2["arm2"], **base))
        return rows
    if 1 not in ARMS:
        return rows
    d1 = wd / "arm1"
    secs, rc = route(d1, budget)
    rows.append(measure(row, 1, d1, secs, rc, dict(base, **info["arm1"])))
    if open0 and 2 in ARMS:
        info2 = prep_sub(row, wd, [2], open0)
        d2 = wd / "arm2"
        secs, rc = route(d2, budget)
        rows.append(measure(row, 2, d2, secs, rc, dict(base, **info2["arm2"], open_nets_arm0=len(open0))))
    else:
        rows.append(dict(board=row["board"], arm=2, skipped="arm 0 has no opens", opens=0, shorts=0))
    return rows


def main():
    if "--prep3" in sys.argv:
        i = sys.argv.index("--prep3")
        print(json.dumps(prep3(*sys.argv[i + 1:i + 7])))
        return
    if "--prep" in sys.argv:  # pcbnew-side helper: prints one JSON line
        i = sys.argv.index("--prep")
        fx, inp, wd, arms, opens = sys.argv[i + 1:i + 6]
        print(json.dumps(prep_arms(fx, inp, wd, [int(a) for a in arms.split(",")], json.loads(opens))))
        return
    rows = unique_rows(json.load(open(PLAN)))
    sel = arg("--boards")
    if sel:
        rows = [r for r in rows if r["board"] in sel.split(",")]
    tag = arg("--tag", "dry" if "--dry" in sys.argv else "run")
    budget = int(arg("--budget", "600"))
    jobs = int(arg("--jobs", "6"))
    rerun0 = "--rerun0" in sys.argv
    EXTRA.extend((arg("--extra-flags") or "").split())
    ARMS[:] = [int(a) for a in (arg("--arms") or "0,1,2").split(",")]
    dry = "--dry" in sys.argv
    if dry:
        from router.bundle_core import __main__ as bc
        assert bc.V40 == V40, "V40 flags drifted"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / tag).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(1 if dry else jobs) as ex:
        out = list(ex.map(lambda r: run_board(r, tag, budget, rerun0, dry), rows))
    flat = [x for rr in out for x in rr]
    with open(OUT / tag / "rows.jsonl", "w") as f:
        for x in flat:
            f.write(json.dumps(x) + "\n")
    summ = dict(boards=len(rows), rows=len(flat))
    for k in (0, 1, 2, 3, "3L", "3O", "FO", "TR"):
        a = [x for x in flat if x["arm"] == k and "opens" in x]
        summ[f"arm{k}"] = dict(n=len(a), clean=sum(1 for x in a if x.get("opens") == 0 and not x.get("errors")),
                               opens=sum(x["opens"] for x in a), shorts=sum(x.get("shorts", 0) for x in a))
    json.dump(dict(summary=summ, rows=flat), open(OUT / (tag + ".json"), "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
