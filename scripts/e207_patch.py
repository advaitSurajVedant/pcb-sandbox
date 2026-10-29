from pathlib import Path
R = Path(__file__).resolve().parents[1] / "router/fr_keepout"
v = (R / "e204_vias.py").read_text()
v = v.replace('"pcbench__Aleste-520EX_aleste": "Aleste-520EX_aleste"}',
 '"pcbench__Aleste-520EX_aleste": "Aleste-520EX_aleste",\n       "pcbench__karabas-nano_karabas-nano-revB": "karabas-nano_karabas-nano-revB"}')
v = v.replace('''def designer_vias(''', '''def wires_nets(bid):
    """E207: nets of opens with class wires plus every net in their blockers, union of v40 e14 c1 and c2."""
    out = set()
    for r in ("fr-keepout@v40-e14-c1", "fr-keepout@v40-e14-c2"):
        f = ROOT / "runs/autopsy" / r / "dev-v2-rs2" / (bid + ".json")
        if f.exists():
            for o in json.loads(f.read_text())["list"]:
                if o["class"] == "wires":
                    out.add(o["net"])
                    out.update(o.get("blockers") or [])
    return sorted(out)


def designer_vias(''', 1)
v = v.replace("def build(bid, arm, work, seed=0):", "def build(bid, arm, work, seed=0, nets=\"via\"):")
v = v.replace("    aut, nets_v = via_nets(bid)\n", "    aut, nets_v = via_nets(bid)\n    if nets == \"wires\":\n        nets_v = wires_nets(bid)\n")
(R / "e204_vias.py").write_text(v)
l = (R / "e204_launch.py").read_text()
l = l.replace("bid, arm, budget, base, check_only, skip_route = job", "bid, arm, budget, base, check_only, skip_route, run, nets = job")
l = l.replace("w = base / f\"{bid.replace('pcbench__', '')}-{arm}\"\n    res = V.build(bid, arm, w)\n    res.update(run=1,",
 "w = base / f\"{bid.replace('pcbench__', '')}-{arm}\" + (f\"-r{run}\" if run > 1 else \"\")\n    res = V.build(bid, arm, w, seed=run - 1, nets=nets)\n    res.update(board=bid, arm=arm, nets=nets, run=run,")
l = l.replace("        jobs += [(bid, a, b, base, check, False) for a in arms]",
 "        jobs += [(bid, a, b, base, check, False, r, nets) for r in range(1, runs + 1) for a in arms]")
l = l.replace('    boards = arg("--boards"', '    nets, runs = arg("--nets", "via"), int(arg("--runs", "1"))\n    boards = arg("--boards"')
l = l.replace('("board", "arm", "offered"', '("board", "arm", "run", "via_nets", "offered"')
(R / "e204_launch.py").write_text(l)
