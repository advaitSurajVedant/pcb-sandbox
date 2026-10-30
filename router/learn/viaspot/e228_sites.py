"""E228 step 4: leak check + the model's top via spot (copper channels zeroed) on each via-cause net of v40 e14-c2.
usage: uv run python -m router.learn.viaspot.e228_sites leak|sites -> runs/builder/e228/use/
sites file: {"board", "variant": "copper0", "sites": [{"net","x","y","size","drill","open_a","open_b"}]}  (size/drill from the designer's via on that net)"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
from router.learn.viaspot import e228_measure as M  # noqa: E402

OUT = Path("runs/builder/e228/use")
OUT.mkdir(parents=True, exist_ok=True)


def padhash(p):
    t = Path(p).read_text(errors="ignore")
    pads = sorted((round(float(a), 2), round(float(b), 2)) for a, b in re.findall(r"\(pad [^\n]*?\n?\s*\(at ([-\d.]+) ([-\d.]+)", t))
    return hashlib.md5(repr(pads).encode()).hexdigest(), len(pads)


def leak():
    bdir = Path("runs/builder/e125/data/boards")
    names = [f.stem for f in bdir.glob("*.json")]
    train = [f.stem for f in bdir.glob("*.json") if json.loads(f.read_text()).get("split") == "train"]
    hit_name = [n for n in names if re.search(r"PSLab|120-channel", n)]
    tg = {k: padhash(f"runs/fixtures/{v}/raw.kicad_pcb") for k, v in M.TARGETS.items()}
    same = []
    for f in Path("runs/fixtures").glob("*/raw.kicad_pcb"):
        if f.parent.name in M.TARGETS.values():
            continue
        h = padhash(f)
        if any(h == v for v in tg.values()):
            same.append(f.parent.name)
    out = dict(boards_in_data=len(names), train=len(train), name_matches=hit_name, pad_hash_targets=tg, other_fixture_same_padset=same)
    (OUT / "leak.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


def sites(bid):
    import autopsy as A
    from router.finish import grouped_vias as G
    from router.learn.viaspot import chooser as C, data as D
    root = Path("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2")
    d = json.load(open(root / (bid + ".json")))
    opens = [o for o in d["list"] if o["class"] == "via"]
    b = A.parse_board(d["routed"])
    rules = dict(A.board_rules(d["input"], None, routed=b))
    rules["clearance"] = G.effective_clearance(d["routed"], d["input"], rules["clearance"])
    nl = len(b["layers"])
    idx = {n: i for i, n in enumerate(b["nets"])}
    pads_of = {}
    for p in b["pads"]:
        if p[7]:
            pads_of.setdefault(p[7], []).append(p)
    raw = A.parse_board(f"runs/fixtures/{M.TARGETS[bid]}/raw.kicad_pcb")
    dv = {}
    for v in raw["vias"]:
        if v[4] is not None:
            dv.setdefault(raw["nets"][v[4]], []).append(v)
    fields, out, skipped = {}, [], 0
    orig = D.crop

    def patched(F_, k_, win):
        t = orig(F_, k_, win)
        return M.zero(t[0], "copper0"), t[1], t[2]
    for o in opens:
        k = idx.get(o["net"])
        pa = A._pad_at(pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(pads_of.get(k, ()), *o["b"])
        vs = dv.get(o["net"])
        if k is None or pa is None or pb is None or not vs:
            skipped += 1
            continue
        w = round(o["width"], 3)
        if w not in fields:
            fields[w] = G.Field(b, rules, w)
        F = fields[w]
        c = G.Conn(o, k, pa, pb, G.pad_layers(pa, nl), G.pad_layers(pb, nl))
        band = G._band(c)
        try:
            D.crop = patched
            t = C.chooser(F, k, c.a, c.b, band, 1, None, c)
        except Exception:  # noqa: BLE001
            t = None
        finally:
            D.crop = orig
        if not t:
            skipped += 1
            continue
        v0 = vs[0]
        out.append(dict(net=o["net"], x=round(float(t[0][1]), 4), y=round(float(t[0][2]), 4), size=v0[2], drill=v0[3], open_a=o["a"], open_b=o["b"]))
    name = bid.replace("pcbench__", "")
    (OUT / f"{name}-model.json").write_text(json.dumps(dict(board=bid, variant="copper0", via_opens=len(opens), skipped=skipped, sites=out), indent=1))
    return dict(board=bid, via_opens=len(opens), sites=len(out), skipped=skipped)


if __name__ == "__main__":
    if sys.argv[1] == "leak":
        leak()
    else:
        from multiprocessing import Pool
        with Pool(2) as p:
            print(json.dumps(p.map(sites, list(M.TARGETS), chunksize=1)))
