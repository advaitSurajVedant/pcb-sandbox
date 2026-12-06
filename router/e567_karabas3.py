"""E567 step 2: one board three ways, in sequence, each in its own --out under runs/e567/.
[v71] v71 alone, full budget; [two] the two-arm wrapper (both arms); [A] arm A alone, arm budget.
usage: e567_karabas3.py [--dry-run] [--board DIR] [--budget S] [--only v71,two,A] [--mod-two MODULE] [--out DIR]
One JSON row per way appended to <out>/rows.jsonl and printed."""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import two_arm  # noqa: E402


def plan(a):
    inp = str(ROOT / "data/boards" / a.board / "input.kicad_pcb")
    ab = max(a.budget - two_arm.margin_s(a.budget), 0.5 * a.budget)
    return inp, {
        "v71": ("router.fr_keepout.v71", a.budget),
        "two": (a.mod_two, a.budget),
        "A": ("router.fr_keepout.v71", ab),
    }


def run_way(name, mod, budget, inp, outdir):
    d = Path(outdir) / name
    d.mkdir(parents=True, exist_ok=True)
    o = d / "routed.kicad_pcb"
    env = dict(os.environ)
    env.pop("PCB_E143_VIA", None)
    env["PCB_STAGES"] = "1"
    t = time.time()
    with open(d / "stdout.txt", "w") as f, open(d / "stderr.txt", "w") as e:
        cmd = [sys.executable, "-m", mod, inp, str(o), str(budget), "0"]
        rc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=f, stderr=e).returncode
    row = {"way": name, "mod": mod, "budget_s": round(budget, 1), "rc": rc, "runtime_s": round(time.time() - t, 1)}
    if o.is_file():
        row.update(two_arm.score_arm(inp, str(o), tag="e567") or {})
    info = two_arm.last_json((d / "stdout.txt").read_text()) or {}
    if "e565" in info:
        e5 = info["e565"]
        row["arms"] = {k: {x: v for x, v in e5[k].items() if x != "info"} for k in ("A", "B")}
        row["picked"] = e5["picked"]
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--board", default="pcbench__karabas-nano_karabas-nano-revB")
    p.add_argument("--budget", type=float, default=3599.72)
    p.add_argument("--only", default="v71,two,A")
    p.add_argument("--mod-two", default="router.fr_keepout.e567_v75")
    p.add_argument("--out", default=str(ROOT / "runs/e567"))
    a = p.parse_args()
    inp, ways = plan(a)
    sel = [w for w in a.only.split(",") if w in ways]
    if a.dry_run:
        for w in sel:
            mod, b = ways[w]
            print(f"[{w}] -m {mod} <input> {a.out}/{w}/routed.kicad_pcb {b:.1f} 0 env PCB_STAGES=1, no PCB_E143_VIA")
        print(f"input {inp}")
        print(f"arm budget {ways['A'][1]:.1f} = {a.budget} - margin {two_arm.margin_s(a.budget):.1f}")
        return
    Path(a.out).mkdir(parents=True, exist_ok=True)
    for w in sel:
        mod, b = ways[w]
        row = run_way(w, mod, b, inp, a.out)
        with open(Path(a.out) / "rows.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
