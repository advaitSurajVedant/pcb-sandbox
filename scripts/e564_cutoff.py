"""E564: fixed density cutoff 2.78 on E185's 22 boards. Offline."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "scripts/e563_features.py").read_text().split("v71 = {")[0]
g = {"__file__": str(ROOT / "scripts/e563_features.py"), "__name__": "e563"}
exec(compile(src, "e563", "exec"), g)
feats = g["feats"]
E = ROOT / "runs/builder/e185"
plan = json.load(open(E / "plan.json"))
m = re.search(r"^DATA\s*=.*$", (ROOT / "scripts/e185_features.py").read_text(), re.M)
ns = {"Path": Path, "ROOT": ROOT, "__file__": str(ROOT / "scripts/e185_features.py")}
exec(m.group(0), ns)
DATA = ns["DATA"]
CUT = 2.78
rows = []
for name, c, _ in plan:
    o = {k: json.load(open(E / f"rows/{name}__{k}.json")) for k in ("default", "25", "12", "100")}
    f = feats(str(DATA / name / "unrouted.kicad_pcb"))
    rows.append(dict(board=name, dens=f["conn_per_cm2"], conns=f["conns"], area=f["conns"] / f["conn_per_cm2"],
                     **{("o" + k): o[k].get("opens") for k in o}))
json.dump(rows, open(ROOT / "runs/builder/e564/rows.json", "w"), indent=1)
ok = [r for r in rows if r["dens"] <= 50 and None not in (r["odefault"], r["o25"])]
drop = [r for r in rows if r not in ok]
for r in ok:
    r["pick"] = "25" if r["dens"] < CUT else "default"
    r["rule"] = r["o25"] if r["pick"] == "25" else r["odefault"]
    r["neutral"] = 2.5 <= r["dens"] <= 3.2
tot = lambda k: sum(r[k] for r in ok)
T = dict(rule=tot("rule"), always50=tot("odefault"), always25=tot("o25"),
         always12=sum(r["o12"] or 0 for r in ok), always100=sum(r["o100"] or 0 for r in ok))
big = [r for r in ok if abs(r["o25"] - r["odefault"]) >= 2 and not r["neutral"]]
right = [r for r in big if r["rule"] <= min(r["o25"], r["odefault"])]
share = len(right) / max(1, len(big))
word = "PREDICTS" if T["rule"] < T["always50"] and T["rule"] < T["always25"] and share >= 2 / 3 else "NO"
L = ["| board | conns | area cm2 | dens | o50 | o25 | o12 | o100 | pick | rule | note |", "|" + "---|" * 11]
for r in sorted(ok, key=lambda r: r["dens"]):
    note = ("neutral " if r["neutral"] else "") + ("|diff|>=2" if r in big else "")
    L.append(f"| {r['board'][:30]} | {r['conns']} | {r['area']:.1f} | {r['dens']:.2f} | {r['odefault']} | {r['o25']} | "
             f"{r['o12']} | {r['o100']} | {r['pick']} | {r['rule']} | {note} |")
S = ["# E564 summary (informational, offline, Router v40, one run per cost; default via cost = 50)", "",
     f"**Word: {word}**", f"Totals over {len(ok)} boards: {T}",
     f"|diff|>=2, not neutral: {len(big)} boards; rule picks the lower (ties right) on {len(right)} = {share:.2f} (need >= 0.67)",
     f"Dropped: {[(r['board'], round(r['dens'], 1)) for r in drop]}",
     f"Neutral (2.5-3.2): {[r['board'][:20] for r in ok if r['neutral']]}", "",
     "Caveat: E185 labels look like run noise (one run per cost).", ""] + L
(ROOT / "runs/builder/e564/table.md").write_text("\n".join(L) + "\n")
(ROOT / "runs/builder/e564/summary.md").write_text("\n".join(S) + "\n")
print("\n".join(S[:8]))
