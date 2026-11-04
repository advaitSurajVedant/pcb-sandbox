"""E344: exit-rule baseline (Rule aimed at the designer's exit point) next to Rule / Search, per split. Writes runs/builder/e344/exit_rule.txt"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/e344"
ex = {(r["board"], r["i"]): r for r in map(json.loads, open(O / "rows_exit.jsonl"))}
rows = [json.loads(l) for l in open(O / "rows.jsonl")]
sp = json.load(open(R / "runs/builder/e076/splits.json"))
out = []
for name, sel in (("train", set(sp["train"])), ("val", set(sp["val"]))):
    rs = [r for r in rows if r["board"] in sel]
    n = len(rs)
    if not n:
        continue
    e = [ex[(r["board"], r["i"])] for r in rs]
    sh = lambda L, k: round(sum(1 for r in L if r[k]) / n, 3)
    out.append(f"{name}: windows {n}, boards {len({r['board'] for r in rs})}")
    out.append(f"  pad-pass / within-0.2:  designer {sh(rs,'D_pass')} / -  |  Rule(lane) {sh(rs,'R_pass')} / {sh(rs,'R_close')}"
               f"  |  Rule(exit) {sh(e,'E_pass')} / {sh(e,'E_close')}  |  Search {sh(rs,'S_pass')} / {sh(rs,'S_close')}")
(O / "exit_rule.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
