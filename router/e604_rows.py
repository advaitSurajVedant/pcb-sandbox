"""E604 launcher: ONE arm as fr-keepout-v74 spawns arm A (router.fr_keepout.v71, same flags, arm budget, env), serial, 16 rows.
Only differences from v74's arm A env: PCB_E143_VIA (rows' cost) and, on row 16, PCB_E143_PLANES=1.
  python -m router.e604_rows --dry     print argv/env of every row + row-16 proof (runs nothing)
  python -m router.e604_rows           run all rows not yet in runs/e604/rows.jsonl (resumable)
Own numbers, informational."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout.two_arm import margin_s, score_arm  # noqa: E402

OUT = ROOT / "runs/e604"
SUITE = ROOT / "runs/suites/dev-v2-rs2"
# board dir -> v74 wrapper budget (from the stored cpu.json cmd of the v74 runs)
BOARDS = {"P8000": ("pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", 2178),
          "srambo": ("pcbench__srambo_1_srambo_1", 792),
          "tiny8088": ("pcbench__tiny-8088_Computer", 1704),
          "Control": ("pcbench__kitspace_Control_20Board", 1410),
          "ExG": ("pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield", 2298)}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
C_EXG = 50  # v74's stored ExG q1 run kept arm A (cost 50)
# v74 wrapper env (cpu.json cmd) + the env v74 sets for arm A
BASE_ENV = {"PCB_STAGES": "1", "PCB_FIN_STATIC": "1", "PCB_E190": "1", "PCB_E329": "1",
            "E329_PLAN_DIR": str(ROOT / "data/trunks"), "PCB_E571_HOLE_CLR": "1"}


def rows():
    r = []
    for cost in (50, 100, 200):
        for b in ("P8000", "srambo", "tiny8088", "Control"):
            r.append((b, cost, False))
    r += [("P8000", 25, False), ("ExG", 200, False), ("ExG", C_EXG, False), ("ExG", C_EXG, True)]
    return r


def spec(row):
    b, cost, planes = row
    d, budget = BOARDS[b]
    inp = SUITE / d / "input.kicad_pcb"
    arm_budget = max(budget - margin_s(budget), 0.5 * budget)
    out = OUT / "boards" / f"{b}_c{cost}{'_planes' if planes else ''}" / "routed.kicad_pcb"
    env = dict(BASE_ENV, PCB_E143_VIA=str(cost))
    if planes:
        env["PCB_E143_PLANES"] = "1"
    argv = [sys.executable, "-m", "router.fr_keepout.v71", str(inp), str(out), str(arm_budget), "0", *FLAGS]
    return argv, env, out, arm_budget


def proof():
    from eval import sexpr
    from router.fr_keepout import e143_settings as e
    argv, env, _, _ = spec(("ExG", C_EXG, True))
    tree = sexpr.parse_file(argv[3])
    pos = e.plane_positions(tree)
    names = [str(c[1]) for c in sexpr.find(tree, "layers")[1:] if isinstance(c, list) and len(c) > 1 and str(c[1]).endswith(".Cu")]
    return {"planes_positions": pos, "planes_closed": [names[i] for i in pos], "rule": e.plane_positions.rule,
            "rules_file_layer_rules": [ln.strip().split(" (preferred")[0] for ln in e.rules_text(names, set(pos)).splitlines() if "layer_rule" in ln],
            "reach": "e143_settings.args() appends '-dr e143.rules' when PCB_E143_PLANES=1 and pos non-empty (__main__.py:987); row 15 has no -dr"}


def main():
    dry = "--dry" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    rf = OUT / "rows.jsonl"
    done = set()
    if rf.is_file():
        for ln in rf.read_text().splitlines():
            r = json.loads(ln)
            done.add((r["board"], r["cost"], r["planes"]))
    if dry:
        base = None
        lines = []
        for i, row in enumerate(rows(), 1):
            argv, env, out, ab = spec(row)
            keyargv = [a for a in argv if a != str(out)]
            lines.append({"row": i, "board": row[0], "cost": row[1], "planes": row[2], "arm_budget": round(ab, 1),
                          "env_diff_vs_row1": {k: v for k, v in env.items() if k not in BASE_ENV}, "argv_tail": argv[2:3] + argv[5:]})
        print(json.dumps(lines[0])[:400])
        (OUT / "argv_diff.json").write_text(json.dumps({"rows": lines, "proof_row16": proof(), "base_env": BASE_ENV}, indent=1))
        print(json.dumps(proof())[:900])
        return
    for i, row in enumerate(rows(), 1):
        key = (row[0], row[1], row[2])
        if key in done:
            continue
        argv, env, out, ab = spec(row)
        out.parent.mkdir(parents=True, exist_ok=True)
        e = dict(os.environ)
        e.pop("PCB_E143_VIA", None)
        e.pop("PCB_E143_PLANES", None)
        e.update(env)
        t0 = time.time()
        with open(out.parent / "stdout.txt", "w") as fo, open(out.parent / "stderr.txt", "w") as fe:
            p = subprocess.Popen(argv, cwd=ROOT, env=e, stdout=fo, stderr=fe)
            try:
                p.wait(timeout=ab + 0.5 * margin_s(ab / 0.95))
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        secs = round(time.time() - t0, 1)
        sc = score_arm(str(SUITE / BOARDS[row[0]][0] / "input.kicad_pcb"), str(out)) if p.returncode == 0 else None
        vias = len(re.findall(r"^\s*\(via\b", out.read_text(), re.M)) if out.is_file() else None
        log = (out.parent / "stderr.txt").read_text() + (out.parent / "stdout.txt").read_text()
        vc = sorted(set(re.findall(r"via_costs[=\s]*(\d+)", log)))
        info = {}
        for ln in reversed((out.parent / "stdout.txt").read_text().strip().splitlines()):
            try:
                info = json.loads(ln)
                break
            except Exception:
                continue
        rec = {"row": i, "board": row[0], "cost": row[1], "planes": row[2], "rc": p.returncode, "opens": (sc or {}).get("opens"),
               "shorts": (sc or {}).get("shorts"), "drc_errors": (sc or {}).get("errors"), "vias": vias, "seconds": secs,
               "routed": str(out), "via_costs_in_log": vc, "e143": info.get("e143")}
        with open(rf, "a") as f:
            f.write(json.dumps(rec) + "\n")
    subprocess.run([sys.executable, str(ROOT / "scripts/e604_table.py")], cwd=ROOT)


if __name__ == "__main__":
    main()
