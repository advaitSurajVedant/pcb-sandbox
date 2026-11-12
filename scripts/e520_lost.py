import pcbnew, re, collections
pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard("runs/builder/e520/designer-fixed.kicad_pcb"), "runs/builder/e520/dfr.dsn")
t = open("runs/builder/e520/dfr.dsn").read()
i = t.find("(wire"); print(t[i:i+260].replace("\n", " "))
ws = re.findall(r"\(wire\s*\(path (\S+) ([\d.]+)((?:\s+[-\d.]+)+)\)", t)
n = sum(len(w[2].split()) // 2 - 1 for w in ws)
print("wire stmts", len(ws), "segments", n)
