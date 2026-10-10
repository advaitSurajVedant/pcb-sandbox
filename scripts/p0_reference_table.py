"""pcb-9cz: rows.jsonl -> table.tsv (classes from fields only) and a one-line summary."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "runs/builder/p0-ref-split"
rows = {}
for ln in (OUT / "rows.jsonl").read_text().splitlines():
    r = json.loads(ln)
    rows[r["board"]] = r
hdr = ["board", "scorer_ok", "area_ok", "n_pairs", "min_mm2", "max_mm2", "a_scorer_ok", "b_area_false",
       "c_both_courtyard", "d_no_courtyard", "all_d", "e_fixed", "f_other", "exception", "kicad_free_pairs"]
lines = ["\t".join(hdr)]
S = dict(n=0, ok=[], all_d=0, c=0, e=0, b=0, exc=0, lo=None, hi=None, f=0)
for b in sorted(rows):
    r = rows[b]
    S["n"] += 1
    if r.get("exception"):
        S["exc"] += 1
        lines.append("\t".join([b, "", "", "", "", "", "", "", "", "", "", "", "", r["exception"], ""]))
        continue
    ps = r["pairs"]
    mm = [p["mm2"] for p in ps]
    a = bool(r["ok"])
    bf = r["area_ok"] is False
    c = any(p["pa"]["courtyard"] is True and p["pb"]["courtyard"] is True for p in ps)
    d = any(p["pa"]["courtyard"] is False or p["pb"]["courtyard"] is False for p in ps)
    alld = bool(ps) and all(p["pa"]["courtyard"] is False or p["pb"]["courtyard"] is False for p in ps)
    e = any(p["pa"]["fixed"] or p["pb"]["fixed"] for p in ps)
    # reasons that are not a pair line, area, keepout/outside: text kept
    other = [x for x in r["reasons"] if " overlaps " not in x or "(no courtyard: pad box" not in x]
    other = [x for x in other if "no board area" not in x]
    f = bool(other)
    S["ok"] += [b] if a else []
    S["all_d"] += alld
    S["c"] += c
    S["e"] += e
    S["b"] += bf
    S["f"] += f
    if mm:
        S["lo"] = min(mm + ([S["lo"]] if S["lo"] is not None else []))
        S["hi"] = max(mm + ([S["hi"]] if S["hi"] is not None else []))
    lines.append("\t".join(map(str, [b, a, r["area_ok"], len(ps), min(mm) if mm else "", max(mm) if mm else "",
                                     a, bf, c, d, alld, e, ("; ".join(other)[:200] if f else ""), "",
                                     r["kicad_free_pairs"]])))
(OUT / "table.tsv").write_text("\n".join(lines) + "\n")
print(json.dumps(S))
