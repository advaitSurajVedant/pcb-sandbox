"""E270 step 1 part A: route ONLY the bundle nets (other nets' pads made netless = obstacles) with Router v40 flags.
usage: python3 scripts/e270_alone.py <board-prefix> [budget_s]. Writes runs/builder/e270/<full>/s0/{input,routed}.kicad_pcb
(input = original input, routed = ALONE result; the netless copy is alone_in.kicad_pcb). Informational."""
import shutil, subprocess, sys, time, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import e266_split as S
ROOT, ap = S.ROOT, S.ap
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
pre = sys.argv[1]; budget = sys.argv[2] if len(sys.argv) > 2 else "792"
full = next(p.name for p in S.RUN.iterdir() if pre in p.name)
src = S.RUN / full / "s0"
d = ROOT / "runs/builder/e270" / full / "s0"; d.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
    if (src / f).exists(): shutil.copy(src / f, d / f)
bi = ap.parse_board(d / "input.kicad_pcb")
bundles = ap.find_bundles(bi, str(d / "input.kicad_pcb"), ap.ratsnest(bi, max_pads=5000))
keep = {n for b in bundles for n in b["nets"]}
import pcbnew
board = pcbnew.LoadBoard(str(d / "input.kicad_pcb"))
n0 = 0
for p in board.GetPads():
    if p.GetNetname() not in keep and p.GetNetCode() != 0:
        p.SetNetCode(0); n0 += 1
board.Save(str(d / "alone_in.kicad_pcb"))
print(full, "bundle nets", len(keep), "pads netless", n0, flush=True)
env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
t0 = time.time()
r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "alone_in.kicad_pcb"), str(d / "routed.kicad_pcb"),
                    budget, "0"] + V40, capture_output=True, text=True, cwd=ROOT, env=env)
(d / "run.log").write_text(r.stdout[-4000:] + "\n" + r.stderr[-4000:])
print(full, "done", r.returncode, round(time.time() - t0), flush=True)
