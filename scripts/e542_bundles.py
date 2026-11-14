import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
out = Path("runs/builder/e542")
out.mkdir(parents=True, exist_ok=True)
e539 = json.load(open("runs/builder/e539/table.json"))["rows"]
cls = {(r["run"], r["net"], tuple(round(x, 1) for x in r["a"])): r.get("class") or r.get("cls") for r in e539}
res = {}
BOARDS = {"Aleste": "pcbench__Aleste-520EX_aleste", "karabas": "pcbench__karabas-nano_karabas-nano-revB",
          "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"}
for short, bd in BOARDS.items():
    for t in (1, 2, 3):
        aj = json.load(open("runs/autopsy/fr-keepout@v70-e14-t%d/dev-v2-rs2/%s.json" % (t, bd)))
        s0 = Path("runs/eval/fr-keepout@v70-e14-t%d/dev-v2-rs2/%s/s0" % (t, bd))
        inp, rt, des = str(s0 / "input.kicad_pcb"), str(s0 / "routed.kicad_pcb"), aj["designer"]
        bi = A.parse_board(Path(inp)); seg = A.ratsnest(bi, max_pads=5000)
        found = A.find_bundles(bi, inp, seg)
        rep = A.bundle_report(A.parse_board(Path(rt)), A.parse_board(Path(des)), bi, inp, seg, limit=len(found))
        rows = rep["list"]
        netb = {}
        for k, (f, r) in enumerate(zip(found, rows)):
            for n in f["nets"]:
                if n not in netb or (r.get("designer_mm_all", 0) > rows[netb[n]].get("designer_mm_all", 0)):
                    netb[n] = k
        opens = []
        for o in aj["list"]:
            k = netb.get(o["net"])
            opens.append({"net": o["net"], "bundle": k, "class": o["class"], "a": o["a"],
                          "e539": cls.get((t, o["net"], tuple(round(x, 1) for x in o["a"])))})
        res["%s-t%d" % (short, t)] = {"connections": aj["connections"], "bundle_wires": len(netb), "score": rep.get("score"),
            "designer_mm": rep.get("designer_mm"), "kept_mm": rep.get("kept_mm"), "opens": opens,
            "bundles": [{"k": k, "wires": len(f["nets"]), "ours_mm": r.get("ours_mm"), "designer_mm": r.get("designer_mm"),
                         "ours_vias": r["ours_vias"], "designer_vias": r.get("designer_vias")} for k, (f, r) in enumerate(zip(found, rows))]}
json.dump(res, open(out / "all.json", "w"))
for short in ("Aleste", "karabas", "P8000"):
    cw = bw = co = bo = 0
    per = {}
    for t in (1, 2, 3):
        r = res["%s-t%d" % (short, t)]
        cw += r["connections"]; bw += r["bundle_wires"]
        for o in r["opens"]:
            if o["bundle"] is None:
                co += 1
            else:
                bo += 1
                per.setdefault(o["bundle"], [0, r["bundles"][o["bundle"]]])[0] += 1
    nb = cw - bw
    print(short, "conns", cw // 3, "bundle wires", bw // 3, "opens bundle", bo, "non", co,
          "rate b %.3f n %.3f" % (bo / max(bw, 1), co / max(nb, 1)))
    for k, (n, b) in sorted(per.items(), key=lambda x: -x[1][0])[:4]:
        print("  bundle", k, "opens", n, "wires", b["wires"], "ours", b["ours_mm"], "des", b["designer_mm"])
print({k: v["score"] for k, v in res.items()})
