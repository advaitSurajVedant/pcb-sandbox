"""E179: per arm/board, are the 30 forced connections among the free-cause opens; is the early via kept and wired on both sides."""
import sys, json, math, os
sys.path.insert(0, "."); sys.path.insert(0, "tools")
from router.fr_keepout import e177
import autopsy as A

FAKE = "(via \"Via[0-1]_600:300_um\")(wiring)"


def H(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


os.makedirs("runs/builder/e179", exist_ok=True)
out = {}
for b, short in (("pcbench__kitspace_120-channel-test-board", "120ch"), ("pcbench__kitspace_PSLab", "PSLab")):
    for arm, which in (("e177m", "model"), ("e177p", "plain")):
        d = f"runs/builder/e177/{arm}/{b}"
        bi, ch = e177.picks(f"{d}/input.kicad_pcb", which)
        _, st = e177.lay(FAKE, bi, ch, 0.2)
        spots = {v["net"]: v["at"] for v in st["vias"]}
        r = A.autopsy(f"{d}/routed.kicad_pcb", f"{d}/input.kicad_pcb", crossings_budget=0.1)
        rb = A.parse_board(f"{d}/routed.kicad_pcb")

        def forced(o):
            return any(c["net"] == o["net"] and ((H(c["a"], o["a"]) < .1 and H(c["b"], o["b"]) < .1)
                                                 or (H(c["a"], o["b"]) < .1 and H(c["b"], o["a"]) < .1)) for c in ch)
        pnets = {c["net"] for c in ch}
        res = dict(free=0, free_forced=0, free_forced_net=0, free_other=0, via=0, via_forced=0, wires=0)
        for o in r["list"]:
            c = o["class"]
            if c == "free":
                res["free"] += 1
                if forced(o):
                    res["free_forced"] += 1
                elif o["net"] in pnets:
                    res["free_forced_net"] += 1
                else:
                    res["free_other"] += 1
            elif c == "via":
                res["via"] += 1
                res["via_forced"] += forced(o)
            else:
                res["wires"] += 1
        kept = both = one = none = 0
        for ci in ch:
            s = spots.get(ci["net"])
            if not s:
                continue
            if not any(ci["netid"] == v[4] and H(v, s) < .05 for v in rb["vias"]):
                continue
            kept += 1
            lay = {t[5] for t in rb["tracks"] if t[6] == ci["netid"] and (H(t[:2], s) < .05 or H(t[2:4], s) < .05)}
            n = len(lay)
            both += n >= 2
            one += n == 1
            none += n == 0
        lg = json.load(open(f"runs/e143/e177-{arm}/{b}/log.json"))
        res.update(placed=st["placed"], via_kept=kept, wired_both_layers=both, wired_one=one, wired_none=none,
                   fr_unrouted=lg.get("fr_final", {}).get("unrouted"), fr_exit=lg.get("freerouting_exit"))
        out[f"{arm}/{short}"] = res
        print(arm, short, json.dumps(res))
json.dump(out, open("runs/builder/e179/read.json", "w"), indent=1)
