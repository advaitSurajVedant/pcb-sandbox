"""pcb-djlh check 3/4: usage fr_v22_wave.py route ARM BOARD... | score ARM BOARD...
ARM V = the version-22 command (python -m router.fr_keepout IN OUT 300 0 --mask-clearance); ARM O = the plain v21
command. One route per board, pinned CPUs, at most 4 boards per call. Output dirs runs/builder/fr-v22/<board>/<ARM>1;
scoring reuses scripts/fr_clr_dev2.score_one; rows go to runs/builder/fr-v22/rows.tsv."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import fr_clr_dev2 as D  # noqa: E402

OUT = ROOT / "runs/builder/fr-v22"
D.OUT = OUT
SRC = ROOT / "runs/eval/fr-keepout@v21-e6-aa1/dev-v2"


def route(arm, boards):
    procs = {}
    for b in boards:
        d = OUT / b / f"{arm}1"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        for ext in (".kicad_pcb", ".kicad_pro"):
            shutil.copyfile(SRC / b / "s0" / f"input{ext}", d / f"input{ext}")
        cmd = [sys.executable, "scripts/pinrun.py", sys.executable, "-m", "router.fr_keepout",
               str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), "300", "0"]
        if arm == "V":
            cmd.append("--mask-clearance")
        procs[b] = (subprocess.Popen(cmd, cwd=ROOT, stdout=open(d / "router.log", "w"), stderr=subprocess.STDOUT),
                    time.monotonic(), round(os.getloadavg()[0], 2))
    meta = {}
    for b, (p, t0, ld) in procs.items():
        p.wait()
        meta[b] = {"rc": p.returncode, "wall_s": round(time.monotonic() - t0, 1), "load1": ld}
        (OUT / b / f"{arm}1" / "meta.json").write_text(json.dumps(meta[b]))
    print(json.dumps(meta))


def _one(a):
    board, arm = a
    w = json.loads((OUT / board / f"{arm}1" / "meta.json").read_text())["wall_s"]
    return D.score_one((board, arm, 1, w))


def score(arm, boards):
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(_one, [(b, arm) for b in boards]))
    tsv = OUT / "rows.tsv"
    new = not tsv.exists()
    with open(tsv, "a") as f:
        if new:
            f.write("board\tarm\t" + "\t".join(D.COLS[7:]) + "\n")
        for b, x in zip(boards, res):
            f.write(f"{b}\t{arm}\t" + "\t".join(str(x.get(c, "")) for c in D.COLS[7:]) + "\n")
    print(json.dumps([[b, x.get("unconnected_legal"), x.get("T2"), x.get("deleted_copper"), x.get("T3_errors"),
                       x.get("legalize_deleted"), x.get("min_clr_board_dsn")] for b, x in zip(boards, res)]))


if __name__ == "__main__":
    (route if sys.argv[1] == "route" else score)(sys.argv[2], sys.argv[3:])
