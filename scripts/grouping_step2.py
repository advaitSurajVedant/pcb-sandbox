"""pcb-ldt0 step 2: split by board, pad-only features, baselines scored on val against step-1 labels.

usage: python3 scripts/grouping_step2.py     (system python3, pcbnew; CPUs 0-7,16-23)
Split: sorted board ids, every 4th board is val (23 of 91), rest train (68). Features per board (data/grouping/features/<id>.json):
footprints, pads (net, x, y, smd, layer) and MST connections per net (2..80 pads): parts/pads/nets/positions ONLY, no tracks/vias.
Task: net pair (both nets have connections) is positive if the two nets are in one step-1 bundle (lane rule).
Baselines (pair precision/recall/F1 on val, all nets pairs of val boards): router.fr_keepout.groups.find_groups (strict, 4 pitch;
pitch = w + c) and router.learn.predict_groups (numpy MLP, trained on non-suite fixtures, so val here is unseen).
"""
import json
import math
import os
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402

from router.fr_keepout import groups as rule_groups  # noqa: E402
from router.learn import predict_groups as pg  # noqa: E402
from router.learn.label_pairs import mst  # noqa: E402

NM = 1e6
D = ROOT / "data/grouping"


def features(path):
    b = pcbnew.LoadBoard(str(path))  # tracks/vias are never read
    pads, fps = defaultdict(list), []
    for fi, fp in enumerate(b.GetFootprints()):
        fps.append({"ref": fp.GetReference(), "fpid": str(fp.GetFPID().GetUniStringLibId()),
                    "x": fp.GetPosition().x / NM, "y": fp.GetPosition().y / NM})
        for p in fp.Pads():
            n = p.GetNetname()
            if n:
                pads[n].append({"fp": fi, "x": p.GetPosition().x / NM, "y": p.GetPosition().y / NM,
                                "smd": int(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD),
                                "bottom": int(not p.IsOnLayer(pcbnew.F_Cu))})
    conns = []
    for n, pl in pads.items():
        if 2 <= len(pl) <= 80:
            for u, v in mst([(p["x"], p["y"]) for p in pl]):
                conns.append({"id": len(conns), "net": n, "a": [pl[u]["x"], pl[u]["y"]], "b": [pl[v]["x"], pl[v]["y"]]})
    return {"footprints": fps, "pads": pads, "conns": conns}


def prf(tp, fp, fn):
    p, r = tp / max(1, tp + fp), tp / max(1, tp + fn)
    return round(p, 3), round(r, 3), round(2 * p * r / max(1e-9, p + r), 3)


def main():
    os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
    ids = sorted(p.stem for p in (D / "labels").glob("*.json"))
    split = {i: ("val" if k % 4 == 3 else "train") for k, i in enumerate(ids)}
    (D / "split.json").write_text(json.dumps(split))
    (D / "features").mkdir(exist_ok=True)
    cnt = {"rule": [0, 0, 0], "old_mlp": [0, 0, 0]}
    allcnt = {"rule": [0, 0, 0], "old_mlp": [0, 0, 0]}
    npos = ncand_pos = nnet_pairs = 0
    leak = {"pos_pairs": 0, "pos_sharing_a_part": 0, "pos_within_5mm": 0}
    for bid in ids:
        lab = json.load(open(D / "labels" / f"{bid}.json"))
        fix = ROOT / "runs/fixtures" / bid.removeprefix("pcbench__") / "raw.kicad_pcb"
        if not fix.exists():
            fix = ROOT / "runs/fixtures" / bid / "raw.kicad_pcb"
        f = features(fix)
        (D / "features" / f"{bid}.json").write_text(json.dumps({"footprints": f["footprints"], "pads": f["pads"]}))
        conns = f["conns"]
        nets = sorted({c["net"] for c in conns})
        truth = set()
        for g in lab["bundles"]:
            truth |= {tuple(sorted(p)) for p in combinations([n for n in g["nets"] if n in set(nets)], 2)}
        pitch = lab["w"] + lab["c"]
        preds = {}
        gs = rule_groups.find_groups(conns, pitch, reach_pitches=4.0, strict=True)
        preds["rule"] = gs
        preds["old_mlp"] = pg.predict_groups(conns, pitch)
        for name, gl in preds.items():
            pp = set()
            for g in gl:
                ns = sorted({c["net"] if isinstance(c, dict) else conns[c]["net"] for c in g["conns"]})
                pp |= {tuple(x) for x in combinations(ns, 2)}
            tp, fpn, fn = len(pp & truth), len(pp - truth), len(truth - pp)
            for tgt in ([allcnt] + ([cnt] if split[bid] == "val" else [])):
                tgt[name][0] += tp
                tgt[name][1] += fpn
                tgt[name][2] += fn
        if split[bid] == "val":
            npos += len(truth)
            nnet_pairs += len(nets) * (len(nets) - 1) // 2
        # leakage probe on all boards: are positives trivially predictable from pad geometry alone?
        netpads = {n: f["pads"][n] for n in nets}
        for a, b2 in truth:
            leak["pos_pairs"] += 1
            if {p["fp"] for p in netpads[a]} & {p["fp"] for p in netpads[b2]}:
                leak["pos_sharing_a_part"] += 1
            dmin = min(math.hypot(p["x"] - q["x"], p["y"] - q["y"]) for p in netpads[a] for q in netpads[b2])
            leak["pos_within_5mm"] += dmin <= 5.0
    out = {"split": {"train": sum(v == "train" for v in split.values()), "val": sum(v == "val" for v in split.values())},
           "val_positive_pairs": npos, "val_net_pairs": nnet_pairs,
           "val_prf": {k: prf(*v) for k, v in cnt.items()}, "all91_prf": {k: prf(*v) for k, v in allcnt.items()},
           "leak_probe": leak}
    (D / "step2_baselines.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
