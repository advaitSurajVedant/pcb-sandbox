p = "router/bundle_after.py"
s = open(p).read()
s = s.replace("            if nv and not via and not t.IsOnLayer(nl) and False:\n                continue\n", "")
old_a = s.index("        r = sh([\"/usr/bin/python3\", \"router/core/trunk.py\"")
old_b = s.index("        rec[\"opens_after_core\"]")
new = '''        def run_core(src, tag):
            lp = w / (tag + ".kicad_pcb")
            r = sh(["/usr/bin/python3", "router/core/trunk.py", str(src), str(w / "plan.json"), str(lp), str(w / (tag + ".json"))] + CORE, timeout=580)
            if r.returncode or not lp.exists():
                return None, 0, r.stderr[-200:]
            return lp, json.loads((w / (tag + ".json")).read_text())["bundles"][0].get("laid", 0), ""
        laid_p, nlaid, err = run_core(ripped, "laid")
        nwires = rec["wires"]
        cutnets = set()
        if room and (laid_p is None or nlaid < nwires):
            # room for the ribbon: path on a board without the other nets, then rip the other nets' copper that lies on it
            (w / "nets.json").write_text(json.dumps(sorted(nets)))
            helper("strip", ripped, w / "free.kicad_pcb", w / "nets.json")
            fp, nfree, _ = run_core(w / "free.kicad_pcb", "laid_free")
            rec["laid_free"] = nfree
            if fp is not None and nfree:
                nc = helper("room", ripped, fp, w / "roomed.kicad_pcb", w / "nets.json", 8)
                rec["room_nets"] = nc
                if nc >= 0:
                    cutnets = set(json.loads(Path(str(w / "roomed.kicad_pcb") + ".rm").read_text()))
                    lp2, nl2, err2 = run_core(w / "roomed.kicad_pcb", "laid2")
                    if lp2 is not None and nl2 >= nlaid:
                        laid_p, nlaid, err = lp2, nl2, err2
                    else:
                        cutnets = set()
        if laid_p is None:
            rec.update(laid=0, accepted=False, why="core: " + err)
            log.write(json.dumps(rec) + "\\n")
            log.flush()
            print(json.dumps(rec), flush=True)
            continue
        laid = laid_p
        rec["laid"] = nlaid
        rec["cut_nets"] = sorted(cutnets)
        a1 = autopsy(laid, inp, w / "a_laid.json")
'''
s = s[:old_a] + new + s[old_b:]
s = s.replace("fr = fr_cleanup(laid, nets, frs, w / \"fr.kicad_pcb\")", "fr = fr_cleanup(laid, nets | cutnets, frs, w / \"fr.kicad_pcb\")")
s = s.replace("        if frs and a1[\"opens\"] > a0[\"opens\"]:", "        if frs and (a1[\"opens\"] > a0[\"opens\"] or cutnets):")
s = s.replace("    frs = float(", "    room = \"--room\" in a\n    frs = float(")
open(p, "w").write(s)
