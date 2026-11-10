"""E497 s3: 120-channel, ONE job, 2 arms. A = plain v65. B = v65 plus a plan of PROTECTED wires: for each net of
runs/builder/e497/s3_split.csv with layer B.Cu, a straight B.Cu wire pad-to-pad and a via on each pad centre (type protect:
Freerouting keeps them, outputs them, other nets route around). Nothing is fixed. C74 is left plain (its pad lies on C75's line).
Launch (bare): tools/gpu-run e497 uv run python router/e497_launch.py      Dry: --dry (writes runs/builder/e497/s3_dry.json)
Rows: runs/builder/e497/<arm>/rows.json (opens, classes, vias, open nets, seconds)."""
import csv, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0"
OUT = ROOT / "runs/builder/e497"
BUDGET = 1454.0   # what v65 ran with on this board
VIA_DIA, VIA_DRILL, WIDTH = 0.762, 0.4, 0.178
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
dry = "--dry" in sys.argv


def make_plan():
    segs, vias = [], []
    for r in csv.DictReader(open(OUT / "s3_split.csv")):
        if r["layer"] != "B.Cu":
            continue
        a, b = [float(r["a_x"]), float(r["a_y"])], [float(r["b_x"]), float(r["b_y"])]
        segs.append(dict(net=r["net"], layer="B.Cu", w=WIDTH, a=a, b=b, type="protect"))
        for p in (a, b):
            vias.append(dict(net=r["net"], x=p[0], y=p[1], dia=VIA_DIA, drill=VIA_DRILL, type="protect"))
    d = OUT / "plan"
    d.mkdir(parents=True, exist_ok=True)
    f = d / "e497.json"
    f.write_text(json.dumps(dict(stats={}, segments=segs, vias=vias, board_key="e497", board="120-channel")))
    return f


def one(arm):
    d = OUT / arm
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout.v65", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(int(BUDGET)), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1")
    for k in ("E322_TRUNKS", "E329_TRUNK_TYPE", "E477_MIXED", "E329_PLAN_DIR", "PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464", "E487_LOCK_BUS"):
        env.pop(k, None)
    if arm == "B":
        pf = make_plan()
        env.update(E329_PLAN_DIR=str(pf.parent), E322_TRUNKS=str(pf), E329_TRUNK_TYPE="normal", E477_MIXED="1")
    row = dict(arm=arm, budget_s=BUDGET, env={k: env.get(k) for k in sorted(env) if k.startswith(("E3", "E4", "PCB_"))})
    if dry:
        return row
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SRC / ("input" + ext)).exists():
            shutil.copy(SRC / ("input" + ext), d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    row.update(exit=p.returncode, route_s=round(time.time() - t0, 1))
    row.update(score(d / "routed.kicad_pcb", d / "input.kicad_pcb", d))
    (d / "rows.json").write_text(json.dumps(row, indent=1))
    return row


def score(fin, inp, d):
    out = {}
    try:
        if fin.exists():
            a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(fin), "--input", str(inp)], cwd=ROOT, capture_output=True, text=True)
            (d / "autopsy.json").write_text(a.stdout)
            r = json.JSONDecoder().raw_decode(a.stdout)[0]
            out.update(opens=r.get("opens"), classes=r.get("classes"), vias_total=r.get("vias", {}).get("ours"),
                       open_nets=sorted({o["net"] for o in r.get("list", [])}))
    except Exception as e:
        out["score_err"] = str(e)[:120]
    return out


def dry_run():
    from router.fr_keepout import trunk_fix
    text = (SRC / "fr-work/board.dsn").read_text()
    kept = json.load(open(make_plan()))
    res, info = trunk_fix.apply(text, kept)
    cnt = lambda t, k: len(re.findall(r"\(%s[ \n]" % k, t))
    a, b = text, res
    keep = lambda t: [l for l in t.splitlines() if not re.match(r"\s*\((wire|via) ", l) or "(wiring" in l]
    d = dict(plan_wires=len(kept["segments"]), plan_vias=len(kept["vias"]), apply_info=info, wire_lines_A=cnt(a, "wire"), wire_lines_B=cnt(b, "wire"),
             via_lines_A=len(re.findall(r"^\s*\(via ", a, re.M)), via_lines_B=len(re.findall(r"^\s*\(via ", b, re.M)),
             fixed_A=a.count("(type fix"), fixed_B=b.count("(type fix"), protect_B=b.count("(type protect"),
             non_hint_lines_equal=[l for l in keep(a) if l.strip()] == [l for l in keep(b) if l.strip()],
             env_B={k: v for k, v in one("B")["env"].items() if k.startswith(("E3", "E4"))},
             env_A=one("A")["env"], first_wire=[l for l in b.splitlines() if "(wire" in l][:1])
    ex = ROOT / "runs/autopsy/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board.json"
    d["score_branch_on_v65_board"] = {k: v for k, v in score(SRC / "routed.kicad_pcb", SRC / "input.kicad_pcb", OUT).items() if k != "open_nets"}
    (OUT / "s3_dry.json").write_text(json.dumps(d, indent=1))
    print(json.dumps(d)[:1800])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if dry:
        dry_run()
        sys.exit(0)
    with ThreadPoolExecutor(2) as ex:
        res = list(ex.map(one, ["A", "B"]))
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:3000])
