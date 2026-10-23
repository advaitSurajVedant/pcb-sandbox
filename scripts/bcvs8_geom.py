"""Compare two core_stage boards as sorted multisets of segments/vias (uuids and file order ignored).
usage: bcvs8_geom.py tagA tagB"""
import re, sys, hashlib
a, b_ = sys.argv[1], sys.argv[2]
pat = re.compile(r'\((segment|via)\b(.*?)\n\t\)', re.S)
for b in ("pcbench__NiMH-Charger_NiMH_Charger", "pcbench__4_digit_hex_display_4_digit_display"):
    hs = []
    for k in (a, b_):
        t = open(f"runs/builder/bundle-core/step8/same_{k}/{b}/core_stage.kicad_pcb").read()
        recs = sorted(re.sub(r'\(uuid "[^"]*"\)', '', m.group(0)).replace("\n", " ").replace("\t", "")
                      for m in pat.finditer(t))
        hs.append((len(recs), hashlib.sha256("".join(recs).encode()).hexdigest()[:12]))
    print(b, hs, hs[0] == hs[1])
