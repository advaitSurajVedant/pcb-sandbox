"""E313 stage table: lane arm (L) vs control (C), per stage snapshot.
Usage: python router/e313_table.py <lane_dir> <ctrl_dir> <input.kicad_pcb> <out.json> [--lane-stage 01-ribbons]
         [--autopsy all|ends]   (ends = first + last stage only; default all)
Per lane-arm stage: KiCad unconnected, wire-blocked opens, how many have a lane net in the way, lane mm on board.
Per arm: bus kept side by side mm (bundles.json in the arm dir: ours_mm, split by nets that stay open at the last stage).
Note: lists any stage where the arm stripped lanes (lane mm drops while no reroute stage) -- strip_ungated is 0 on P8000.
"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr


def autopsy(p, inp, tmp):
    subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(p), "--input", str(inp), "--json", str(tmp)],
                   cwd=ROOT, capture_output=True)
    return json.loads(Path(tmp).read_text())


def lane_mm(tree, lane_ids):
    return round(sum(geom.length(c) for c in geom.copper(tree) if geom.uuid_of(c) in lane_ids), 1)


def main():
    a = sys.argv[1:]
    L, C, INP, OUT = (Path(x).resolve() for x in a[:4])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    lane_stage = opt("--lane-stage", "01-ribbons"); mode = opt("--autopsy", "all")
    base = {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(INP)) if geom.uuid_of(c)}
    t0 = sexpr.parse_file(L / "stages" / (lane_stage + ".kicad_pcb")); nm = geom.netmap(t0)
    lane_ids = {geom.uuid_of(c) for c in geom.copper(t0) if geom.uuid_of(c) and geom.uuid_of(c) not in base}
    lane_nets = {geom.net_of(c, nm) for c in geom.copper(t0) if geom.uuid_of(c) in lane_ids}
    tmp = OUT.parent / "_autopsy_tmp.json"
    stages = sorted((L / "stages").glob("*.kicad_pcb")); rows = []; open_nets = set()
    for i, s in enumerate(stages):
        r = dict(stage=s.stem, unconnected=drc.run(s, rules_from=INP, severity_overrides=metrics.POLICY)["unconnected"],
                 lane_mm=lane_mm(sexpr.parse_file(s), lane_ids))
        if mode == "all" or i in (0, len(stages) - 1):
            ap = autopsy(s, INP, tmp); lst = ap["list"]
            r.update(opens=ap["opens"], classes=ap["classes"],
                     wires_blocked=sum(1 for o in lst if o["class"] == "wires"),
                     wires_blocked_by_lane_net=sum(1 for o in lst if o["class"] == "wires" and set(o["blockers"]) & lane_nets))
            if i == len(stages) - 1: open_nets = {o["net"] for o in lst}
        rows.append(r)
    ctrl = [dict(stage=s.stem, unconnected=drc.run(s, rules_from=INP, severity_overrides=metrics.POLICY)["unconnected"])
            for s in sorted((C / "stages").glob("*.kicad_pcb"))]

    def kept(d):
        bl = json.loads((d / "bundles.json").read_text())["list"]
        w = sum(b["ours_mm"] for b in bl if open_nets & set(b["nets"])); n = sum(b["ours_mm"] for b in bl if not open_nets & set(b["nets"]))
        return dict(with_open_net=round(w, 1), without=round(n, 1), total=round(w + n, 1))
    res = dict(lane_stage=lane_stage, lane_nets=len(lane_nets), lane_mm_planned=rows[0]["lane_mm"], lane_arm=rows,
               ctrl_arm=ctrl, bus_mm_lane=kept(L), bus_mm_ctrl=kept(C), open_nets_last=sorted(open_nets))
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(dict(lane_mm_planned=res["lane_mm_planned"], bus_lane=res["bus_mm_lane"], bus_ctrl=res["bus_mm_ctrl"],
                          lane_last=rows[-1], ctrl_last=ctrl[-1] if ctrl else None)))


if __name__ == "__main__":
    main()
