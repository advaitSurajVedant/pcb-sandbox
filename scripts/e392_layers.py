"""E392: for pad-to-pad trunk chains, does the chain's copper layer exist on both end pads (no via at ends)? prints one line per board"""
import json, collections
for s in ("karabas", "aleste"):
    d = json.load(open("/home/advait/pcb-sandbox/runs/builder/e392/%s-chains.json" % s))
    c = collections.Counter()
    for r in d:
        lay = r["seg_layers"][0][0]  # F or B
        ok = all(lay in e["layers"] or e["thru"] for e in r["ends"])
        off = max(e["off_um"] for e in r["ends"])
        c["layer ok" if ok else "layer mismatch (no via)"] += 1
        c["off-centre>10um"] += off > 10
    print(s, len(d), dict(c))
