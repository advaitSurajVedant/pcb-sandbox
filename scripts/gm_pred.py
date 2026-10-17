"""pcb-3mqp: connections (MST per net, as label_pairs) for the 55 dev-v2 boards -> conns/<id>.json and
pred/<id>.json from predict_groups. Prints one JSON summary."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402

from router.learn.label_pairs import NM, mst  # noqa: E402
from router.learn.predict_groups import predict_groups  # noqa: E402

GM = ROOT / "runs/builder/grouping-model"
(GM / "conns").mkdir(exist_ok=True)
(GM / "pred").mkdir(exist_ok=True)
ids = [b["id"].removeprefix("pcbench__") for b in json.load(open(ROOT / "eval/suites/dev-v2.json"))["boards"]]
tot = {"boards": 0, "bundles": 0, "conns": 0, "grouped": 0}
for bid in ids:
    p = ROOT / "runs/fixtures" / bid / "raw.kicad_pcb"
    if not p.exists():
        continue
    b = pcbnew.LoadBoard(str(p))
    nets = {}
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            n = pad.GetNetname()
            if n:
                nets.setdefault(n, []).append((round(pad.GetPosition().x / NM, 4), round(pad.GetPosition().y / NM, 4)))
    conns = []
    for n, pl in sorted(nets.items()):
        if 2 <= len(pl) <= 80:
            for k, (u, v) in enumerate(mst(pl)):
                conns.append({"id": f"{n}#{k}", "net": n, "a": pl[u], "b": pl[v]})
    (GM / "conns" / f"{bid}.json").write_text(json.dumps(conns))
    gs = predict_groups(conns, 0.4, with_prob=True)
    gs = sorted(gs, key=lambda g: (-len(g["conns"]), -g["p"]))
    (GM / "pred" / f"{bid}.json").write_text(json.dumps({"board": bid, "connections": len(conns), "bundles": gs}))
    tot["boards"] += 1
    tot["bundles"] += len(gs)
    tot["conns"] += len(conns)
    tot["grouped"] += sum(len(g["conns"]) for g in gs)
print(json.dumps(tot))
