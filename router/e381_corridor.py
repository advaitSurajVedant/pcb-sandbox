"""E381 step 1: designer-corridor oracle arm for v61 trunks (informational).
Each bus (tools/autopsy.py bundles) gets its trunk copper from the designer's own tracks on the bus nets (their layers and
path); the plan file is written to <out>/plan/<board_key>.json and v61 (router.fr_keepout, PCB_E329=1, E329_PLAN_DIR=<out>/plan)
lays it as movable copper. Everything else as v61 (frozen Freerouting settings). Corridor arm only: base rows are v61's existing
runs (runs/wt/e14-v61*, e14-v63); this never re-runs the base. Designer vias are not in the plan (wires only, as v61's plans).
usage: uv run python router/e381_corridor.py --board pslab --out runs/builder/e381/pslab [--budget S] [--plan-only]
Logs <out>/arm.json: buses with a trunk, trunk mm, arm env; run.json/bundles.txt/autopsy.json as e375_v62_run."""
import argparse, importlib.util, json, math, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"aleste": "pcbench__Aleste-520EX_aleste", "karabas": "pcbench__karabas-nano_karabas-nano-revB",
          "p8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "pslab": "pcbench__kitspace_PSLab"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def corridor_segments(buses, designer_by_net):
    """Pure: buses = [{'nets': [...]}], designer_by_net = {net: [(x1,y1,x2,y2,w,layer),...]} ->
    (plan segments [{net,layer,w,a,b}], per-bus info [{nets, with_trunk, mm}]). A bus 'has a trunk' when >=2 of its nets
    have designer copper; nets without designer copper are left to Freerouting."""
    segs, info = [], []
    for b in buses:
        have = [n for n in b["nets"] if designer_by_net.get(n)]
        mm = 0.0
        if len(have) >= 2:
            for n in have:
                for s in designer_by_net[n]:
                    segs.append({"net": n, "layer": s[5], "w": s[4], "a": [s[0], s[1]], "b": [s[2], s[3]]})
                    mm += math.hypot(s[2] - s[0], s[3] - s[1])
        info.append({"nets": len(b["nets"]), "with_trunk": len(have) >= 2, "mm": round(mm, 1) if len(have) >= 2 else 0.0})
    return segs, info


def _autopsy():
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    a = importlib.util.module_from_spec(sp)
    sys.modules["autopsy"] = a
    sp.loader.exec_module(a)
    return a


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--board", choices=sorted(BOARDS), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--budget", default=None, help="router budget s (default e14 plan: min(14400, max(600, 6 x required)))")
    ap.add_argument("--plan-only", action="store_true", help="write plan + arm.json, do not route")
    args = ap.parse_args()
    full = BOARDS[args.board]
    out = Path(args.out)
    out = out if out.is_absolute() else ROOT / out
    (out / "plan").mkdir(parents=True, exist_ok=True)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (R / full / ("input" + e)).exists():
            shutil.copy(R / full / ("input" + e), out / ("input" + e))
    inp = out / "input.kicad_pcb"
    a = _autopsy()
    bi = a.parse_board(inp)
    buses = a.find_bundles(bi, str(inp), a.ratsnest(bi, max_pads=5000))
    des, dby = None, {}
    raw = a._designer(ROOT, full)
    cands = [raw, ROOT / "runs/suites/dev-v2" / full / "reference.kicad_pcb"]
    conv = out / "designer_converted.kicad_pcb"   # old-format raw boards (PSLab): load + save with pcbnew
    if raw and not conv.exists():
        subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/e381_convert.py"), str(raw), str(conv)], capture_output=True)
    cands.append(conv)
    for p in cands:
        if p and Path(p).exists():
            by = a._segs_by_net(a.parse_board(Path(p)))
            if any(by.get(n) for b in buses for n in b["nets"]):
                des, dby = p, by
                break
    if des is None:
        sys.exit("no designer copper on the bus nets for " + full)
    segs, info = corridor_segments(buses, dby)
    sys.path.insert(0, str(ROOT))
    from router.fr_keepout.trunk_fix import board_key
    key = board_key(inp)
    (out / "plan" / (key + ".json")).write_text(json.dumps(
        {"stats": {"segments": len(segs), "kept_nets": len({s["net"] for s in segs})}, "segments": segs,
         "board_key": key, "board": full}))
    env = dict(os.environ, PCB_STAGES="1", PCB_E190="1", PCB_WITH_RULES="1", PCB_E329="1", E329_PLAN_DIR=str(out / "plan"))
    for k in ("E322_TRUNKS", "PCB_E369_K"):
        env.pop(k, None)
    arm = {"board": args.board, "designer": str(des), "buses": len(buses), "buses_with_trunk": sum(i["with_trunk"] for i in info),
           "trunk_mm": round(sum(i["mm"] for i in info), 1), "arm_env": {k: env[k] for k in ("PCB_E329", "E329_PLAN_DIR", "PCB_E190")}}
    (out / "arm.json").write_text(json.dumps(arm))
    print(json.dumps(arm))
    if args.plan_only:
        return
    if args.budget:
        bud = args.budget
    else:
        from eval import budget as B
        bud = str(int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", full)["required"]))))
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(inp), str(out / "routed.kicad_pcb"), bud, "0"] + FLAGS
    t0 = time.time()
    with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res = {"rc": p.returncode, "seconds": round(time.time() - t0), "budget": bud}
    if (out / "routed.kicad_pcb").exists():
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(out / "routed.kicad_pcb"), "--input", str(inp)],
                           cwd=ROOT, capture_output=True, text=True)
        (out / "autopsy.json").write_text(r.stdout)
        try:
            j = json.loads(r.stdout)
            res["opens"] = j.get("classes")
        except Exception:
            pass
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(inp), "--routed", str(out / "routed.kicad_pcb"),
                            "--designer", str(des)], cwd=ROOT, capture_output=True, text=True)
        (out / "bundles.txt").write_text(r.stdout)
        res["bundles_tail"] = r.stdout.strip().splitlines()[-1][:300] if r.stdout.strip() else ""
    (out / "run.json").write_text(json.dumps(res))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
