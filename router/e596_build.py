"""E596 (E594 step 6): build avr_frs layouts into runs/e596: candidates 6-15 x 3 fills + FREE x3, pre-route gate,
cand_vs_designer.md, plan.json (route only gated layouts, sha256 recorded). Does not route.
usage: uv run python router/e596_build.py build gate report   (then routes)"""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L  # noqa: E402
from router.place import bigfirst_any as G  # noqa: E402
from router.place import pcb_ops  # noqa: E402

OUT = ROOT / "runs/e596"
L.OUT = OUT
NAME = L.BOARDS["avr"]
SETS = ["state0", "spread0", "ch0.7"]
IDS = list(range(6, 16))


def cands():
    S = L.V10 / NAME / "place"
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    ch = G.chain(d)
    free = ROOT / "runs/e593/arms" / NAME / "FREE-state0/placed.kicad_pcb"
    fp = L.poses(free.read_text())
    ours = {r: fp[r][:3] for r in ch["big"] if r in fp}
    return G.candidates_any(d, ours), ch


def build():
    cs, _ = cands()
    jobs = [("FREE", s, {}) for s in SETS]
    for i in IDS:
        for s in SETS:
            jobs.append(("C%03d" % i, s, {r: tuple(v) for r, v in cs[i]["poses"].items()}))
    with ThreadPoolExecutor(3) as ex:
        infos = list(ex.map(lambda j: L.build_layout(NAME, j[0], j[1], j[2]), jobs))
    for x in infos:
        x["board"] = NAME
    (OUT / "built.json").write_text(json.dumps({"layouts": infos, "settings": SETS}, indent=1))
    print(len(infos), "built; p0 fail:", [(x["arm"], x["setting"]) for x in infos if not x["p0"]])


def gate():
    import e594_preroute as P
    plan = json.load(open(OUT / "built.json"))
    n_ok = n_no = 0
    for x in plan["layouts"]:
        d = ROOT / x["dir"]
        c = P.count(P.drc(d / "placed.kicad_pcb", d)) if x["p0"] else None
        x["gate"] = c and {k: c[k] for k in ("shorts", "clearance", "zero_gap", "kinds")}
        x["route"] = bool(x["p0"] and c and c["shorts"] == 0 and c["clearance"] == 0 and c["zero_gap"] == 0
                          and x.get("pin_exact", True))
        x["sha256"] = hashlib.sha256((d / "placed.kicad_pcb").read_bytes()).hexdigest()
        n_ok += x["route"]
        n_no += not x["route"]
    (OUT / "plan.json").write_text(json.dumps(plan, indent=1))
    print("gate: route", n_ok, "no-vote", n_no, [(x["arm"], x["setting"]) for x in plan["layouts"] if not x["route"]])


def report():
    cs, ch = cands()
    big = sorted(ch["big"])
    dt, dp = L.designer_targets(NAME, big)
    lines = ["# avr_frs: E594 candidates v designer's big parts (state0 fill, pinned poses)",
             "big parts: %s" % " ".join(big), "",
             "| cand | params | mean mm | max mm | turn match | worst part |", "|---|---|---|---|---|---|"]
    for i in IDS:
        p = cs[i]["poses"]
        offs, tm = [], 0
        for r in big:
            if r not in p or r not in dt:
                continue
            o = ((p[r][0] - dt[r][0]) ** 2 + (p[r][1] - dt[r][1]) ** 2) ** .5
            offs.append((o, r))
            tm += abs((p[r][2] - dt[r][2] + 180) % 360 - 180) < 0.5
        offs.sort()
        lines.append("| C%03d | %s | %.1f | %.1f | %d/%d | %s |" % (i, json.dumps(cs[i]["params"])[:60],
                     sum(o for o, _ in offs) / len(offs), offs[-1][0], tm, len(offs), offs[-1][1]))
    (OUT / "cand_vs_designer.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[3:]))


def main():
    for m in sys.argv[1:]:
        {"build": build, "gate": gate, "report": report}[m]()
    if sys.argv[1:] == ["build", "gate", "report"]:   # then route the gated layouts, serially, in this job
        import subprocess
        sys.exit(subprocess.call([sys.executable, "router/e589_launch.py", "--route", "--out", "runs/e596"], cwd=str(ROOT)))


main()
