"""E369 s6: best-of-K bus plan made at route time (PCB_E369_K>=2, with PCB_E329=1), from the input board alone.
Lays K plan variants in parallel (plan_best_of, pick by own side-by-side mm), extracts the picked lay's trunks (trunk_fix.extract)
and returns the path of a plan json in `work`. Lay env = arm RESF of e360_lay (no designer board read). K=1/unset: not used (v61 unchanged).
Lay time cap per variant = PCB_E369_LAY_SHARE (default 0.35) of the board's budget."""
import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


FORBIDDEN = ("E337_DES", "E337_ORACLE", "E338_REPLAY", "PCB_E369_DES")


def arm_env():
    sys.path.insert(0, str(ROOT))
    from router import e360_lay  # noqa: F401  (defines the arms)
    from router import e338_lay_search as m
    a = dict(m.ARMS["RESF"])
    for _v in FORBIDDEN:
        a.pop(_v, None)
    return a


def make(inp, work, budget_s):
    for _v in FORBIDDEN:
        if os.environ.get(_v):
            raise RuntimeError(f"{_v} is set: the route path may not read a designer board")
    K = int(os.environ["PCB_E369_K"]); work = Path(work); work.mkdir(parents=True, exist_ok=True)
    src = work / "input.kicad_pcb"; shutil.copy(inp, src)
    for e in ("kicad_pro", "kicad_dru"):
        s = Path(inp).with_name("input." + e)
        if s.exists():
            shutil.copy(s, work / ("input." + e))
    env = dict(os.environ, E318_SHORT="1", PCB_PLAN_BEST_OF=str(K), PCB_PLAN_PICK="sbs", PCB_PLAN_KEEP="1", **arm_env())
    env["E369_INPUT"] = "1"   # lay reads the input board only: straight pin-to-pin legs, plain layer rule (E349 idea)
    env["E359_LAYCAP"] = str(int(float(os.environ.get("PCB_E369_LAY_SHARE", "0.35")) * budget_s))
    lay = work / "lay.kicad_pcb"
    with open(work / "lay.json", "w") as fo:
        subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(src), str(lay)], cwd=ROOT, env=env,
                       stdout=fo, stderr=subprocess.DEVNULL, check=True)
    info = json.loads((work / "lay.json").read_text().strip().splitlines()[-1])
    kept = work / "kept.json"
    subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.trunk_fix", "extract", str(lay), str(kept), str(work / "kept.kicad_pcb")],
                   cwd=ROOT, check=True, capture_output=True)
    from router.fr_keepout import trunk_fix
    d = json.loads(kept.read_text()); d["board_key"] = trunk_fix.board_key(inp); d["plan_pick"] = info.get("plan_pick")
    kept.write_text(json.dumps(d))
    return str(kept)
