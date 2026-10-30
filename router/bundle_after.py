"""E223 (default off, nothing imports it): bundles after the route. Input = a finished Router v40 board; for each planned bundle,
largest first: rip up that bundle's nets, lay the bundle as the planned ribbon with the core (router/core/trunk.py, E214 trunk
mode: --c1 1 rescue, --sv 1 same-net via guard, --minseg, --lock), optionally a short Freerouting run on the bundle's nets that
stay open (--fr-s S, rest fixed), then autopsy + DRC; keep the new copper if opens <= before, no new DRC type count vs the board
before, else restore. One JSON line per bundle on stdout.
Run with /usr/bin/python3 (pcbnew).
usage: bundle_after.py <routed.kicad_pcb> <input.kicad_pcb> <plan.json> <out dir> [--n N] [--only i,j] [--fr-s S]
Out: <out>/final.kicad_pcb (unlocked), <out>/bundles.jsonl, <out>/summary.json"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["E223_VIAS"] = "1"   # the core sees the routed board's vias as obstacles
MAXROOM = int(os.environ.get("E223_MAXROOM", "8"))   # most other nets cut for room
CORE = ["--inner", "1", "--c1", "1", "--sv", "1", "--minseg", "--lock"]
FR_FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--grid-legal", "--dangling-clean"]


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def copy_rules(src, dst):
    for ext in (".kicad_pro", ".kicad_dru"):
        s = Path(src).with_suffix(ext)
        if s.exists() and s.resolve() != Path(dst).with_suffix(ext).resolve():
            shutil.copyfile(s, Path(dst).with_suffix(ext))


def helper(*args):
    """pcbnew edits run in a fresh process: a second LoadBoard after a Remove in the same process breaks."""
    r = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--helper"] + [str(x) for x in args], cwd=ROOT,
                       capture_output=True, text=True)
    import re
    m = re.findall(r"RESULT=(-?\d+)", r.stdout)
    return int(m[-1]) if m else -1


def rip(src, dst, nets):
    nf = Path(str(dst) + ".nets")
    nf.write_text(json.dumps(nets))
    return helper("rip", src, dst, nf)


def _rip(src, dst, nets):
    """nets: {"net": [[ax, ay], [bx, by]]} -> remove only the copper on the cheapest track path between the two pins of each
    net (wires of the same net that go elsewhere stay); a net whose path is not found loses nothing."""
    import heapq
    import pcbnew
    b = pcbnew.LoadBoard(str(src))
    MM = 1e6
    tr = {}
    for t in b.GetTracks():
        tr.setdefault(t.GetNetname(), []).append(t)
    n = 0
    for net, (pa, pb) in nets.items():
        items = tr.get(net, [])
        adj, edge = {}, {}
        for t in items:
            if t.GetClass() == "PCB_VIA":
                continue
            u = (round(t.GetStart().x / 1e3), round(t.GetStart().y / 1e3))
            v = (round(t.GetEnd().x / 1e3), round(t.GetEnd().y / 1e3))
            d = t.GetLength() / MM
            adj.setdefault(u, []).append((v, d))
            adj.setdefault(v, []).append((u, d))
            edge.setdefault((u, v), []).append(t)
            edge.setdefault((v, u), []).append(t)

        def near(p):
            return [k for k in adj if abs(k[0] - p[0] * 1e3) < 150 and abs(k[1] - p[1] * 1e3) < 150]
        src_n, dst_n = near(pa), set(near(pb))
        if not src_n or not dst_n:
            continue
        dist = {k: 0.0 for k in src_n}
        prev = {}
        pq = [(0.0, k) for k in src_n]
        end = None
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, 1e18):
                continue
            if u in dst_n:
                end = u
                break
            for v, w in adj[u]:
                if d + w < dist.get(v, 1e18):
                    dist[v] = d + w
                    prev[v] = u
                    heapq.heappush(pq, (d + w, v))
        if end is None:
            continue
        nodes = {end}
        u = end
        while u in prev:
            for t in edge.get((prev[u], u), []):
                if t.GetClass() != "PCB_VIA":
                    b.Remove(t)
                    n += 1
            u = prev[u]
            nodes.add(u)
        for t in items:
            if t.GetClass() == "PCB_VIA" and (round(t.GetPosition().x / 1e3), round(t.GetPosition().y / 1e3)) in nodes:
                b.Remove(t)
                n += 1
    pcbnew.SaveBoard(str(dst), b)
    copy_rules(src, dst)
    return n


def _strip(src, dst, nets):
    """free board for the path search: every track and via of a net outside `nets` removed."""
    import pcbnew
    b = pcbnew.LoadBoard(str(src))
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() not in nets:
            b.Remove(t)
            n += 1
    pcbnew.SaveBoard(str(dst), b)
    copy_rules(src, dst)
    return n


def _sd(p, q, r, s):
    """distance between segments pq and rs (mm tuples)."""
    def pt(a, b, c):
        dx, dy = c[0] - b[0], c[1] - b[1]
        L = dx * dx + dy * dy
        u = 0.0 if L == 0 else max(0.0, min(1.0, ((a[0] - b[0]) * dx + (a[1] - b[1]) * dy) / L))
        return ((a[0] - b[0] - u * dx) ** 2 + (a[1] - b[1] - u * dy) ** 2) ** 0.5

    def cross(a, b, c, d):
        def o(x, y, z):
            return (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
    if cross(p, q, r, s):
        return 0.0
    return min(pt(p, r, s), pt(q, r, s), pt(r, p, q), pt(s, p, q))


def _room(ripped, laid_free, dst, nets, maxnets):
    """Remove from `ripped` the tracks/vias of other nets that lie within clearance of the copper the core laid for `nets` on the
    free board. Writes dst and dst.rm (the names of the nets cut). Returns the number of nets cut (-1 if over maxnets)."""
    import pcbnew
    MM = 1e6
    bf = pcbnew.LoadBoard(str(laid_free))
    br = pcbnew.LoadBoard(str(ripped))
    try:
        clr = br.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance() / MM
    except Exception:  # noqa: BLE001
        clr = 0.2
    clr = max(clr, 0.2)

    def key(t):
        return (t.GetClass(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetNetname())
    have = {key(t) for t in br.GetTracks() if t.GetNetname() in nets}
    new = []
    for t in bf.GetTracks():
        if t.GetNetname() in nets and key(t) not in have:
            via = t.GetClass() == "PCB_VIA"
            a = (t.GetStart().x / MM, t.GetStart().y / MM)
            e = a if via else (t.GetEnd().x / MM, t.GetEnd().y / MM)
            new.append((via, t.GetLayer(), a, e, (t.GetWidth() if not via else t.GetWidth(t.GetLayer())) / MM / 2))
    cut, names = [], set()
    for t in list(br.GetTracks()):
        if t.GetNetname() in nets:
            continue
        via = t.GetClass() == "PCB_VIA"
        a = (t.GetStart().x / MM, t.GetStart().y / MM)
        e = a if via else (t.GetEnd().x / MM, t.GetEnd().y / MM)
        hw = t.GetWidth() / MM / 2 if not via else t.GetWidth(t.GetLayer()) / MM / 2
        for nv, nl, na, ne, nhw in new:
            if not (via or nv) and nl != t.GetLayer():
                continue
            if _sd(a, e, na, ne) < hw + nhw + clr:
                cut.append(t)
                names.add(t.GetNetname())
                break
    Path(str(dst) + ".rm").write_text(json.dumps(sorted(names)))
    if len(names) > maxnets:
        return -1
    for t in cut:
        br.Remove(t)
    pcbnew.SaveBoard(str(dst), br)
    copy_rules(ripped, dst)
    Path(str(dst) + ".rm").write_text(json.dumps(sorted(names)))
    return len(names)


def unlock(src, dst, nets=None):
    helper("unlock", src, dst)


def _unlock(src, dst):
    import pcbnew
    b = pcbnew.LoadBoard(str(src))
    for t in b.GetTracks():
        if t.IsLocked():
            t.SetLocked(False)
    pcbnew.SaveBoard(str(dst), b)
    copy_rules(src, dst)


def _lock(src, dst):
    import pcbnew
    b = pcbnew.LoadBoard(str(src))
    for t in b.GetTracks():
        t.SetLocked(True)
    pcbnew.SaveBoard(str(dst), b)
    copy_rules(src, dst)
    return 0


def drc(path, out):
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(path)], timeout=900)
    try:
        from collections import Counter
        return dict(Counter(v["type"] for v in json.loads(Path(out).read_text())["violations"]))
    except Exception:  # noqa: BLE001
        return None


def autopsy(board, inp, out):
    sh(["python3", "tools/autopsy.py", "board", str(board), "--input", str(inp), "--json", str(out)], timeout=900)
    return json.loads(Path(out).read_text())


def bundle_mm(board, inp, out):
    sh(["python3", "tools/autopsy.py", "bundles", str(inp), "--routed", str(board), "--json", str(out)], timeout=900)
    d = json.loads(Path(out).read_text())
    return d, {frozenset(x["nets"]): x for x in d["list"]}


def open_nets(a):
    """net names with an open connection (autopsy 'list' rows)."""
    out = set()
    for r in a.get("list", []):
        n = r.get("net") if isinstance(r, dict) else None
        if n:
            out.add(n)
    return out


def fr_cleanup(board, nets, secs, out):
    """short Freerouting run (router.fr_keepout) with only `nets` in the network; rest stays as fixed copper. -> path or None"""
    nf = out.with_suffix(".nets")
    nf.write_text("\n".join(sorted(nets)) + "\n")
    env = dict(os.environ, E201_NETS_FILE=str(nf), PCB_WITH_RULES="1")
    # lock everything already there so Freerouting treats it as fixed
    src = out.with_name(out.stem + "_in.kicad_pcb")
    helper("lock", board, src)
    r = subprocess.run(["uv", "run", "python", "router/escape/e201_bundles_first.py", "stage-a", str(src), str(out), str(nf), str(secs)],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=secs * 3 + 300)
    out.with_suffix(".err").write_text((r.stdout or "")[-1500:] + (r.stderr or "")[-3000:])
    return out if out.exists() else None


def main():
    a = sys.argv[1:]
    if a and a[0] == "--helper":
        if a[1] == "rip":
            print("\nRESULT=%d" % _rip(a[2], a[3], json.loads(Path(a[4]).read_text())))
        elif a[1] == "strip":
            print("\nRESULT=%d" % _strip(a[2], a[3], set(json.loads(Path(a[4]).read_text()))))
        elif a[1] == "room":
            print("\nRESULT=%d" % _room(a[2], a[3], a[4], set(json.loads(Path(a[5]).read_text())), int(a[6])))
        elif a[1] == "unlock":
            _unlock(a[2], a[3])
            print("\nRESULT=0")
        else:
            print("\nRESULT=%d" % _lock(a[2], a[3]))
        return
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--n", "--only", "--fr-s", "--cross-cost", "--max-cut"))]
    routed, inp, planf, out = Path(pos[0]).resolve(), Path(pos[1]).resolve(), Path(pos[2]).resolve(), Path(pos[3])
    nmax = int(a[a.index("--n") + 1]) if "--n" in a else 10 ** 6
    only = [int(x) for x in a[a.index("--only") + 1].split(",")] if "--only" in a else None
    room = "--room" in a
    frs = float(a[a.index("--fr-s") + 1]) if "--fr-s" in a else 0.0
    cross = float(a[a.index("--cross-cost") + 1]) if "--cross-cost" in a else 0.0   # step 3: step surcharge on other nets' copper
    global MAXROOM
    if "--max-cut" in a:
        MAXROOM = int(a[a.index("--max-cut") + 1])
    out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(planf.read_text())
    order = sorted(range(len(plan["bundles"])), key=lambda k: -plan["bundles"][k]["wires"] if isinstance(plan["bundles"][k]["wires"], int)
                   else -len(plan["bundles"][k]["wires"]))
    if only is not None:
        order = [k for k in only]
    order = order[:nmax]
    cur = out / "cur.kicad_pcb"
    shutil.copyfile(routed, cur)
    copy_rules(routed, cur)
    t00 = time.time()
    a0 = autopsy(cur, inp, out / "a_cur.json")
    d0 = drc(cur, out / "drc_cur.json")
    bj0, bm0 = bundle_mm(cur, inp, out / "b_cur.json")
    start = dict(opens=a0["opens"], drc=d0, ours_mm=bj0["ours_mm"], grouped=bj0["ours_vias_grouped"], vias=bj0["ours_vias"])
    log = open(out / "bundles.jsonl", "w")
    acc_n = 0
    for k in order:
        bd = plan["bundles"][k]
        nets = set(bd["nets"])
        key = frozenset(nets)
        t0 = time.time()
        rec = dict(bundle=k, nets=len(nets), wires=bd["wires"] if isinstance(bd["wires"], int) else len(bd["wires"]),
                   ends=[bd["a"], bd["b"]] if "a" in bd else None, opens_before=a0["opens"])
        w = out / f"b{k}"
        w.mkdir(exist_ok=True)
        rec["mm_before"] = bm0.get(key, {}).get("ours_mm")
        rec["grouped_before"] = bm0.get(key, {}).get("ours_vias_grouped")
        ripped, laid = w / "ripped.kicad_pcb", w / "laid.kicad_pcb"
        rec["ripped_items"] = rip(cur, ripped, {n: [bd["ends_a"][i], bd["ends_b"][i]] for i, n in enumerate(bd["nets"])})
        (w / "plan.json").write_text(json.dumps(dict(plan, bundles=[bd])))
        def run_core(src, tag):
            lp = w / (tag + ".kicad_pcb")
            r = sh(["/usr/bin/python3", "router/core/trunk.py", str(src), str(w / "plan.json"), str(lp), str(w / (tag + ".json"))] + CORE, timeout=580)
            if r.returncode or not lp.exists():
                return None, 0, r.stderr[-200:]
            return lp, json.loads((w / (tag + ".json")).read_text())["bundles"][0].get("laid", 0), ""
        laid_p, nlaid, err = run_core(ripped, "laid")
        nwires = rec["wires"]
        cutnets = set()
        if room and (laid_p is None or nlaid < nwires):
            # room for the ribbon: path on a board without the other nets, then rip the other nets' copper that lies on it
            (w / "nets.json").write_text(json.dumps(sorted(nets)))
            helper("strip", ripped, w / "free.kicad_pcb", w / "nets.json")
            if cross:   # the path search sees the routed board's tracks as costed (not hard) obstacles
                os.environ["E223_COSTBOARD"], os.environ["E223_CROSS"] = str(ripped), str(cross)
            fp, nfree, _ = run_core(w / "free.kicad_pcb", "laid_free")
            os.environ.pop("E223_COSTBOARD", None)
            os.environ.pop("E223_CROSS", None)
            rec["laid_free"] = nfree
            if fp is not None and nfree:
                nc = helper("room", ripped, fp, w / "roomed.kicad_pcb", w / "nets.json", MAXROOM)
                rec["room_nets"] = nc
                rec["room_would_cut"] = len(json.loads(Path(str(w / "roomed.kicad_pcb") + ".rm").read_text()))
                if nc < 0:
                    rec["why"] = "over cap"
                if nc >= 0:
                    cutnets = set(json.loads(Path(str(w / "roomed.kicad_pcb") + ".rm").read_text()))
                    lp2, nl2, err2 = run_core(w / "roomed.kicad_pcb", "laid2")
                    if lp2 is not None and nl2 >= nlaid:
                        laid_p, nlaid, err = lp2, nl2, err2
                    else:
                        cutnets = set()
        if laid_p is None:
            rec.update(laid=0, accepted=False, why="core: " + err)
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(json.dumps(rec), flush=True)
            continue
        laid = laid_p
        rec["laid"] = nlaid
        rec["cut_nets"] = sorted(cutnets)
        a1 = autopsy(laid, inp, w / "a_laid.json")
        rec["opens_after_core"] = a1["opens"]
        final = laid
        if frs and (a1["opens"] > a0["opens"] or cutnets):
            secs_ = max(frs, 15.0 * len(cutnets)) if cross else frs
            rec["fr_s"] = secs_
            fr = fr_cleanup(laid, nets | cutnets, secs_, w / "fr.kicad_pcb")
            if fr:
                a2 = autopsy(fr, inp, w / "a_fr.json")
                rec["opens_after_fr"] = a2["opens"]
                dfr = drc(fr, w / "drc_fr.json") if a2["opens"] <= a1["opens"] else None
                rec["fr_new_drc"] = {t: n for t, n in (dfr or {}).items() if n > (d0 or {}).get(t, 0)}
                if dfr is not None and not rec["fr_new_drc"]:   # Freerouting's copper is kept only if it adds no DRC error
                    final, a1 = fr, a2
        rec["opens_after"] = a1["opens"]
        d1 = drc(final, w / "drc.json") if a1["opens"] <= a0["opens"] else None
        newdrc = {t: n - (d0 or {}).get(t, 0) for t, n in (d1 or {}).items() if n > (d0 or {}).get(t, 0)}
        rec["new_drc"] = newdrc
        ok = a1["opens"] <= a0["opens"] and d1 is not None and not newdrc
        bj1, bm1 = bundle_mm(final, inp, w / "b_laid.json") if ok else (None, {})
        rec["mm_after"] = bm1.get(key, {}).get("ours_mm") if ok else None
        rec["grouped_after"] = bm1.get(key, {}).get("ours_vias_grouped") if ok else None
        rec["accepted"] = bool(ok)
        rec["s"] = round(time.time() - t0, 1)
        if ok:
            shutil.copyfile(final, cur)
            copy_rules(final, cur)
            a0, d0, bj0, bm0 = a1, d1, bj1, bm1
            acc_n += 1
        log.write(json.dumps(rec) + "\n")
        log.flush()
        print(json.dumps(rec), flush=True)
    unlock(cur, out / "final.kicad_pcb")
    bj, _ = bundle_mm(out / "final.kicad_pcb", inp, out / "b_final.json")
    summ = dict(start=start, end=dict(opens=a0["opens"], ours_mm=bj["ours_mm"], grouped=bj["ours_vias_grouped"], vias=bj["ours_vias"]),
                accepted=acc_n, tried=len(order), s=round(time.time() - t00, 1))
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
