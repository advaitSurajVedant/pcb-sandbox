"""pcb-fhis: usage OFF|ON. Seeds 1-3 concurrently, then kicad-cli drc; prints <=10 lines, details in summary json."""
import collections, json, os, re, subprocess, sys, time
from pathlib import Path
mode = sys.argv[1]
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
procs = []
for s in (1, 2, 3):
    env = dict(os.environ, PYTHONHASHSEED=str(s))
    procs.append((s, subprocess.Popen(["uv", "run", "python", "scripts/fr_post_guard.py", mode, "h%d" % s], env=env), time.time()))
res = {}
for s, p, t in procs:
    p.wait()
    D = Path("runs/builder/fr-keepout-near/guard/%s-h%d" % (mode, s))
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors",
                    "-o", str(D / "drc.json"), str(D / "routed.kicad_pcb")], capture_output=True)
    d = json.load(open(D / "drc.json"))
    v = collections.Counter(x["type"] for x in d["violations"])
    log = (D / "run.log").read_text().splitlines()

    def pick(pat):
        return [l[:200] for l in log if re.search(pat, l)]

    res[s] = {"run_s": round(time.time() - t), "unconn": len(d.get("unconnected_items", [])),
              "track_dangling": v.get("track_dangling", 0), "fallback": pick(r"fallback"), "dangling": pick(r"dangling-clean"),
              "guard": pick(r"dangling-guard"), "retry": pick(r"retry")}
    print(s, {k: res[s][k] for k in ("run_s", "unconn", "track_dangling")}, flush=True)
json.dump(res, open("runs/builder/fr-keepout-near/guard/summary-%s.json" % mode, "w"), indent=1)
