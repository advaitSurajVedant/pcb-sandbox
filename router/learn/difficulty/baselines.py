"""E062 step 1: one-feature baselines under check.py's protocol (split seeds 0-3, same held-back boards).

usage: python3 -m router.learn.difficulty.baselines
Per feature and split: orientation (+/-) chosen from the training boards' AUC only; AUC of open connections (champion
open in e11 runs) on held-out connections; board Spearman of the summed feature vs the champion's mean open count.
Writes runs/builder/e062/baselines.json, prints a table.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from router.learn.difficulty.check import fresh_split  # noqa: E402
from router.learn.difficulty.stats import load, opens_of, split_of  # noqa: E402
from router.learn.difficulty.train import auc, spearman, xy  # noqa: E402

FEATS = ["dist", "crossings", "density", "n_pads_net"]


def main():
    ts = load()
    names = [t["board"] for t in ts]
    opens = opens_of(ts)
    feats = ts[0]["features"]
    out = {}
    for k in range(4):
        sp = split_of(names, opens) if k == 0 else fresh_split(names, opens, k)
        Xtr, _, yctr, _ = xy(ts, set(sp["train"]))
        Xte, _, yc, bte = xy(ts, set(sp["held_out"]))
        real = {b: sum(r["champ_open"] / max(r["champ_n"], 1) for t in ts if t["board"] == b for r in t["rows"])
                for b in sorted(set(bte))}
        for f in FEATS:
            i = feats.index(f)
            sign = 1 if auc(Xtr[:, i], yctr) >= 0.5 else -1
            s = sign * Xte[:, i]
            bs = sorted(real)
            sp_ = spearman([Xte[bte == b, i].sum() * sign for b in bs], [real[b] for b in bs])
            out.setdefault(f, {})[str(k)] = {"sign": sign, "auc": round(auc(s, yc), 4), "spearman": round(sp_, 4),
                                            "heldout_boards": len(bs), "heldout_conns": len(yc)}
    out["_n"] = {"boards": len(ts), "connections": sum(len(t["rows"]) for t in ts),
                 "designer_detour_vias": "not computable: none of the labelled boards has designer copper"}
    p = ROOT / "runs/builder/e062"
    p.mkdir(parents=True, exist_ok=True)
    (p / "baselines.json").write_text(json.dumps(out, indent=1))
    for f in FEATS:
        print(f, " ".join(f"s{k}: {out[f][str(k)]['auc']:.2f}/{out[f][str(k)]['spearman']:.2f}" for k in range(4)))


if __name__ == "__main__":
    main()
