"""E073 step 1: move the part that walls in an open pad, with its wires, then rerun the finisher. Informational.
Orchestrator: uv run python scripts/e073_part_move.py --shard 1/3   (writes runs/builder/e073/move_r1_shardK.json)
Worker (needs pcbnew): /usr/bin/python3 scripts/e073_part_move.py --worker SRC DST BUDGET -> prints one JSON line."""
import json
import math
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
OUT = Path("runs/builder/e073")
R72 = Path("runs/builder/e072/joint-search-v5-place-v2-rs2-e11-pin37-r1")
RUN = "runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2"
# walled-in ("tried 0") boards first
ORDER = ["VariableGainAmplifier_AnalogFrontEnd", "kitspace_Driverino-Shield", "FlashProgrammer_flash_programmer",
         "kitspace_USB-C-Screen-Adapter-LDR6023SS", "iCE40-IO_ICE40-IO_Rev_A", "clock_cb2", "LiPoSensor_lipo_sensor",
         "avr_frs_shield_avr_frs", "NavigationThing_NavigationThing", "LED_port-status_LED_port-status",
         "bypass_crossmix_bypass_crossmix"]
MM = 1e6


def worker(src, dst, budget):
    import pcbnew
    from router.bundle_finish.finish import _resolve, counts, drc, finish, opens
    t0 = time.monotonic()
    shutil.copyfile(src, dst)
    for ext in (".kicad_pro", ".kicad_dru"):
        if Path(src).with_suffix(ext).exists():
            shutil.copyfile(Path(src).with_suffix(ext), Path(dst).with_suffix(ext))
    tmp = str(dst) + ".m.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if Path(src).with_suffix(ext).exists():
            shutil.copyfile(Path(src).with_suffix(ext), Path(tmp).with_suffix(ext))
    base = drc(dst)
    cur, cu = counts(base)
    out = dict(before_unconn=cu, tried=0, kept=0, fin_kept=0)
    V = pcbnew.VECTOR2I

    def apply(b, ref, dx, dy, rot):
        fp = next(f for f in b.GetFootprints() if f.GetReference() == ref)
        pads = list(fp.Pads())
        old = [p.GetPosition() for p in pads]
        hit = {}
        for t in b.GetTracks():
            for end in ((("S", t.GetPosition()),) if t.GetClass() == "PCB_VIA" else (("S", t.GetStart()), ("E", t.GetEnd()))):
                for i, p in enumerate(pads):
                    if p.GetNetCode() == t.GetNetCode() and p.GetNetCode() > 0 and p.HitTest(end[1]) and \
                            (t.GetClass() == "PCB_VIA" or p.IsOnLayer(t.GetLayer())):
                        hit[(t.m_Uuid.AsString(), end[0])] = (t, i, end[1])
                        break
        if rot:
            fp.Rotate(fp.GetPosition(), pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        fp.Move(V(int(dx * MM), int(dy * MM)))
        for (u, w), (t, i, e) in hit.items():
            d = V(pads[i].GetPosition().x - old[i].x, pads[i].GetPosition().y - old[i].y)
            n = V(e.x + d.x, e.y + d.y)
            if t.GetClass() == "PCB_VIA":
                t.SetPosition(n)
            elif w == "S":
                t.SetStart(n)
            else:
                t.SetEnd(n)
        return len(hit)

    def cands(b, ia, ib):
        refs = []
        pts = []
        for it in (ia, ib):
            for fp in b.GetFootprints():
                for pd in fp.Pads():
                    if pd.m_Uuid.AsString() == it["uuid"]:
                        refs.append(fp.GetReference())
                        pts.append(pd.GetPosition())
        near = []
        for p in pts:
            ds = sorted((math.hypot(f.GetPosition().x - p.x, f.GetPosition().y - p.y), f.GetReference())
                        for f in b.GetFootprints() if f.GetReference() not in refs)
            near += [r for d, r in ds[:2]]
        return list(dict.fromkeys(refs + near))

    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)]
    for rnd in range(3):   # up to 3 kept moves
        if time.monotonic() - t0 > budget or cu == 0:
            break
        b = pcbnew.LoadBoard(str(dst))
        op = opens(drc(dst))
        if not op:
            break
        kept = False
        for net, ia, ib in op[:3]:
            for ref in cands(b, ia, ib):
                npads = len(next(f for f in b.GetFootprints() if f.GetReference() == ref).Pads())
                trials = [(s * d[0], s * d[1], 0) for s in (0.5, 1.0) for d in dirs]
                if npads == 2:
                    trials += [(0, 0, 90), (0, 0, 180)]
                for dx, dy, rot in trials:
                    if time.monotonic() - t0 > budget:
                        break
                    q = pcbnew.LoadBoard(str(dst))
                    apply(q, ref, dx, dy, rot)
                    pcbnew.SaveBoard(tmp, q)
                    nc, nu = counts(drc(tmp))
                    out["tried"] += 1
                    worse = {k: v for k, v in nc.items() if v > cur.get(k, 0) and not k.startswith("silk")
                             and k != "lib_footprint_issues"}
                    if nu < cu and not worse:
                        shutil.copyfile(tmp, dst)
                        cur, cu = nc, nu
                        out["kept"] += 1
                        kept = True
                        break
                if kept:
                    break
            if kept:
                break
        if not kept:
            break
    # finisher on what is left
    if cu > 0:
        shutil.copyfile(dst, tmp)
        fo = finish(tmp, dst, 60, lambda x: None)
        out["fin_kept"] = fo.get("kept", 0)
        cur, cu = fo["drc_after"], fo["after_unconn"]
    out.update(after_unconn=cu, drc_after=cur, seconds=round(time.monotonic() - t0, 1))
    print(json.dumps(out))


