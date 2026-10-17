"""pcb-15lw step 2 fast loop (informational): pin-v34 command plus --bundle-ripup, one route per board (300 s, CPUs
0-7,16-23), targets (pwm-2420-lus dev-v2, LiPoSensor place-v2) and 5 dev-v2 controls clean in all 3 v34 runs (with
predicted bundles). OFF side = the Referee's stored v34 runs. usage: bundle_ripup_fast.py run|table [OUTDIR]"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/builder/grouping-model/w2/fast"
E = ROOT / "runs/eval"
DEV = E / "fr-keepout@v34-e9-r1/dev-v2-rs"
PL = E / "joint-search-v5-place-v2-rs-e9-pin34-r1/place-v2-rs"
SW = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal"]
CPUS = "0-7,16-23"
TARGETS = [("dev-pwm-2420-lus", DEV / "pcbench__pwm-2420-lus_pwm-2420-lus/s0/input.kicad_pcb"),
           ("pl-LiPoSensor", PL / "LiPoSensor_lipo_sensor/place/placed.kicad_pcb")]


def _res(i):
    return {json.loads(x)["board"]: json.loads(x) for x in open(E / f"fr-keepout@v34-e9-r{i}/dev-v2-rs/results.jsonl")}


def controls(n=5):
    r = [_res(i) for i in (1, 2, 3)]
    suite = {b["id"]: b["stats"]["pads"] for b in json.load(open(ROOT / "eval/suites/dev-v2.json"))["boards"]}
    ok = []
    for b in r[0]:
        if all(x[b]["tiers"].get("clean_pass") for x in r) and suite.get(b, 999) <= 250:
            p = ROOT / "runs/builder/grouping-model/pred" / (b.removeprefix("pcbench__") + ".json")
            nb = len(json.load(open(p))["bundles"]) if p.exists() else 0
            if nb and (r[0][b]["runtime_s"] or 999) < 200:
                ok.append((-nb, b))
    return [("dev-" + b.removeprefix("pcbench__"), DEV / b / "s0/input.kicad_pcb") for _, b in sorted(ok)[:n]]


def run():
    procs = []
    for k, src in TARGETS + controls():
        d = OUT / k
        d.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            s = src.parent / (src.stem + ext)
            if s.exists():
                shutil.copyfile(s, d / ("input" + ext))
        cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
               str(d / "routed.kicad_pcb"), "300", "0"] + SW + ["--bundle-ripup"]
        (d / "cmd.txt").write_text(" ".join(cmd))
        procs.append((d, subprocess.Popen(cmd, stdout=open(d / "out.json", "w"), stderr=open(d / "candidate.log", "w"),
                                          cwd=ROOT)))
    for d, p in procs:
        p.wait(timeout=480)
    table()


def table():
    rows = ["| board | ON final | bundle_ripup | fallback after | total s |", "|---|---|---|---|---|"]
    for d in sorted(OUT.iterdir()):
        if not d.is_dir():
            continue
        try:
            j = json.loads([x for x in (d / "out.json").read_text().splitlines() if x.startswith("{")][-1])
        except Exception:  # noqa: BLE001
            j = {}
        br = j.get("bundle_ripup") or {}
        rows.append("| %s | %s | before %s after %s kept %s attempts %s %s | %s | %s |" % (
            d.name, (j.get("fallback") or {}).get("after"), br.get("before"), br.get("after"), br.get("kept"),
            [(a.get("net"), a.get("kept"), a.get("blocked_by")) for a in br.get("attempts", [])][:4], br.get("error", ""),
            (j.get("fallback") or {}).get("after"), j.get("total_s")))
    (OUT.parent / "fast.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows)[:2500])


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else table()
