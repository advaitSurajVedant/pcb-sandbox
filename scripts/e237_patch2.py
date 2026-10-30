p = "router/e237_trace.py"
s = open(p).read()
s = s.replace("        if CLR_SCALE != 1.0:\n            c.clr = int(c.clr * CLR_SCALE)",
              "        if CLR_SCALE != 1.0 and not CAP.get(\"scaled\"):\n            c.clr = int(c.clr * CLR_SCALE)\n            CAP[\"scaled\"] = True")
s = s.replace('(OUT / f"{mode}.kicad_pcb")', '(OUT / f"{mode}{TAG}.kicad_pcb")').replace('(OUT / f"{mode}_report.json")', '(OUT / f"{mode}{TAG}_report.json")')
s = s.replace('(OUT / "trace.json")', '(OUT / f"trace{TAG}.json")')
s = s.replace("DIAG = {}", "DIAG = {}\nTAG = \"\" if CLR_SCALE == 1.0 else f\"_clr{CLR_SCALE}\"")
open(p, "w").write(s)
print(s.count("scaled"), s.count("TAG"))
