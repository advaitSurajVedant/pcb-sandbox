import re, sys, pathlib
for k in sys.argv[1]:
    d = pathlib.Path("/home/advait/pcb-sandbox/runs/e578") / k
    s = (d / "board.ses").read_text() if (d / "board.ses").exists() else ""
    wires = re.findall(r"\(wire\s*\(path\s+(\S+)", s)
    vias = len(re.findall(r"\(via\s", s))
    log = (d / "freerouting.log").read_text()
    un = re.findall(r"completed: started with score [\d.]+ \((\d+) unrouted", log)
    print(k, "F.Cu", wires.count("F.Cu"), "B.Cu", wires.count("B.Cu"), "vias", vias, "unrouted_at_opt_start", un[-1:] )
