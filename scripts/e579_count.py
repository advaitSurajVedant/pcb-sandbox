import re, pathlib
R = pathlib.Path("/home/advait/pcb-sandbox/runs/e579")
for b in ["epaper", "120ch", "pslab", "p8000"]:
    for a in ["on", "off"]:
        d = R / f"{b}-{a}"
        s = (d / "board.ses").read_text() if (d / "board.ses").exists() else ""
        w = re.findall(r"\(wire\s*\(path\s+(\S+)", s)
        v = len(re.findall(r"\(via\s", s))
        log = (d / "freerouting.log").read_text()
        un = re.findall(r"\((\d+) unrouted", log)
        print(b, a, "secs", (d / "secs.txt").read_text().strip(), "F", w.count("F.Cu"), "B", w.count("B.Cu"), "vias", v, "un", un[:1], un[-1:], "n", len(un))
        print("   LOGEND", log.strip().splitlines()[-1][:150])
