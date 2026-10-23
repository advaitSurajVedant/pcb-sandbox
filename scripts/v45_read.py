"""pcb-evgl part 1 (informational): per stored Hort board, KiCad dangling items + scorer raw vs legal opens."""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, geom, metrics, sexpr  # noqa: E402

H = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
res = {}
for r in ("v44-e11-r1", "v40-e11-r1", "v40-e11-r2"):
    d = Path(f"runs/eval/fr-keepout@{r}/dev-v2-rs2/{H}/s0")
    rep = drc.run(d / "routed.kicad_pcb", rules_from=d / "routed.kicad_pcb",
                  severity_overrides=metrics.POLICY, return_report=True)
    inu = {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(d / "input.kicad_pcb"))}
    dang = []
    for v in rep["report"].get("violations") or []:
        if v.get("type") in ("track_dangling", "via_dangling") and not drc._is_excluded(v):
            for it in v.get("items") or []:
                u = it.get("uuid")
                dang.append({"type": v["type"], "uuid": u, "routed": u not in inu,
                             "desc": (it.get("description") or "")[:140], "pos": it.get("pos")})
    tt = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
    dt = tt["detail"]
    res[r] = {"raw_unconnected": rep.get("unconnected"), "legal_unconnected": dt.get("unconnected_legal"),
              "deleted": dt.get("deleted_copper"), "prune_rounds": dt.get("prune_rounds"),
              "err": dt.get("error_types"), "counted": dt.get("counted_types"), "dangling": dang}
Path("runs/builder/fr-keepout-v45").mkdir(parents=True, exist_ok=True)
Path("runs/builder/fr-keepout-v45/read.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, {x: v[x] for x in v if x != "dangling"}, len(v["dangling"]))
