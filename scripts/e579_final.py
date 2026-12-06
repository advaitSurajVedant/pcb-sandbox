import re, pathlib
R = pathlib.Path("/home/advait/pcb-sandbox/runs/e579")
for b in ["epaper", "120ch", "pslab", "p8000"]:
    for a in ["on", "off"]:
        log = (R / f"{b}-{a}" / "freerouting.log").read_text()
        route = re.findall(r"Auto-routing stage (\w+): started with (\d+) unrouted nets.*?final score: [\d.]+ \((\d+) unrouted", log)
        opt = re.findall(r"Optimization stage (\w+):.*?final score: [\d.]+ \((\d+) unrouted", log)
        st = re.findall(r"finished with state: (\w+) \(elapsed: ([^,]*)", log)
        print(b, a, "route", route[-1:], "opt", opt[-1:], "job", st[-1:])
