"""pcb-0m7: run one candidate command on the quick suite (data/manifests/quick.json), all boards in parallel.
usage: uv run python scripts/quick_run.py <outdir> [-- command with {input} {output} {budget_s} {seed}]
Default command: router.fr_keepout. Writes <outdir>/results.jsonl (tiers + candidate_info per board, as the
Referee's run_suite rows) and prints one line per board and a summary line. Informational, not a Referee result."""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import metrics  # noqa: E402

man = json.load(open(ROOT / "data/manifests/quick.json"))
out = Path(sys.argv[1]).resolve()
cmd = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else \
    [sys.executable, "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}"]
B = man["budget_s"]
cores = []
for part in man["cores"].split(","):
    a, _, b = part.partition("-")
    cores += list(range(int(a), int(b or a) + 1))
n = len(man["boards"])
per = max(1, len(cores) // n)


def src(b):
    if b["src"] == "dev-v2":
        return ROOT / "data/boards" / b["id"] / "input.kicad_pcb"
    return ROOT / "runs/suites/dev" / b["id"] / "input.kicad_pcb"


def one(ix_b):
    ix, b = ix_b
    d = out / b["id"]
    d.mkdir(parents=True, exist_ok=True)
    inp = src(b)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = inp.with_suffix(ext)
        if s.exists():
            (d / ("input" + ext)).write_bytes(s.read_bytes())
    (d / "input.kicad_pcb").write_bytes(inp.read_bytes())
    o = d / "output.kicad_pcb"
    mycores = cores[ix * per:(ix + 1) * per] or cores
    c = ["taskset", "-c", ",".join(map(str, mycores))] + [
        x.format(input=d / "input.kicad_pcb", output=o, budget_s=B, seed=0) for x in cmd]
    t = time.time()
    row = {"board": b["id"], "why": b["why"]}
    try:
        with open(d / "candidate.log", "w") as lf:
            p = subprocess.run(c, stdout=lf, stderr=subprocess.STDOUT, cwd=ROOT, timeout=B + 90)
        row["exit"] = p.returncode
    except subprocess.TimeoutExpired:
        row["exit"] = "timeout"
    wall = time.time() - t
    row["wall_s"] = round(wall, 1)
    tail = [ln for ln in (d / "candidate.log").read_text(errors="replace").splitlines() if ln.startswith("{")]
    row["candidate_info"] = json.loads(tail[-1]) if tail and len(tail[-1]) < 4000 else None
    if o.exists():
        t1 = time.time()
        row["tiers"] = metrics.tiers(d / "input.kicad_pcb", o, wall)
        row["score_s"] = round(time.time() - t1, 1)
    return row


t0 = time.time()
with ThreadPoolExecutor(n) as ex:
    rows = list(ex.map(one, enumerate(man["boards"])))
total = time.time() - t0
with open(out / "results.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
nclean = 0
for r in rows:
    t = r.get("tiers") or {}
    nclean += bool(t.get("clean_pass"))
    line = {k: t.get(k) for k in ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors")}
    line.update(board=r["board"], wall_s=r["wall_s"], exit=r["exit"])
    print(json.dumps(line))
print(json.dumps({"summary": True, "n": n, "clean": nclean, "total_wall_s": round(total, 1), "budget_s": B}))
