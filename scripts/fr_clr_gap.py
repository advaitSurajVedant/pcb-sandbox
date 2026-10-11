"""pcb-0suz part A: per board of dev-v2, dev-v1 (dev), place-v1: pad_to_mask_clearance vs smallest clearance in the DSN
the frozen router handed to Freerouting (stored fr-work/board.dsn of v21's e6 aa1 run; place-v1: mask_vs_clearance.tsv).
Joins T2 / deleted_copper / mask bridges of aa1..aa3. Writes runs/builder/fr-clearance-trial/gap.tsv + gap_summary.json."""
import json
import pathlib
import re

R = pathlib.Path(__file__).resolve().parents[1]
OUT = R / "runs/builder/fr-clearance-trial"


def rows(p):
    f = p / "results.jsonl"
    if not f.exists():
        return {}
    return {json.loads(x)["board"]: json.loads(x) for x in f.read_text().splitlines() if x.strip()}


out = ["suite\tboard\tpad_to_mask\tdsn_min_clearance\tgap\tT2_1\tT2_2\tT2_3\tdel_1\tdel_2\tdel_3\tmask_1\tmask_2\tmask_3"]
for suite, sub in (("dev-v2", "dev-v2"), ("dev-v1", "dev")):
    runs = [R / f"runs/eval/fr-keepout@v21-e6-aa{i}/{sub}" for i in (1, 2, 3)]
    rs = [rows(p) for p in runs]
    for b in sorted(rs[0]):
        w = runs[0] / b / "s0"
        pcb = (w / "input.kicad_pcb").read_text(errors="replace")
        m = re.search(r"\(pad_to_mask_clearance ([-\d.]+)\)", pcb)
        ptm = float(m.group(1)) if m else 0.0
        dsn = w / "fr-work/board.dsn"
        cl = []
        if dsn.exists():
            cl = [float(x) / 1000 for x in re.findall(r"\(clearance ([\d.]+)", dsn.read_text(errors="replace"))]
        mn = min(cl) if cl else None
        t = [(x.get(b, {}).get("tiers") or {}) for x in rs]
        d = [(x.get("detail") or {}) for x in t]
        out.append("\t".join(map(str, [suite, b, ptm, mn, (ptm > mn) if mn is not None else "NA",
                   *[x.get("T2_legal_completion", "") for x in t], *[x.get("deleted_copper", "") for x in d],
                   *[(x.get("error_types") or {}).get("solder_mask_bridge", 0) for x in d]])))
for ln in (R / "runs/builder/fr-illegal/mask_vs_clearance.tsv").read_text().splitlines()[1:]:
    c = ln.split("\t")
    ptm = float(c[1].replace("0(default)", "0"))
    out.append("\t".join(map(str, ["place-v1", c[0], ptm, c[3], ptm > float(c[3]), "", "", "", "", "", "", c[4], c[5], ""])))
(OUT / "gap.tsv").write_text("\n".join(out) + "\n")
summ = {}


def f(v):
    return float(v) if v not in ("", "None") else 1.0


for suite in ("dev-v2", "dev-v1", "place-v1"):
    r = [x.split("\t") for x in out[1:] if x.startswith(suite + "\t")]
    g = [x for x in r if x[4] == "True"]
    s = {"boards": len(r), "gap": len(g), "NA": sum(x[4] == "NA" for x in r)}
    if suite != "place-v1":
        s["gap_T2_lt1_any"] = sum(any(f(x[i]) < 1 for i in (5, 6, 7)) for x in g)
        s["gap_del_gt0_any"] = sum(any(float(x[i] or 0) > 0 for i in (8, 9, 10)) for x in g)
        s["max_mean_T2_gain"] = round(sum(1 - sum(f(x[i]) for i in (5, 6, 7)) / 3 for x in g) / max(len(r), 1), 5)
    summ[suite] = s
(OUT / "gap_summary.json").write_text(json.dumps(summ, indent=1))
print(json.dumps(summ))
