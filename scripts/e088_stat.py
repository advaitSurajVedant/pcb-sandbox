import re
import sys

KEYS = ("left_reasons", "spaces_c", "spaces_w", "corridors_placed", "corridors_left", "conns", "core_conns",
        "dropped_stub", "dropped_clear", "short", "ribbons_whole", "whole_dropped_conns")
for b in sys.argv[1:]:
    t = open(f"runs/builder/e088/{b}/arm3/core.log").read()
    out = {}
    for k in KEYS:
        m = re.search(r'"%s": (\{[^}]*\}|[0-9.]+)' % k, t)
        if m:
            out[k] = m.group(1)
    print(b, out)
