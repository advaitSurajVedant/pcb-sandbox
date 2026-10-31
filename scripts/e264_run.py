"""E264 step 1 (informational): one bus at a time after v40. usage: python3 scripts/e264_run.py <tag> [fr_budget_s] [max_bundles]
Start = runs/builder/e261/<tag>/ctl/final.kicad_pcb (v40 seed 0). Per bundle (largest designer mm first): rip the bundle's
wires + other nets' wires in the corridor, other copper netless (locked obstacle), Freerouting routes stand-in + ripped nets,
split, merge back, accept iff opens/DRC not worse and kept mm rises. Rows: runs/builder/e264/<tag>/rows.jsonl"""
import json, math, shutil, subprocess, sys, os
from pathlib import Path
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib, e255_split as e5  # noqa: E402
import e258_build as B  # noqa: E402

ap = B.ap
MM, TO = pcbnew.FromMM, pcbnew.ToMM
GRAVE = []
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--retry-left"]


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def pdist(p, h):
    """distance of point to convex polygon h (0 inside)"""
    n = len(h)
    if n == 0:
        return 1e9
    inside = n >= 3 and all(((h[(i + 1) % n][0] - h[i][0]) * (p[1] - h[i][1]) - (h[(i + 1) % n][1] - h[i][1]) * (p[0] - h[i][0])) >= 0 for i in range(n))
    if inside:
        return 0.0
    best = 1e9
    for i in range(n):
        a, b = h[i], h[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    return best


def seg_near(a, b, h, r):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25))
    return any(pdist((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n), h) <= r for k in range(n + 1))


def drc(path, out):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(out), str(path)],
                   capture_output=True, text=True, cwd=ROOT)
    try:
        j = json.loads(Path(out).read_text())
        return len(j["violations"]), len(j.get("unconnected_items", []))
    except Exception:
        return -1, -1


def kept(name, f):
    x = e5.run(name, rt_override=f)
    return round(sum(q["K"] for q in x.get("rows", [])), 1)


def opens(f):
    return len(ap.ratsnest(ap.parse_board(f), max_pads=5000))


