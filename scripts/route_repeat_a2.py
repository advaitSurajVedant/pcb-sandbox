"""pcb-r6xi PART A step 2: 10 + 10 (PYTHONHASHSEED=0) isolated fallback() runs on one pre_fallback board, one process each.
usage: route_repeat_a2.py <rx dir name, e.g. rx1>"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder/route-repeat"
rx = sys.argv[1]
rows = ["run\tseed\tpre\tpath_net\tpath_ok\tpath_copper_sha\taccepted\tscore_after\tdrc_sha_per_eval\tnew_drc\tua>ub\tunconnected_items_0"]
for k in range(20):
    seed = "0" if k >= 10 else "random"
    env = dict(os.environ)
    if seed == "0":
        env["PYTHONHASHSEED"] = "0"
    else:
        env.pop("PYTHONHASHSEED", None)
    w = B / f"fb-{rx}" / f"r{k:02d}"
    p = subprocess.run([sys.executable, str(ROOT / "scripts/route_repeat_fb.py"), str(B / rx / "keep/pre_fallback.kicad_pcb"),
                        str(B / rx / "fr-work/input.kicad_pcb"), str(w)], env=env, capture_output=True, text=True, cwd=ROOT)
    try:
        j = json.loads([x for x in p.stdout.splitlines() if x.startswith("{")][-1])
        rec = json.loads((w / "rec.json").read_text())
    except Exception as e:
        rows.append(f"{k}\t{seed}\terror {type(e).__name__} {p.stderr[-80:]!r}")
        continue
    paths = ";".join(f"{a}" for a, _, _ in j["paths"])
    new = [x for d in rec["drc"][1:] for x in d["new"]]
    types = sorted({n[1] for n in new})
    rows.append("\t".join([str(k), seed, j["pre"], paths, ",".join(str(o) for _, o, _ in j["paths"]),
                           ",".join(str(h) for _, _, h in j["paths"]), str(j["added"]), str(j["after"]),
                           ",".join(d[3] for d in j["drc"]), "/".join(types),
                           ",".join(p["ua"][:8] + ">" + p["ub"][:8] for p in rec["paths"]),
                           " | ".join(" -> ".join(x[1][:40] for x in v) for v in rec["unc0"])[:200]]))
(B / f"a2-{rx}.tsv").write_text("\n".join(rows) + "\n")
print("\n".join(r.split("\t", 1)[0] + " " + r.split("\t", 2)[1] + " " + "\t".join(r.split("\t")[6:9]) for r in rows[1:]))
