"""E298 read: one JSON row for a srambo run dir (has routed.kicad_pcb, fr-work/lanes.json).
unc = KiCad unconnected on final; joined = lanes pad-to-pad joined (of 63 lanes present); lane_mm = length of joined lanes;
bundle = srambo bundle score vs the DESIGNER board. Usage: e298_read.py <run dir> [board]"""
import json, math, re, subprocess, sys, os
from pathlib import Path
src = Path("scripts/e296_split.py").read_text()
src = src[src.index("SEG = re.compile"):src.index("stages = [")]
g = {}
exec("import json, math, re, sys\nfrom pathlib import Path\nfrom collections import Counter\n" + src, g)
INPUT = os.path.expanduser("~/pcb-data/pcbench/srambo_1_srambo_1/unrouted.kicad_pcb")
DESIGNER = "runs/builder/e270/designer/pcbench__srambo_1_srambo_1/s0/routed.kicad_pcb"
PADS = json.load(open("runs/builder/e295/pads.json"))
TMP = Path(os.environ.get("TMPDIR", "/tmp"))


def unc(board):
    out = TMP / "e298_drc.json"
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "-o", str(out), str(board)], capture_output=True)
    return len(json.load(open(out)).get("unconnected_items", []))


def joined(board, lanes):
    by = g["load"](Path(board))
    res = {}
    for k, ln in enumerate(lanes):
        comp = g["build"](by.get(ln["net"], []))
        pn, pf = PADS[str(k)]["near"][:2], PADS[str(k)]["far"][:2]
        pts = ln["pts"]
        L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        res[k] = (bool(comp(pn) & comp(pf)), L)
    return res


def bundle(board):
    j = TMP / "e298_b.json"
    subprocess.run(["python3", "tools/autopsy.py", "bundles", INPUT, "--routed", str(board), "--designer", DESIGNER,
                    "--json", str(j)], capture_output=True)
    d = json.load(open(j))
    return {k: v for k, v in d.items() if "score" in k} or list(d)[:8]


def row(run, board=None):
    run = Path(run)
    board = board or run / "routed.kicad_pcb"
    lanes = json.load(open(run / "fr-work" / "lanes.json"))
    present = sorted(int(x) for x in re.findall(r"\(net RIBD_(\d+)\)\(type fix\)", (run / "fr-work" / "board.dsn").read_text()))
    jn = joined(board, lanes)
    jj = [k for k in present if jn[k][0]]
    return {"run": str(run), "unc": unc(board), "lanes": len(present), "joined": len(jj),
            "lane_mm": round(sum(jn[k][1] for k in jj), 1), "bundle": bundle(board)}


if __name__ == "__main__":
    print(json.dumps(row(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)))
