"""Planner alone (no routing): value() of stored state 0 of each of the 8 boards and the sets each rule plans.
usage: python3 scripts/js_pv2_plan.py <a|b> <outdir>   writes <outdir>/plan_<route>.tsv"""
import hashlib
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
sys.path.insert(0, "scripts")
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
from js_pv2_common import BOARDS, wd  # noqa: E402
from router.search import loop  # noqa: E402

route, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
rows = ["board\tstate0_sha256\tunconnected_value\topen_table\tsets_base\tsets_one\trip_left_out\tnote"]
for b, (_, conn, oa, ob, sa, sb) in BOARDS.items():
    d = Path(wd(b, route)).resolve()
    s0, inp = d / "routed.kicad_pcb", d / "placed.kicad_pcb"
    sha = hashlib.sha256(s0.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as w:
        v = loop.value(s0, inp, Path(w), time.monotonic() + 120)
        base = loop.rip_sets(v, 1)
        one, left = loop.rule_one_sets(v)
    u = v["unconnected"]
    note = "NOT RUN: unconnected 0" if u == 0 else ("NOT RUN: no sets" if not base and not one else "")
    rows.append("\t".join(map(str, [b, sha, u, oa if route == "a" else ob, len(base), len(one), len(left), note])))
(out / f"plan_{route}.tsv").write_text("\n".join(rows) + "\n")
print("\n".join(r.replace("\t", " ")[:150] for r in rows))
