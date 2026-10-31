"""E269: edit the own-finisher@v1 stage map (stdin json path -> argv[1]) into v2's, in place."""
import json
import sys

p = sys.argv[1]
d = json.load(open(p))
d[-1]["does"] += (" Then round 4: the opens still left are searched again on a grid of a quarter of the track pitch, "
                  "and kept only if KiCad shows 0 new shorts and 0 new errors.")
d[-1]["params"].update(round4=True, round4_grid="(width+clearance)/4", flag2="PCB_FINISHER_R4=1")
json.dump(d, open(p, "w"))
