"""pcb-oz62 step 3 fast loop (informational): v40's registered command + --post-retries 2, budget 560 s, CPUs 0-7,16-23.
Horticulture + mppt-2420-hc x3 runs, 5 controls (clean in all 3 v40 e11 runs, the 2 longest runtime_s first) x1 run.
Inputs = the Referee's stored dev-v2-rs2 inputs with their rule files beside. Score = the suite's way as far as the
router can do it itself: kicad-cli drc on the routed board beside its rule files, unconnected + errors beyond the input's.
OFF = the Referee's stored v40 e11 rows. usage: post_retry_fast.py run|table"""
import collections
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/builder/fr-keepout-v43/fast"
E = ROOT / "runs/eval"
V40 = "fr-keepout@v40-e11-r%d/dev-v2-rs2"
CPUS = "0-7,16-23"
BUDGET = "560"
SW = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
      "--dangling-clean", "--power-pour-after", "--retry-left", "--post-retries", "2"]


def _res(i):
    return {json.loads(x)["board"]: json.loads(x) for x in open(E / (V40 % i) / "results.jsonl")}


def jobs():
    r = [_res(i) for i in (1, 2, 3)]
    hort = [b for b in r[0] if "Horticulture" in b][0]
    mppt = [b for b in r[0] if "mppt-2420-hc" in b][0]
    clean = [b for b in r[0] if all(b in x and x[b]["tiers"].get("clean_pass") for x in r)]
    ctrl = sorted((b for b in clean if b not in (hort, mppt)), key=lambda b: -max(x[b]["runtime_s"] for x in r))
    rest = ctrl[2:]
    sel = ctrl[:2] + rest[::max(1, len(rest) // 3)][:3]
    out = [(hort, n) for n in (1, 2, 3)] + [(mppt, n) for n in (1, 2, 3)] + [(b, 1) for b in sel]
    return out


def run():
    procs = []
    for b, n in jobs():
        src = E / (V40 % n) / b / "s0"
        d = OUT / ("%s-r%d" % (b.removeprefix("pcbench__")[:30], n))
        d.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if (src / ("input" + ext)).exists():
                shutil.copyfile(src / ("input" + ext), d / ("input" + ext))
        cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
               str(d / "routed.kicad_pcb"), BUDGET, "0"] + SW
        (d / "cmd.txt").write_text(" ".join(cmd))
        procs.append((d, subprocess.Popen(cmd, stdout=open(d / "out.json", "w"), stderr=open(d / "candidate.log", "w"),
                                          cwd=ROOT)))
    for d, p in procs:
        try:
            p.wait(timeout=800)
        except subprocess.TimeoutExpired:
            p.kill()
    table()


def drc(pcb):
    out = pcb.parent / (pcb.stem + "-drc.json")
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all",
                    "--all-track-errors", "-o", str(out), str(pcb)], capture_output=True)
    d = json.load(open(out))
    return len(d.get("unconnected_items", [])), collections.Counter(x["type"] for x in d["violations"])


def table():
    rows = ["| run | unconnected | extra errors | post_retry lines | total s |", "|---|---|---|---|---|"]
    for d in sorted(p for p in OUT.iterdir() if p.is_dir() and p.name != "specs"):
        try:
            if not (d / "routed.kicad_pcb").exists():
                raise FileNotFoundError("no routed board")
            iu, iv = drc(d / "input.kicad_pcb")
            ru, rv = drc(d / "routed.kicad_pcb")
            extra = {k: v - iv.get(k, 0) for k, v in rv.items() if v - iv.get(k, 0) > 0}
            pr = [x.strip()[:160] for x in (d / "candidate.log").read_text().splitlines() if "post_retry" in x][:3]
            tot = ""
            try:
                tot = json.loads([x for x in (d / "out.json").read_text().splitlines() if x.startswith("{")][-1]).get("total_s")
            except Exception:  # noqa: BLE001
                pass
            rows.append("| %s | %s (input %s) | %s | %s | %s |" % (d.name, ru, iu, extra, pr, tot))
        except Exception as e:  # noqa: BLE001
            rows.append("| %s | error %s | | | |" % (d.name, str(e)[:80]))
    (OUT / "table.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows)[:1800])


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else table()
