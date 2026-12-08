import re, json, math
B = "runs/e597loop/out/"
def parts(p):
    t = open(p).read()
    out = {}
    for m in re.finditer(r'\(footprint "[^"]*"(.*?)(?=\n\t\(footprint |\Z)', t, re.S):
        s = m.group(1)
        a = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', s)
        r = re.search(r'\(property "Reference" "([^"]+)"', s)
        n = len(re.findall(r'\(pad "', s))
        if a and r:
            out[r.group(1)] = (float(a.group(1)), float(a.group(2)), float(a.group(3) or 0), n)
    return out
def opens(d):
    j = json.load(open(d))
    return j
res = {}
for b, al in {"kitspace_USB-C-Screen-Adapter-LDR6023SS": ["C006-r0", "C012-r0", "C014-r0"],
              "FlashProgrammer_flash_programmer": ["OWN-r0", "C007-r0"]}.items():
    rec = parts(B + b + "/RECORD-r0/placed.kicad_pcb")
    for a in al:
        p = parts(B + b + "/" + a + "/placed.kicad_pcb")
        mv = [r for r in p if r in rec and (abs(p[r][0]-rec[r][0]) > .01 or abs(p[r][1]-rec[r][1]) > .01 or abs(p[r][2]-rec[r][2]) > .01)]
        big = [(r, p[r][3]) for r in mv if p[r][3] > 8]
        res[b[:8] + "/" + a] = {"n": len(p), "moved": len(mv), "moved_big": big, "moved_small": len(mv) - len(big)}
        print(b[:8], a, len(p), len(mv), big)
json.dump(res, open("runs/e598/moved.json", "w"), indent=1)
