"""E144 probe: order-test bundles on a designer board; reasons for none (part-pair connection counts)."""
import importlib.util, json, sys, collections
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
name = sys.argv[1]
fx = Path("runs/fixtures") / name
raw, inp = fx / "raw.kicad_pcb", Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
vp = A.via_plan_only(raw, inp, raw)
bi = A.parse_board(inp)
seg = A.ratsnest(bi, max_pads=5000)
own = A._pad_owners(str(inp))
cnt = collections.Counter(); samepart = 0; unk = 0
for s in seg:
    oa, ob = A._near(own, s[0], s[1]), A._near(own, s[2], s[3])
    if not oa or not ob:
        unk += 1
        continue
    if oa[2] == ob[2]:
        samepart += 1
        continue
    cnt[tuple(sorted((oa[2], ob[2])))] += 1
hist = collections.Counter(cnt.values())
out = {"board": name, "conns": len(seg), "same_part": samepart, "unknown": unk, "pairs": len(cnt),
       "pair_size_hist": dict(sorted(hist.items())), "top_pairs": cnt.most_common(8),
       "via_plan": {k: vp[k] for k in ("bundles", "bundle_connections", "one_layer", "crossers", "needless_vias",
                                       "designer_needless_vias", "vias", "planar_nets", "nets")},
       "designer_vias": len(A.parse_board(raw)["vias"])}
Path(f"runs/builder/e144/probe-{name}.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out)[:1800])