def main(tag, frb=120, maxb=99):
    name = "pcbench__" + tag
    base = ROOT / "runs/builder/e264" / tag
    base.mkdir(parents=True, exist_ok=True)
    s0 = e5.RUN / name / "s0"
    src = e256_lib.norm_path(s0 / "input.kicad_pcb")
    bi = ap.parse_board(src)
    seg = ap.ratsnest(bi, max_pads=5000)
    bundles = ap.find_bundles(bi, str(src), seg, min_size=2)
    des = ap.parse_board(e256_lib.norm_path(ap._designer(ROOT, name)))
    db = ap._segs_by_net(des)
    pads_of = {}
    for p in bi["pads"]:
        if p[7]:
            pads_of.setdefault(bi["nets"][p[7]], []).append(p)
    owner, order = {}, []
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    for i, bd in enumerate(bundles):
        nets = [n for n in bd["nets"] if n and len(pads_of.get(n, [])) == 2 and owner[n] == i]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        D = sum(ap._side_by_side(db.get(a), db.get(b), pitch=pp) for a, b in zip(bd["nets"], bd["nets"][1:])
                if owner.get(a) == i and owner.get(b) == i)
        if len(nets) >= 2:
            order.append((D, i, nets, bd))
    order.sort(key=lambda x: -x[0])
    cur = base / "cur.kicad_pcb"
    shutil.copy(ROOT / "runs/builder/e261" / tag / "ctl/final.kicad_pcb", cur)
    c_open = opens(cur); c_drc = drc(cur, base / "drc_cur.json"); c_kept = kept(name, cur)
    start = (c_open, c_drc, c_kept)
    _b = pcbnew.LoadBoard(str(cur))
    zn = {z.GetNetname() for z in _b.Zones()}
    del _b
    rows = []
    rf = open(base / "rows.jsonl", "w")
    for D, i, nets, bd in order[:maxb]:
        row = {"bundle": i, "wires": len(nets), "D": round(D, 1)}
        td = base / ("b%d" % i)
        shutil.rmtree(td, ignore_errors=True); td.mkdir(parents=True)
        board = pcbnew.LoadBoard(str(cur))
        netset = set(nets)
        pts = [tuple(e[:2]) for e in bd["ends_a"] + bd["ends_b"]]
        trk = [t for t in board.GetTracks() if t.GetNetname() in netset]
        for t in trk:
            if t.GetClass() == "PCB_TRACK":
                pts += [(TO(t.GetStart().x), TO(t.GetStart().y)), (TO(t.GetEnd().x), TO(t.GetEnd().y))]
        h = hull(pts)
        rip = set()
        for t in board.GetTracks():
            n = t.GetNetname()
            if n in netset or n in rip or not n or n in zn:
                continue
            if t.GetClass() == "PCB_TRACK":
                if seg_near((TO(t.GetStart().x), TO(t.GetStart().y)), (TO(t.GetEnd().x), TO(t.GetEnd().y)), h, 1.0):
                    rip.add(n)
            elif pdist((TO(t.GetPosition().x), TO(t.GetPosition().y)), h) <= 1.0:
                rip.add(n)
        row["ripped_nets"] = len(rip)
        if len(rip) > 15:
            row.update(result="skipped >15 nets", accepted=False)
            rows.append(row); rf.write(json.dumps(row) + "\n"); rf.flush(); continue
        for t in list(board.GetTracks()):
            if t.GetNetname() in netset or t.GetNetname() in rip:
                board.Remove(t); GRAVE.append(t)
        pcbnew.SaveBoard(str(td / "ripped.kicad_pcb"), board)
        (td / "rip.json").write_text(json.dumps(sorted(rip)))
        r = subprocess.run(["python3", "scripts/e264_build.py", tag, str(i), str(td / "ripped.kicad_pcb"), str(td), str(td / "rip.json")],
                           capture_output=True, text=True, cwd=ROOT)
        if not (td / "plan.json").exists() or not json.loads((td / "plan.json").read_text())["plan"]:
            try:
                why = json.loads(r.stdout.strip().splitlines()[-1]).get("why")
            except Exception:
                why = (r.stdout + r.stderr)[-200:]
            row.update(result="no stand-in: %s" % why, accepted=False)
            rows.append(row); rf.write(json.dumps(row) + "\n"); rf.flush(); continue
        env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
        env["PCB_STAGES"] = "0"
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(td / "input.kicad_pcb"), str(td / "out.kicad_pcb"),
                            str(frb), "0"] + FLAGS, capture_output=True, text=True, cwd=ROOT, env=env)
        (td / "run.log").write_text(r.stdout[-3000:] + r.stderr[-3000:])
        if not (td / "out.kicad_pcb").exists():
            row.update(result="FR failed", accepted=False)
            rows.append(row); rf.write(json.dumps(row) + "\n"); rf.flush(); continue
        subprocess.run(["python3", "scripts/e264_split.py", "%s/b%d" % (tag, i)], capture_output=True, text=True, cwd=ROOT)
        rep = json.loads((td / "report.json").read_text()) if (td / "report.json").exists() else {}
        row["fr"] = "routed" if rep.get("routed") else "unrouted"
        row["split_ok"] = bool(rep.get("split"))
        row["why"] = rep.get("why")
        if not rep.get("split"):
            row.update(result="split failed", accepted=False)
            rows.append(row); rf.write(json.dumps(row) + "\n"); rf.flush(); continue
        # merge: cur minus (bundle+ripped copper) plus those nets' copper from final
        act = netset | rip
        fin = pcbnew.LoadBoard(str(td / "final.kicad_pcb"))
        cb = pcbnew.LoadBoard(str(cur))
        for t in list(cb.GetTracks()):
            if t.GetNetname() in act:
                cb.Remove(t); GRAVE.append(t)
        ni = cb.GetNetInfo()
        nadd = {n: 0 for n in act}
        for t in fin.GetTracks():
            n = t.GetNetname()
            if n not in act:
                continue
            if t.GetClass() == "PCB_VIA":
                v = pcbnew.PCB_VIA(cb)
                v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(0)); v.SetDrill(t.GetDrill())
                v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetNet(ni.GetNetItemByName(n) if hasattr(ni, "GetNetItemByName") else ni.GetNetItem(n))
                cb.Add(v)
            else:
                k = pcbnew.PCB_TRACK(cb)
                k.SetStart(t.GetStart()); k.SetEnd(t.GetEnd()); k.SetWidth(t.GetWidth()); k.SetLayer(t.GetLayer())
                k.SetNet(ni.GetNetItem(n))
                cb.Add(k)
            nadd[n] += 1
        cand = td / "cand.kicad_pcb"
        pcbnew.SaveBoard(str(cand), cb)
        row["ripped_rerouted"] = sum(1 for n in rip if nadd[n] > 0)
        o = opens(cand); dr = drc(cand, td / "drc.json"); kp = kept(name, cand)
        row.update(opens=o, drc=list(dr), kept=kp, delta_mm=round(kp - c_kept, 1), drc_before=list(c_drc), opens_before=c_open)
        ok = o <= c_open and dr[0] >= 0 and dr[0] <= c_drc[0] and dr[1] <= c_drc[1] and kp > c_kept
        row["accepted"] = bool(ok)
        row["result"] = "accepted" if ok else "rolled back"
        if ok:
            shutil.copy(cand, cur)
            c_open, c_drc, c_kept = o, dr, kp
        rows.append(row); rf.write(json.dumps(row) + "\n"); rf.flush()
    summ = {"tag": tag, "start": start, "end": (c_open, c_drc, c_kept), "accepted": sum(1 for r in rows if r.get("accepted")), "tried": len(rows)}
    (base / "summary.json").write_text(json.dumps(summ))
    print(json.dumps(summ))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 120, int(sys.argv[3]) if len(sys.argv) > 3 else 99)
