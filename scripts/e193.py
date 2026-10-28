"""E193 step 1 (informational): last_pass on the saved E190 pre-pass boards, grid-padclr off vs on. usage: e193.py [boards]"""
import json, os, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
WORK = ROOT / "runs/builder/e190/work"
OUT = ROOT / "runs/builder/e193"
LIM = float(os.environ.get("E193_S", "480"))
BASE = ["grid-rules", "grid-net-width", "grid-legal"]


def go(job):
    short, arm = job
    from router.fr_keepout import last_pass
    d = OUT / short / arm
    d.mkdir(parents=True, exist_ok=True)
    for f in ("routed.kicad_pcb", "routed.kicad_pro", "input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
        if (WORK / short / f).exists():
            shutil.copyfile(WORK / short / f, d / f)
    info = last_pass.last_pass(d / "routed.kicad_pcb", d / "input.kicad_pcb", time.monotonic() + LIM,
                               extra_args=BASE + ["grid-padclr"] + (["grid-slack"] if arm == "on" else []))
    return "%s/%s" % (short, arm), info


if __name__ == "__main__":
    shorts = sys.argv[1:] or ["P8000", "Aleste", "ExG"]
    jobs = [(s, a) for s in shorts for a in ("off", "on")]
    with Pool(len(jobs)) as p:
        res = dict(p.map(go, jobs))
    rows = {}
    for k, i in res.items():
        types = {}
        for r in i["rejects"]:
            for t, n in r["added"].items():
                types[t] = types.get(t, 0) + n
        rows[k] = {"before": i["before"], "after": i["after"], "tried": i["tried"], "kept": i["kept"], "rejected": i["gate_rejected"],
                   "no_path": i["no_path"], "stopped": i.get("stopped"), "new_errors_by_type": types, "s": i["s"]}
    (OUT / "read.json").write_text(json.dumps(rows, indent=1, default=str))
    print(json.dumps(rows, default=str))
