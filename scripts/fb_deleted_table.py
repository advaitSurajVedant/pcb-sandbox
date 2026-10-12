"""pcb-koml: aggregate runs/builder/fb-deleted/rows/*.json into table.tsv and summary.json; prints the counts.
Word rule (fixed in the spec): CLEARANCE-MODEL if R+G >= 60% of all dropped groups AND >= 60% of dev-v2's, in both
replays; SELF if S >= 50% in both; MIXED otherwise; UNSETTLED if the replays give different words or >= 3 boards fail
the witness. Replay k of every board is read as one 'replay' (k = 0, 1)."""
import json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "runs/builder/fb-deleted"
rows = [json.loads(p.read_text()) for p in sorted((OUT / "rows").glob("*.json"))]
lines = ["suite\tboard\treplay\tgroup\tnets\tclass\ttype\tother_item\tother_net\tother_shape\trequired\tactual\tused\tgroup_vclasses"]
cnt = {}
for r in rows:
    if r["witness"] != "pass" and not r["witness"].startswith("n/a"):
        continue
    for rp in r["replays"]:
        for g in rp["groups"]:
            cnt.setdefault((r["suite"], rp["k"]), Counter())[g["class"]] += 1
            # one line per violation naming the group (the group's class on each)
            for v in g["viol"] or [{}]:
                lines.append("\t".join(str(x) for x in (
                    r["suite"], r["board"], rp["k"] + 1, g["group"], g["net"], g["class"], v.get("type"),
                    v.get("other"), v.get("other_net"), v.get("other_shape"), v.get("required"), v.get("actual"),
                    r["used"]["used_mm"], json.dumps(g["vclasses"]))))
(OUT / "table.tsv").write_text("\n".join(lines) + "\n")
out = {"left_out": [r["board"] for r in rows if r["witness"] == "fail"], "per_replay": {}}
words = []
for k in (0, 1):
    allc, devc = Counter(), Counter()
    for (suite, kk), c in cnt.items():
        if kk == k:
            allc += c
            if suite == "dev-v2":
                devc += c
    na, nd = sum(allc.values()), sum(devc.values())
    rg_all = (allc["R"] + allc["G"]) / na if na else 0
    rg_dev = (devc["R"] + devc["G"]) / nd if nd else 0
    s_all = allc["S"] / na if na else 0
    if len(out["left_out"]) >= 3:
        w = "UNSETTLED"
    elif rg_all >= .6 and rg_dev >= .6:
        w = "CLEARANCE-MODEL"
    elif s_all >= .5:
        w = "SELF"
    else:
        w = "MIXED"
    words.append(w)
    out["per_replay"][k + 1] = {"word": w, "all": dict(allc), "dev-v2": dict(devc), "n_all": na, "n_dev": nd,
                                "RG_all": round(rg_all, 3), "RG_dev": round(rg_dev, 3), "S_all": round(s_all, 3)}
out["word"] = words[0] if words[0] == words[1] else "UNSETTLED"
out["by_suite"] = {f"{s}/r{k + 1}": dict(c) for (s, k), c in sorted(cnt.items())}
(OUT / "summary.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
