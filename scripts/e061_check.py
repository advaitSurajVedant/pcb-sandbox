"""usage: uv run python scripts/e061_check.py <step> [--on] <board without pcbench__>...
Core-only run per board (switch off, or on with --on), then eval.structure.open_spaces on the written board vs the
core's own count. One JSON line per board to runs/builder/bundle-core/<step>/spaces_check.txt."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import structure  # noqa: E402
step = sys.argv[1]
on = "--on" in sys.argv
boards = [a for a in sys.argv[2:] if not a.startswith("--")]
wd = ROOT / "runs/builder/bundle-core" / step
wd.mkdir(parents=True, exist_ok=True)
with open(wd / "spaces_check.txt", "a") as f:
    for b in boards:
        bd = wd / ("pcbench__" + b)
        bd.mkdir(exist_ok=True)
        src = ROOT / "runs/suites/dev-v2" / ("pcbench__" + b) / "input.kicad_pcb"
        out = bd / "core_only.kicad_pcb"
        cmd = ["/usr/bin/python3", "-m", "router.bundle_core", str(src), str(out), "300", "0", "--core-only"]
        r = subprocess.run(cmd + (["--open-space-cost"] if on else []), capture_output=True, text=True, cwd=ROOT)
        try:
            st = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            f.write(json.dumps({"board": b, "fail": r.stderr[-300:]}) + "\n")
            f.flush()
            continue
        brd = structure.read_board(out)
        ol = structure.outlines([out])[str(out)]
        sc = structure.open_spaces(ol["area"], brd["layers"], brd["wires"], brd["vias"], brd["pads"],
                                   st["spaces_c"], st["spaces_w"])
        mine = st["spaces_end"]
        f.write(json.dumps({"board": b, "on": on, "core": mine, "scorer": sc["total"], "per_layer": sc["per_layer"],
                            "diff_pct": round(100 * abs(mine - sc["total"]) / max(1, sc["total"]), 1),
                            "start": st["spaces_start"], "c": st["spaces_c"], "w": st["spaces_w"], "core_total": st.get("core_total"),
                            "after_bundle": st.get("spaces_after_bundle")}) + "\n")
        f.flush()
