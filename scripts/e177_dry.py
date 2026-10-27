"""E177 dry check: PSLab and 120-channel, three DSNs (off, model, plain); counts, legality, overlap with v40's via-cause opens.
Writes runs/builder/e177/dry.json and the DSNs beside it. No routing."""
import json, sys, math
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import kicad_py
from router.fr_keepout import e177, keepout
from eval import sexpr

BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board"}
OUT = root / "runs/builder/e177"
OUT.mkdir(parents=True, exist_ok=True)


def key(net, a, b):
    p = sorted([(round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))])
    return (net, tuple(p[0]), tuple(p[1]))


res = {}
for short, name in BOARDS.items():
    aps = [json.load(open(root / f"runs/autopsy/fr-keepout@v40-e13-{r}/dev-v2-rs2/{name}.json")) for r in ("c1", "c2", "c3")]
    inp = root / aps[0]["input"]
    vias = [set(key(o["net"], o["a"], o["b"]) for o in a["list"] if o["class"] == "via") for a in aps]
    w = OUT / short
    w.mkdir(exist_ok=True)
    kicad_py.run("export-dsn", inp, w / "off.dsn")
    text = (w / "off.dsn").read_text()
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    clr = max(minima.get("min_clearance", 0.0), 0.2)
    r = {"min_clearance": clr, "via_opens_per_run": [len(v) for v in vias]}
    for which in ("model", "plain"):
        bi, ch = e177.picks(inp, which)
        t2, st = e177.lay(text, bi, ch, clr)
        (w / f"{which}.dsn").write_text(t2)
        hit = [sum(key(c["net"], c["a"], c["b"]) in v for c in ch) for v in vias]
        # legality re-check of every placed via against the bare board (independent of the placer's own loop)
        bad = 0
        placed = []
        for v in st["vias"]:
            n = [c for c in ch if c["net"] == v["net"]][0]["netid"]
            if not e177.spot_ok(bi, v["at"][0], v["at"][1], 0.3, n, clr, []):
                bad += 1
        r[which] = {"picked": st["picked"], "placed": st["placed"], "no_spot": st["no_spot"], "recheck_bad": bad,
                    "picks_that_were_via_opens_per_run": hit, "dsn_vias_added": t2.count("(type protect)") - text.count("(type protect)"),
                    "dsn_grew_bytes": len(t2) - len(text)}
    res[short] = r
(OUT / "dry.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res)[:1500])
