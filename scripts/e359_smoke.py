"""E359 smoke: SRT on karabas-nano and SW1T on srambo_1 in parallel (foreground, <=15 min). Writes runs/builder/e359/step1.txt."""
import subprocess, sys, json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
jobs = [("SRT", "karabas-nano_karabas-nano-revB"), ("SW1T", "srambo_1_srambo_1")]
ps = [subprocess.Popen([sys.executable, str(R / "router/e359_lay.py"), "--arms", a, "--boards", b, "--procs", "1"],
                       cwd=R, stdout=open(R / f"runs/builder/e359/smoke_{a}.log", "w"), stderr=subprocess.STDOUT) for a, b in jobs]
for p in ps:
    try: p.wait(timeout=840)
    except subprocess.TimeoutExpired: p.kill()
out = []
for a, b in jobs:
    wd = R / "runs/builder/e359/lay/work" / b / a
    try:
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        t = lj["timing"]; g = t["groups"]
        out.append(f"{a} {b}: grid_build_s={t['grid_build_s']} total_s={t['total_s']} groups={len(g)} laid={sum(x['laid'] for x in g)} time_unlaid={sum(x.get('why')=='time' for x in g)} max_group_s={max(x['secs'] for x in g) if g else 0}")
    except Exception as e:
        out.append(f"{a} {b}: ERR {e}")
    rows = R / "runs/builder/e359/lay/rows.jsonl"
    if rows.exists():
        for l in rows.read_text().splitlines():
            r = json.loads(l)
            if r.get("board") == b and r.get("arm") == a: out.append("  row " + json.dumps(r)[:300])
(R / "runs/builder/e359/step1.txt").write_text("\n".join(out) + "\n")
print("\n".join(out)[:1800])
