import re, subprocess, sys
t = open("runs/builder/e295/toy/none/t.dsn").read()
V = {
 "v1": t.replace('(host_cad KiCad) (host_version 9.0)', '(host_cad "KiCad\'s Pcbnew") (host_version "9.0.8")'),
 "v2": t.replace("(pin Rnd 1 0 0)", "(pin Rnd 1 0 0)\n    (outline (path signal 50 -500 500 500 500))"),
 "v3": t.replace("front 0)", "front 0.000000)"),
 "v4": t.replace("(boundary (path pcb 0 0 0 -20000 20000 -20000 20000 0 0 0))", "(boundary (path pcb 0 0 0 0 -20000 20000 -20000 20000 0 0 0))"),
 "v5": t.replace("(pins U1-1 U2-1)", "(pins U1-1 U2-1)").replace("(clearance 200))\n  )\n  (placement", "(clearance 200))\n  )\n  (placement").replace("(resolution um 1)", "(resolution um 10)").replace(" 2000 ", " 20000 ").replace("18000 -10000", "180000 -100000").replace("20000 -10000", "20000 -100000"),
}
for k, v in V.items():
    p = "runs/builder/e295/toy/%s.dsn" % k
    open(p, "w").write(v)
    r = subprocess.run(["tools/freerouting", "-de", p, "-do", p.replace(".dsn", ".ses"), "-mp", "3", "-mt", "1"], capture_output=True, text=True)
    o = r.stdout + r.stderr
    print(k, re.findall(r"\(\d+ unrouted", o)[-1:], "ERROR" in o)
