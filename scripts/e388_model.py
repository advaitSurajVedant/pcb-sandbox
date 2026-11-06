"""E388 step 1b: plain rule vs ridge vs MLP on runs/builder/e388/rows.jsonl; train=training boards, test=dev-v2.
uv run python scripts/e388_model.py -> runs/builder/e388/table.md, results.json"""
import json, sys
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "builder" / "e388"
sys.path.insert(0, str(ROOT / "scripts"))
from section_score import spearman  # noqa: E402
from e386_critic import ridge, mlp  # noqa: E402  (runs its module-level load; cheap)

rows = [json.loads(l) for l in open(OUT / "rows.jsonl")]
seen, uniq = set(), []
for r in rows:
    k = (r["board"], tuple(r["win"]))
    if k not in seen:
        seen.add(k)
        uniq.append(r)
rows = [r for r in uniq if r["pads"] or r["cross"] or r["d_vias"]]
ours = {}
for l in open(ROOT / "runs/builder/e386/windows.jsonl"):
    q = json.loads(l)
    if q["kind"] == "tile":
        ours[(q["board"], tuple(q["win"]))] = q["ours"]["vias"]


def feat(r):
    p = r["pads"]
    return [p, r["th"] / (p + 1), np.log1p(p), r["pin_row"], r["cross"], r["through"], r["enter"], r["difl"],
            np.log1p(r["rlen"]), r["bundles"], r["layers"], p / 100.0 * r["layers"], r["difl"] / (r["cross"] + 1)]


tr = [r for r in rows if r["split"] == "train"]
te = [r for r in rows if r["split"] == "dev"]
Xtr, Xte = np.array([feat(r) for r in tr], float), np.array([feat(r) for r in te], float)
res = {"n_train_windows": len(tr), "n_dev_windows": len(te), "train_boards": len({r["board"] for r in tr}),
       "dev_boards": len({r["board"] for r in te})}
lines = ["| target | arm | train rho | dev rho |", "|---|---|---|---|"]
preds = {}
for tgt, key, rule in (("vias", "d_vias", lambda r: r["difl"]), ("sbs_mm", "d_sbs", lambda r: r["pin_row"] * r["bundles"])):
    ytr = np.log1p([r[key] for r in tr])
    yte = np.array([r[key] for r in te], float)
    ytrr = np.array([r[key] for r in tr], float)
    arms = {"rule": (np.array([rule(r) for r in tr], float), np.array([rule(r) for r in te], float))}
    arms["rule_cross"] = (np.array([r["cross"] for r in tr], float), np.array([r["cross"] for r in te], float))
    arms["ridge"] = (ridge(Xtr, ytr, Xtr), ridge(Xtr, ytr, Xte))
    arms["mlp"] = (mlp(Xtr, ytr[:, None], Xtr)[:, 0], mlp(Xtr, ytr[:, None], Xte)[:, 0])
    res[tgt] = {}
    for a, (ptr, pte) in arms.items():
        pb = []
        for b in sorted({r["board"] for r in te}):
            ix = [i for i, r in enumerate(te) if r["board"] == b]
            if len(ix) > 5 and np.std(yte[ix]) > 0 and np.std(pte[ix]) > 0:
                pb.append(spearman(list(pte[ix]), list(yte[ix])))
        res[tgt][a] = {"train": round(spearman(list(ptr), list(ytrr)), 3), "dev": round(spearman(list(pte), list(yte)), 3),
                       "dev_per_board_mean": round(float(np.mean(pb)), 3)}
        lines.append(f"| {tgt} | {a} | {res[tgt][a]['train']} | {res[tgt][a]['dev']} (per-board mean {res[tgt][a]['dev_per_board_mean']}) |")
    preds[tgt] = arms
# designer-free s_vias on windows that have our vias row
sv = {}
idx = [i for i, r in enumerate(te) if (r["board"], tuple(r["win"])) in ours]
o = np.array([ours[(te[i]["board"], tuple(te[i]["win"]))] for i in idx], float)
real = np.minimum(1, (np.array([te[i]["d_vias"] for i in idx], float) + 1) / (o + 1))
act = [j for j, i in enumerate(idx) if o[j] > 0 or te[i]["d_vias"] > 0]
res["s_vias_windows"] = len(act)
for a in ("rule", "rule_cross", "ridge", "mlp"):
    pv = preds["vias"][a][1][idx]
    pv = np.expm1(pv) if a in ("ridge", "mlp") else pv
    pv = np.maximum(pv, 0)
    s = np.minimum(1, (pv + 1) / (o + 1))
    sv[a] = round(spearman(list(s[act]), list(real[act])), 3)
res["s_vias_rho"] = sv
lines += ["", f"designer-free s_vias vs real s_vias, Spearman over {len(act)} active dev windows: {sv}"]
(OUT / "table.md").write_text("\n".join(lines) + "\n")
(OUT / "results.json").write_text(json.dumps(res, indent=1))
print("\n".join(lines))
