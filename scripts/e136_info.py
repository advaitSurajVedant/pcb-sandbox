import sys, json, collections
sys.path.insert(0, ".")
import pcbnew
from router.fr_keepout import plan_input as P
for bid in ("pcbench__kitspace_PSLab", "pcbench__karabas-nano_karabas-nano-revB"):
    f = "data/boards/%s/input.kicad_pcb" % bid
    rp = P.required_path(bid)
    d = P.load(f, rp)
    b = pcbnew.LoadBoard(f)
    ls = [b.GetLayerName(l) for l in b.GetEnabledLayers().Seq() if pcbnew.IsCopperLayer(l)]
    nets = collections.Counter(c["net"] for c in d["conns"])
    zn = {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()}
    print(bid, "req" if rp else "noreq", len(d["conns"]), "layers", ls, "bbox", [round(v) for v in d["bbox"]], "zones", sorted(zn)[:8],
          "tracks", len(list(b.GetTracks())), "classes", sorted(set(d["netcls"].values()))[:6])
