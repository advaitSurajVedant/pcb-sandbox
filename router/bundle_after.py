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
    r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(src), str(out), str(int(secs)), "0"] + FR_FLAGS,
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=secs * 3 + 300)
    return out if out.exists() else None


def main():
    a = sys.argv[1:]
    if a and a[0] == "--helper":
        if a[1] == "rip":
            print("\nRESULT=%d" % _rip(a[2], a[3], json.loads(Path(a[4]).read_text())))
        elif a[1] == "unlock":
            _unlock(a[2], a[3])
            print("\nRESULT=0")
        else:
            print("\nRESULT=%d" % _lock(a[2], a[3]))
        return
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--n", "--only", "--fr-s"))]
    routed, inp, planf, out = Path(pos[0]).resolve(), Path(pos[1]).resolve(), Path(pos[2]).resolve(), Path(pos[3])
    nmax = int(a[a.index("--n") + 1]) if "--n" in a else 10 ** 6
    only = [int(x) for x in a[a.index("--only") + 1].split(",")] if "--only" in a else None
    frs = float(a[a.index("--fr-s") + 1]) if "--fr-s" in a else 0.0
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
        r = sh(["/usr/bin/python3", "router/core/trunk.py", str(ripped), str(w / "plan.json"), str(laid), str(w / "core.json")] + CORE, timeout=580)
        if r.returncode or not laid.exists():
            rec.update(laid=0, accepted=False, why="core: " + r.stderr[-200:])
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(json.dumps(rec), flush=True)
            continue
        cj = json.loads((w / "core.json").read_text())["bundles"][0]
        rec["laid"] = cj.get("laid")
        a1 = autopsy(laid, inp, w / "a_laid.json")
        rec["opens_after_core"] = a1["opens"]
        final = laid
        if frs and a1["opens"] > a0["opens"]:
            fr = fr_cleanup(laid, nets, frs, w / "fr.kicad_pcb")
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
