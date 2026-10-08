"""Print zone header lines and zone pts of KiCad boards (informational helper, pcb-axb)."""
import re
import sys

for f in sys.argv[1:]:
    t = open(f).read()
    i = t.find("(zone")
    j = t.find("(filled_polygon", i)
    print(f.split("/")[-1], "zone head:", re.sub(r"\s+", " ", t[i:j if j > 0 else i + 900])[:900])
    print("  outline bbox:", re.findall(r"\(gr_rect[^)]*\)\s*\(end[^)]*\)", t)[:2])
    print("  pcb_thick/edge:", len(re.findall(r"Edge.Cuts", t)))
