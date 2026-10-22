"""pcb-cjgt step 8 (informational): score step7/on, merge with step4 rows, apply submit rule + park clause, write table.md."""
import json
import re
import subprocess
from pathlib import Path

d = Path("runs/builder/tidy-small-v1")
s7 = sorted(p.name for p in (d / "step7/on").iterdir() if p.is_dir())
sc = d / "step7/score.json"
if not sc.is_file():
    subprocess.run(["uv", "run", "python", "scripts/tidy_small_score.py", str(d / "step7/on"), str(sc)] + s7, check=True,
                   stdout=subprocess.DEVNULL)
r4 = {r["board"]: r for r in json.loads((d / "step4/score.json").read_text())}
r7 = {r["board"]: r for r in json.loads(sc.read_text())}
K = ("m1_vias", "m3_bends_per_10mm", "m2_detour", "m5_side_by_side", "m6_bundles")


def kept(run):
    lg = (run / "run.log").read_text(errors="replace") if (run / "run.log").is_file() else ""
    i = lg.rfind("via-price-second:")
    if i < 0:
        return "?"
    ln = lg[i + 17:].splitlines()[0]
    try:
        j = json.loads(ln)
        return j.get("kept") or "skipped " + str(j.get("skipped"))
    except Exception:
        return ln.strip()[:60]


rows, src = {}, {}
for b, r in r4.items():
    rows[b], src[b] = r, d / "step4/on" / b
for b, r in r7.items():
    rows[b], src[b] = r, d / "step7/on" / b
small = [b for b in rows if "Horticulture" not in b]
L = ["# tidy-small-v1 step 8 (informational, builder numbers)", "",
     "Cells: designer / OFF(v37 e10 r1) / ON. Rows from step7 (fixed gate) for the 11 re-run boards + controls, else step4.", "",
     "| board | clean OFF x3 | clean ON | " + " | ".join(K) + " | kept |", "|" + "---|" * (len(K) + 4)]
cnt = {"m1_vias": 0, "m3_bends_per_10mm": 0}
acted, lost, vias_up, tgt_dn, slow = [], [], [], [], []
T = "ESPLux_Board NiMH-Charger rotorcontrol SynthDrum kitspace_PIS mearm-base prog-cc RASPMINI".split()
for b in sorted(rows):
    r = rows[b]
    k = kept(src[b])
    c = " | ".join("%s / %s / %s" % (r[x]["des"], r[x]["off"], r[x]["on"]) if x in r else "-" for x in K)
    L.append("| %s | %d | %s | %s | %s |" % (b, sum(r["off_clean"]), r["on_clean"], c, k))
    if b not in small:
        continue
    skipped = k.startswith("skipped")
    if sum(r["off_clean"]) == 3 and not r["on_clean"] and not skipped:
        lost.append(b)
    if "m1_vias" in r:
        o, n = r["m1_vias"]["off"], r["m1_vias"]["on"]
        if n > o:
            vias_up.append(b)
        if n < o and any(t in b for t in T):
            tgt_dn.append(b)
    for x in cnt:
        if x in r and r[x]["off"] > 0 and r[x]["on"] <= 0.8 * r[x]["off"]:
            cnt[x] += 1
    if not skipped and r["on_clean"] is False and sum(r["off_clean"]) == 3:
        pass
    m = re.search(r"(\d+)", "")
(d / "step8_table.md").write_text("\n".join(L) + "\n")
(d / "table.md").write_text("\n".join(L) + "\n")
print(json.dumps({"n_small": len(small), "lost_acted": lost, "vias_up": vias_up, "targets_vias_down": tgt_dn,
                  "park_counts": cnt,
                  "unclean_on": [b for b in rows if not rows[b]["on_clean"]],
                  "hort": {b: (rows[b]["on_clean"], kept(src[b])) for b in rows if "Horticulture" in b}}))
