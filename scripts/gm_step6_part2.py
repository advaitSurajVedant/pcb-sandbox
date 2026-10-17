"""pcb-zqq3 PART 2: --bundle-order ON side, 1 route per board, all at once on CPUs 0-7,16-23. usage: run | table."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/grouping-model/step6/p2"
E = ROOT / "runs/eval"
DEV = E / "fr-keepout@v34-e9-r1/dev-v2-rs"
PL = E / "joint-search-v5-place-v2-rs-e9-pin34-r1/place-v2-rs"
SW = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal"]
CPUS = "0-7,16-23"


def results(path):
    return {json.loads(x)["board"]: json.loads(x) for x in open(path)}


def pick():
    d1, d2, d3 = (results(E / ("fr-keepout@v34-e9-r%d/dev-v2-rs/results.jsonl" % i)) for i in (1, 2, 3))
    p1 = results(PL / "rows.jsonl")
    p2 = results(E / "joint-search-v5-place-v2-rs-e9-pin34-r2/place-v2-rs/rows.jsonl")
    suite = {b["id"]: b["stats"]["pads"] for b in json.load(open(ROOT / "eval/suites/dev-v2.json"))["boards"]}
    dc = [b for b in d1 if all(d[b]["tiers"].get("clean_pass") for d in (d1, d2, d3)) and suite.get(b, 999) <= 250
          and (d1[b]["runtime_s"] or 999) < 150]
    pc = [b for b in p1 if p1[b]["tiers"].get("clean_pass") and p2.get(b, {}).get("tiers", {}).get("clean_pass")
          and (p1[b]["router"]["wall_s"] or 999) < 150]
    jobs = [("LiPoSensor", PL / "LiPoSensor_lipo_sensor" / "place/placed.kicad_pcb")]
    for b in sorted(dc, key=lambda b: -suite[b])[:3]:
        jobs.append(("dev-" + b.removeprefix("pcbench__"), DEV / b / "s0/input.kicad_pcb"))
    for b in sorted(pc)[:2]:
        jobs.append(("pl-" + b, PL / b / "place/placed.kicad_pcb"))
    return jobs


def run():
    procs = []
    for k, src in pick():
        d = OUT / k
        d.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            s = src.parent / (src.stem + ext)
            if s.exists():
                shutil.copyfile(s, d / ("input" + ext))
        cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
               str(d / "routed.kicad_pcb"), "300", "0"] + SW + ["--bundle-order"]
        (d / "cmd.txt").write_text(" ".join(cmd))
        procs.append((d, subprocess.Popen(cmd, stdout=open(d / "out.json", "w"), stderr=open(d / "err.txt", "w"), cwd=ROOT)))
    for d, p in procs:
        p.wait(timeout=480)


def table():
    rows = ["| board | ON final [shorts,opens,drc] | fallback | total s | OFF (Referee run) |", "|---|---|---|---|---|"]
    for d in sorted(OUT.iterdir()):
        if not d.is_dir():
            continue
        try:
            j = json.loads([x for x in (d / "out.json").read_text().splitlines() if x.startswith("{")][-1])
        except Exception:
            j = {}
        rows.append("| %s | %s | %s | %s | |" % (d.name, j.get("final") or j.get("reroute"), j.get("fallback"), j.get("total_s")))
    (OUT.parent / "part2.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows)[:3000])


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else table()
