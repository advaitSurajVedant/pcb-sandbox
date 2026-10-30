"""E223 step 2: per-bundle table from the bundles.jsonl files -> runs/builder/e223/step2.md. usage: e223_report.py"""
import json
from pathlib import Path

R = Path("runs/builder/e223")


def rows(files):
    seen = {}
    for f in files:
        p = R / f / "bundles.jsonl"
        if p.exists():
            for ln in p.read_text().splitlines():
                d = json.loads(ln)
                seen[d["bundle"]] = d   # later file wins (the rerun with a working Freerouting budget)
    return [seen[k] for k in sorted(seen)]


def table(rs):
    out = ["| bundle | wires | laid | room nets cut (would cut) | opens before -> core -> after FR | new DRC (FR copper) | accepted | mm before -> after | rows before -> after |",
           "|---|---|---|---|---|---|---|---|---|"]
    for d in rs:
        out.append("| %d %s | %d | %s | %s (%s) | %s -> %s -> %s | %s | %s | %s -> %s | %s -> %s |" % (
            d["bundle"], "-".join(d.get("ends") or []), d["wires"], d.get("laid"), len(d.get("cut_nets", [])), d.get("room_would_cut", "-"),
            d["opens_before"], d.get("opens_after_core"), d.get("opens_after"), d.get("fr_new_drc") or d.get("new_drc") or "-",
            "yes" if d.get("accepted") else "no", d.get("mm_before"), d.get("mm_after"), d.get("grouped_before"), d.get("grouped_after")))
    return "\n".join(out)


k = rows(["s2k_t", "s2k_a", "s2k_b", "s2k_c"])
p = rows(["s2p_a"])
open(R / "step2.md", "w").write("# E223 step 2 per-bundle tables (informational)\n\n## karabas-nano\n" + table(k) + "\n\n## P8000\n" + table(p) + "\n")
print(len(k), sum(1 for d in k if d.get("accepted")), len(p), sum(1 for d in p if d.get("accepted")))
