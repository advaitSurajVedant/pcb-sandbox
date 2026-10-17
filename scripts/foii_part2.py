"""pcb-foii PART 2: Freerouting net-order test. usage: foii_part2.py run | table. Boards routed OFF/ON at once."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/grouping-model/step4/p2"
BOARDS = {"mppt": "pcbench__mppt-2420-hc_mppt-2420-hc", "dropbot": "pcbench__kitspace_dropbot-front-panel"}
SW = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal"]
CPUS = "0-7,16-23"


def run():
    procs = []
    for k, b in BOARDS.items():
        src = ROOT / "runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs" / b / "s0"
        for side in ("off", "on"):
            d = OUT / f"{k}-{side}"
            d.mkdir(parents=True, exist_ok=True)
            for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
                if (src / f"input{ext}").exists():
                    shutil.copyfile(src / f"input{ext}", d / f"input{ext}")
            cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                   str(d / "routed.kicad_pcb"), "300", "0"] + SW + (["--fr-bundle-first"] if side == "on" else [])
            procs.append((d, subprocess.Popen(cmd, stdout=open(d / "out.json", "w"), stderr=open(d / "err.txt", "w"), cwd=ROOT)))
    for d, p in procs:
        p.wait(timeout=480)


def last(d):
    try:
        return json.loads([x for x in (d / "out.json").read_text().splitlines() if x.startswith("{")][-1])
    except Exception:
        return {}


def table():
    rows = ["| board | side | fr unrouted | total s | bundle_first | ses sha |", "|---|---|---|---|---|---|"]
    for k in BOARDS:
        sh = {}
        for side in ("off", "on"):
            d = OUT / f"{k}-{side}"
            j = last(d)
            ses = d / "fr-work/board.ses"
            sh[side] = hashlib.sha1(ses.read_bytes()).hexdigest()[:10] if ses.exists() else None
            rows.append(f"| {k} | {side} | {(j.get('fr_final') or {}).get('unrouted')} | {j.get('total_s')} | "
                        f"{j.get('bundle_first')} | {sh[side]} |")
        rows.append(f"| {k} | identical ses | {sh['off'] == sh['on']} | | | |")
    (OUT.parent / "part2.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else table()
