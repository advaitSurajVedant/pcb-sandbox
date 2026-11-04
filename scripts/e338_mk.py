"""Make router/e338_lay_search.py from e337's runner (one-off)."""
import re
s = open("router/e337_lay_search.py").read()
s = s.replace("E337 step 1: oracle lay. Arms D (default), O (designer corridor + layers + via cut), L (designer layers + via cut). Lay alone.",
              "E338 step 1: wire-by-wire lay. Arms D (default), W (wire by wire), WO (W inside the designer corridor). Lay alone.")
s = s.replace("runs/builder/e337", "runs/builder/e338")
s = re.sub(r"^ARMS = .*$", 'ARMS = {"D": {}, "W": {"E338_LAY": "W"}, "WO": {"E338_LAY": "W", "E337_ORACLE": "O"}}', s, flags=re.M)
s = s.replace('default="D,O,L"', 'default="D,W,WO"')
s = s.replace("row_vias=sum(", 'w_fol=sum(g.get("w_fol_mm", 0) for g in lj["groups"]), w_tot=sum(g.get("w_tot_mm", 0) for g in lj["groups"]), row_vias=sum(')
open("router/e338_lay_search.py", "w").write(s)
