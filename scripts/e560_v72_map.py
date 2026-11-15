"""Build the v72 stage map from v71's: freerouting stage gets via_cost 25. Usage: e560_v72_map.py <in.json> <out.json>"""
import json
import sys

s = json.load(open(sys.argv[1]))
for st in s:
    if st["id"] == "freerouting":
        st.setdefault("params", {})["via_cost"] = 25
        st["does"] = st["does"].replace("One Freerouting run", "One Freerouting run (via cost 25, default 50)", 1)
json.dump(s, open(sys.argv[2], "w"), indent=1)