def main():
    import argparse
    import subprocess
    from eval import metrics
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="1/1")
    ap.add_argument("--budget", type=float, default=90)
    a = ap.parse_args()
    k, n = map(int, a.shard.split("/"))
    res = []
    for i, bd in enumerate(ORDER):
        if i % n != k - 1:
            continue
        inp = Path(RUN) / bd / "place" / "placed.kicad_pcb"
        src = R72 / bd / "routed.kicad_pcb"
        dst = OUT / bd / "routed.kicad_pcb"
        dst.parent.mkdir(parents=True, exist_ok=True)
        r = dict(board=bd)
        try:
            t0 = time.monotonic()
            p = subprocess.run(["/usr/bin/python3", __file__, "--worker", str(src), str(dst), str(a.budget)],
                               capture_output=True, text=True, timeout=a.budget + 150)
            ls = [x for x in p.stdout.splitlines() if x.startswith("{")]
            r["move"] = json.loads(ls[-1]) if ls else p.stderr[-300:]
            r["s"] = round(time.monotonic() - t0, 1)
            sc = {}
            for tag, f in (("before", src), ("after", dst)):
                t = metrics.tiers(str(inp), str(f), runtime_s=None)
                sc[tag] = dict(clean=bool(t["clean_pass"]), shorts=t["T1_shorts"], drc=t["T3_drc_errors"],
                               left=t["detail"].get("unconnected_legal"),
                               p0=t.get("T0_legal_placement", t.get("T0")))
            r.update(sc)
        except Exception as e:  # noqa: BLE001
            r["error"] = repr(e)[:200]
        res.append(r)
        json.dump(res, open(OUT / f"move_r1_shard{k}of{n}.json", "w"), indent=1)
    print(json.dumps(dict(n=len(res), clean=[r["board"] for r in res if r.get("after", {}).get("clean")],
                          err=sum("error" in r for r in res))))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker(sys.argv[2], sys.argv[3], float(sys.argv[4]))
    else:
        main()
