import json
p = "runs/builder/e149/s2.json"
r = json.load(open(p))
out = dict(rows=r, threshold=0.4348,
           fix="none: re-save features match unrouted/in/raw (378 pads, 376 SMD top-only + 2 TH, 249 conns, 0 bundles). "
               "120-channel = 125 two-pad top-top nets, model says yes to all; designer used 285 vias anyway. "
               "Model limit (out of distribution), not an input bug. p_*.json unchanged.")
json.dump(out, open(p, "w"), indent=1)
