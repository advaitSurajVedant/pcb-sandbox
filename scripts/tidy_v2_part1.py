"""pcb-mi9j part 1 (informational): straightening pass on v37 e10 r1 small boards; DRC kept-if-same."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, layout, metrics  # noqa: E402
from router.tidy import straighten  # noqa: E402

V = Path("runs/builder/tidy-small-v2")
R = [Path(f"runs/eval/fr-keepout@v37-e10-r{i}/dev-v2-rs2") for i in (1, 2, 3)]
des = {}
for ln in Path("runs/builder/pcb-7rus/metrics.jsonl").read_text().splitlines():
    r = json.loads(ln)
    if r["side"] == "designer":
        des[r["board"]] = r
cl = {}
for i in (1, 2, 3):
    for ln in (R[i - 1] / "results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        cl[r["board"]] = cl.get(r["board"], 0) + bool(r["tiers"].get("clean_pass"))
boards = [b for b in sorted(des) if cl.get(b) == 3]
only = sys.argv[1:]
if only:
    boards = [b for b in boards if any(o in b for o in only)]
res = {}
t0 = time.time()
for pb in boards:
    d = R[0] / pb / "s0"
    out = V / pb
    out.mkdir(parents=True, exist_ok=True)
    for f in ("routed.kicad_pro", "routed.kicad_dru"):
        if (d / f).is_file():
            (out / ("straight" + f[6:])).write_bytes((d / f).read_bytes())
    rj = d / "input.rules.json"
    c = layout.c_of(json.loads(rj.read_text())) if rj.is_file() else 0.2
    try:
        st = straighten.straighten(d / "routed.kicad_pcb", out / "straight.kicad_pcb", d / "input.kicad_pcb", c)
    except Exception as e:
        res[pb] = {"err": repr(e)[:200]}
        print(pb, "ERR", repr(e)[:150], flush=True)
        continue
    kept = None
    if st["edits"]:
        a = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY)
        b = drc.run(out / "straight.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY)
        kept = b["errors"] <= a["errors"] and b["unconnected"] <= a["unconnected"] and b["shorts"] <= a["shorts"]
        st["drc_before"] = [a["errors"], a["unconnected"]]
        st["drc_after"] = [b["errors"], b["unconnected"]]
    st["kept"] = kept
    res[pb] = st
    print(pb[8:30], {k: st[k] for k in ("chains", "edits", "removed_turns", "kept")}, round(time.time() - t0), flush=True)
(V / "part1_raw.json").write_text(json.dumps(res, indent=1))
